# Contributing

Thanks for helping improve this open software‑engineering book. It is meant to be a
living resource, and clear, well‑sourced contributions are very welcome.

## Ground rules

1. **Original prose only.** Do not paste text, figures, or exercises from any
   copyrighted textbook. Explain concepts in your own words and cite primary/open
   sources. This keeps the whole book CC BY‑SA‑clean.
2. **Prefer open, durable sources.** When you link a resource, prefer ones that are
   free and openly licensed (MOOCs, university courseware, standards, papers, official
   docs). Add them to the chapter's `resources.md` and, if broadly useful, to
   [`curriculum/open-resources-map.md`](curriculum/open-resources-map.md).
3. **Keep the house style** (see below) so chapters read as one book, not many.

## Repository layout

```
.
├── README.md                     # landing page
├── SUMMARY.md                    # mdBook table of contents
├── book.toml                     # mdBook config
├── LICENSE                       # CC BY-SA 4.0 (prose) + MIT (code)
├── CONTRIBUTING.md
├── curriculum/
│   ├── open-resources-map.md     # chapter → open resources mapping
│   └── course-plan.md            # course plans (15-week and 16-week sprint variants)
├── chapters/
│   ├── 01-introduction/
│   │   ├── README.md             # the chapter body
│   │   ├── exercises.md          # individual practice exercises
│   │   └── resources.md          # curated open resources for this chapter
│   └── ...                       # one directory per chapter
├── templates/                    # reusable project & document templates
├── assets/diagrams/              # SVG exports of complex diagrams, when one is needed
├── code/                         # runnable versions of the chapters' code examples
├── tools/                        # build and check scripts (footnotes, links, EPUB)
├── latex/                        # print (PDF) build
└── .claude/skills/               # agent skills, including the repository scorecard
```

## House style

- **Structure per chapter:** a short "Where we are / why this matters" opener, then
  numbered sections matching `SUMMARY.md`, then a footer of three bullets: **Key
  takeaways** (pointing at the conclusion section), a link to **Exercises**, and a link
  to **Open resources**.
- **Voice:** direct, second person ("you"), concrete. Explain the *why* behind each
  practice, not just the *how*. Use a running example or case study where it helps.
- **Diagrams:** use [Mermaid](https://mermaid.js.org/) fenced code blocks (```` ```mermaid ````)
  so they render on GitHub and in mdBook. Keep an SVG export in `assets/diagrams/`
  if the diagram is complex.
- **Diagram text alternatives:** give every diagram an `accTitle:` line, right after the
  diagram-type line, that says in one sentence what the figure shows. It becomes the alt
  text on the site and in the EPUB and PDF editions, and the figure caption in print;
  `tools/check-diagrams.py` fails without it. When a figure carries detail that the
  surrounding prose does not repeat (a class's members, a chart's values), follow it with a
  long description that a reader can use in place of the image:
  `<details class="figure-description">`, then `<summary>Text description of the …</summary>`
  on the next line, a blank line, the description in Markdown, a blank line, and
  `</details>`. The site shows it collapsed, the EPUB and PDF editions show it open, and
  print drops it.
- **Callouts:** use blockquotes with a bold lead‑in, e.g. `> **Principle.** …`,
  `> **Pitfall.** …`, `> **Case study.** …`.
- **Terminology:** bold a term the first time you define it. Keep to US spelling.
- **Code examples:** call the per-language copies of an example its *language versions*
  and the pseudocode copy the *Generic version*, never "tabs", "fences", or "variants" —
  each EPUB, PDF, and printed edition shows only one of them. Text that only makes sense on
  the website (the tab row, `?lang=`) goes inside `<div class="web-only">` … `</div>`, with a
  blank line after the opening tag and before the closing one; the edition builds drop it.
- **Line length:** wrap prose around 90–100 columns to keep diffs reviewable.

## Making a change

1. Fork and branch: `git checkout -b improve-chapter-10-mcdc`.
2. Edit Markdown. Preview locally with `mdbook serve` if you have
   [mdBook](https://rust-lang.github.io/mdBook/) installed.
3. Run `python3 tools/check-footnotes.py` (citation numbering),
   `python3 tools/check-diagrams.py` (diagram text alternatives), and
   `python3 tools/check-sources.py` (do the cited URLs still resolve?), or at least verify
   any new links by hand.
4. Open a pull request describing *what* changed and *why*, and cite sources for any
   new claims.

## Reporting issues

Open an issue for anything from a typo to a conceptual gap or a broken link. If you
know the fix, a PR is even better. Suggestions for new open resources are welcome.
