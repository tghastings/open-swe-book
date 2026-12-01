#!/usr/bin/env python3
"""mdBook preprocessor for the HTML site (book.toml [preprocessor.swebook]).

Two jobs, both of which mdBook 0.4.40 cannot do on its own:

1. Math. The source writes TeX the way pandoc reads it ($...$ inline, $$...$$
   display), because the LaTeX/PDF build consumes the same files. mdBook's
   MathJax only recognizes \\( \\) and \\[ \\], and its Markdown pass eats TeX
   escapes before MathJax runs (\\, -> "," and \\% -> "%", which MathJax then
   reads as a comment; _..._ turns into <em>). So each math span is rewritten
   to MathJax delimiters with every ASCII punctuation character
   backslash-escaped; CommonMark turns each escape back into the literal
   character, and MathJax receives the original TeX untouched.

2. Footnotes. mdBook uses the footnote label as the HTML id, so [^1] becomes
   id="1" in every chapter and print.html ends up with dozens of duplicates
   that cross-wire the links. Labels get a per-file prefix ([^1] -> [^ch12-1]);
   the visible numbers do not change.

Fenced code blocks, inline code, and raw <pre> blocks are left alone. The
inline-math rule matches pandoc's tex_math_dollars: the opening $ is followed
by a non-space, the closing $ is preceded by a non-space and not followed by a
digit, and a span never crosses a blank line. That keeps prices like "$460M"
out of math, exactly as in the PDF build.
"""
import json
import re
import string
import sys

PUNCT = set(string.punctuation)

# Code regions the rewrites must skip: fenced blocks, raw <pre> blocks, inline code.
CODE = re.compile(
    r"(?ms)^[ \t>]*(```+|~~~+)[^\n]*\n.*?^[ \t>]*\1[ \t]*$"
    r"|<pre\b.*?</pre>"
    r"|(`+)(?!`)(?:(?!\n[ \t]*\n).)+?(?<!`)\2(?!`)"
)


def escape_md(tex: str) -> str:
    # Blockquote markers at the start of continuation lines belong to the Markdown,
    # not the math; escaping them would print a literal ">" inside the equation.
    lines = tex.split("\n")
    out = []
    for k, line in enumerate(lines):
        quote = re.match(r"[ \t]*(?:>[ \t]?)*", line).group(0) if k else ""
        body = line[len(quote):]
        out.append(quote + "".join("\\" + ch if ch in PUNCT else ch for ch in body))
    return "\n".join(out)


def rewrite_math(text: str) -> str:
    out, i, n = [], 0, len(text)
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:            # \$ and friends stay as written
            out.append(text[i:i + 2])
            i += 2
            continue
        if ch != "$":
            out.append(ch)
            i += 1
            continue
        if text.startswith("$$", i):            # display math
            j = text.find("$$", i + 2)
            body = text[i + 2:j] if j != -1 else ""
            if j != -1 and body.strip() and "\n\n" not in body.strip("\n"):
                out.append("\\\\[" + escape_md(body) + "\\\\]")
                i = j + 2
                continue
            out.append("$$")
            i += 2
            continue
        # inline math, pandoc rules
        if i + 1 < n and not text[i + 1].isspace():
            j = i + 1
            while j < n:
                c = text[j]
                if c == "\\":
                    j += 2
                    continue
                if c == "\n" and text.startswith("\n\n", j):
                    j = n
                    break
                if c == "$" and not text[j - 1].isspace() and \
                        not (j + 1 < n and text[j + 1].isdigit()):
                    break
                j += 1
            if j < n:
                out.append("\\\\(" + escape_md(text[i + 1:j]) + "\\\\)")
                i = j + 1
                continue
        out.append("$")
        i += 1
    return "".join(out)


def footnote_prefix(path: str) -> str:
    m = re.match(r"chapters/(\d+)-[^/]+/(\w+)\.md$", path)
    if m:
        stem = m.group(2)
        return f"ch{int(m.group(1))}" + ("" if stem == "README" else f"-{stem}")
    m = re.match(r"chapters/appendix-(\w)-[^/]+/([\w-]+)\.md$", path)
    if m:
        stem = m.group(2)
        return f"app{m.group(1)}" + ("" if stem == "README" else f"-{stem}")
    if path == "README.md":
        return "intro"
    return re.sub(r"[^\w]+", "-", path.removesuffix(".md")).strip("-").lower()


def rewrite_prose(text: str, prefix: str) -> str:
    text = rewrite_math(text)
    return re.sub(r"\[\^([\w-]+)\]", lambda m: f"[^{prefix}-{m.group(1)}]", text)


def process(content: str, path: str) -> str:
    prefix = footnote_prefix(path)
    out, last = [], 0
    for m in CODE.finditer(content):
        out.append(rewrite_prose(content[last:m.start()], prefix))
        out.append(m.group(0))
        last = m.end()
    out.append(rewrite_prose(content[last:], prefix))
    return "".join(out)


def walk(items):
    for item in items:
        ch = item.get("Chapter") if isinstance(item, dict) else None
        if ch:
            if ch.get("path"):
                ch["content"] = process(ch["content"], ch["path"])
            walk(ch.get("sub_items", []))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "supports":
        sys.exit(0 if sys.argv[2] == "html" else 1)
    _context, book = json.load(sys.stdin)
    walk(book.get("sections", book.get("items", [])))
    json.dump(book, sys.stdout)


if __name__ == "__main__":
    main()
