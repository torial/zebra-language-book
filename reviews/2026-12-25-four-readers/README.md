# Four-reader review, 2026-12-25

Four reviewers each read the book as one kind of reader, along a path through the
chapters that reader would take, and reported where they got lost, were misled, or
would have stopped. The reports are beside this file:

| reader | path | report |
|---|---|---|
| never programmed | intro, ch 1-5 | [nondev.md](nondev.md) |
| Python developer | 30-minute quickstart, ch 1, 2, 4, 7, 11, 12 | [python.md](python.md) |
| JS/TS web developer | ch 1-3, 8, 11, 12, 15, 20 | [webdev.md](webdev.md) |
| Java/C#/Go back-end engineer | ch 1, 12, 14b, 14c, 20, 22b, 22c, projects | [backend.md](backend.md) |

They ran examples on a development build slightly newer than 0.9.1. Every finding
acted on below was checked against the 0.9.1 language reference first.

## Fixed (commit "Corrections from a four-reader review")

int + float takes the wider type (02, 07); `.len` counts bytes (02, quickstart); no
truthiness (02); an early exit narrows (11); the `?` exception inside a def with a
`catch` (12); `parse_int` really parses (12); a panic in any thread ends the program
(14c); SQLite bound parameters and `lastError()` (19); `platform()` / `option()` are
recorded, not applied (22b); `toInt` / `tryInt` (Appendix B); the `if(cond, a, b)`
takeaway, `list.remove(position)`, the concatenation fix, `--emit-exe`, and the
"Forgetting the condition" mistake (01, 03, 05).

## Filed against the compiler

- GH-165: an interface method named `error` (any Zig keyword) failed inside zig.
- GH-166: `Json.parseStrict` with a `List` field failed inside zig, not at `-c`.
- GH-167: `platform()` / `option()` are silently ignored by `zebra build`.

## Open: decisions about the book's shape

Each reviewer's single biggest ask was structural, not a correction:

1. **Who is the book for?** The introduction says experienced programmers; chapter
   metadata says "Audience: All". A non-programmer cannot install or run anything
   from chapter 1 (no terminal, no editor, no indentation rule), and chapter 2 opens
   with overflow and literal suffixes. Either say plainly that programming experience
   is assumed, or add a real on-ramp and move number details later.
2. **"Coming from Python" and "Coming from JavaScript/TypeScript" pages** after
   chapter 1, with runnable lines and outputs: `/` and `%` on negatives, byte `.len`,
   no truthiness, what assignment copies; `=>` to `def(x) = ...`, `??` to `orelse`,
   `?.`, no async/await, no npm.
3. **A "Production limits" chapter**: what panics, what only prints, what ends the
   process; memory under load (`allocate` in a request handler); what does not exist
   yet (cross-compiling, packages, a mutex type).

Not yet acted on, smaller: `map` / `filter` / `reduce` and `?.` are never taught (03,
11, 15); no HTTP client example or nested-JSON example (19, 20); the indentation rule
is never stated (01); chapter 4's `capture` and line 591's claim about inline `def(T): R`
parameter types; chapter 7's `this.x` / `.x` / bare `x` rule; uninitialised `var name: str`
(07 vs 02 and 11); value vs reference semantics promised by 02:8 and never covered;
14c `submit` queues vs waits; unbacked performance numbers (20:511, 01:237).
