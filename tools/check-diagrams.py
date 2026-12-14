#!/usr/bin/env python3
"""Check that every Mermaid diagram has a text alternative.

Each ```mermaid block needs an `accTitle:` line, a one-sentence description of
the figure. Mermaid writes it into the SVG as the <title> a screen reader
announces on the site; tools/epub-lang-filter.py makes it the EPUB/PDF alt
text, and latex/preprocess.py makes it the print caption.

A complex figure also gets a long description right after its diagram:

    <details class="figure-description">
    <summary>Text description of the ...</summary>

    ...Markdown...

    </details>

This script checks the blank lines that block needs, or mdBook renders its
Markdown as literal text.

Usage: python3 tools/check-diagrams.py      (exit 1 on any problem)
"""
import glob
import os
import re
import sys

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

problems, diagrams, described = [], 0, 0
for path in sorted(glob.glob("chapters/*/*.md") + glob.glob("templates/*.md")
                   + glob.glob("curriculum/*.md")):
    text = open(path, encoding="utf-8").read()
    for m in re.finditer(r"(?ms)^```mermaid[ \t]*\n(.*?)^```[ \t]*$", text):
        diagrams += 1
        if not re.search(r"(?m)^[ \t]*accTitle:[ \t]*\S", m.group(1)):
            line = text.count("\n", 0, m.start()) + 1
            problems.append(f"{path}:{line}: diagram has no accTitle: line")
    for m in re.finditer(r'(?ms)^<details class="figure-description">.*?^</details>', text):
        described += 1
        block, line = m.group(0), text.count("\n", 0, m.start()) + 1
        if not re.match(r'<details class="figure-description">\n<summary>[^\n]+</summary>\n\n',
                        block) or not block.endswith("\n\n</details>"):
            problems.append(f"{path}:{line}: figure-description needs <summary> on the "
                            "next line, then a blank line, and a blank line before </details>")

for p in problems:
    print(p)
print(f"{diagrams} diagrams, {described} with a long description, {len(problems)} problems")
sys.exit(1 if problems else 0)
