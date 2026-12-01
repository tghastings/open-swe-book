# Runnable code examples

Nearly every code snippet in the book's chapters lives here as a runnable file with a
test, and CI runs all of them on every change under `code/` (`run-all.sh`,
`.github/workflows/code-tests.yml`). The directory number is the chapter number:

```
code/ch06/python/   # Chapter 6 examples, Python
code/ch06/go/       # the same examples, Go (where a multi-language tab exists)
...
```

Conventions:

- **Python** files run with `python3 <file>` (plain `assert`-based checks run on import)
  or `pytest` where a test file exists.
- **Java** files compile with `javac` and run with `java -ea` (single-file source launch;
  `-ea` turns on `assert`), or under JUnit where the file is a test class.
- **JavaScript** files run with `node <file>` (Node ≥ 20, built-in `node:assert`).
- **TypeScript** files type-check with `tsc --strict` and run with
  `node --experimental-strip-types <file>` (Node ≥ 22.6).
- **Go** files run with `go run <file>` or `go test` for `_test.go` files.
- **Ruby** files run with `ruby <file>` (built-in `raise`/minitest checks).
- Each file states, in a header comment, the chapter section it appears in. The book
  text and these files are kept in sync by hand — if you change one, change both.

License: MIT, like all code in this book (prose is CC BY-SA 4.0).
