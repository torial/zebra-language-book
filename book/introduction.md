# The Zebra Programming Language

![](img/zebra-reading.png)

A guide to Zebra for every level of experience. If you have never programmed, read it
from the start: chapter 00 begins before the first line of code. If you already
program, start with the quickstart and a "Coming from" page, then jump to the
chapters you need; the appendices are the reference.

Zebra is a statically-typed, compiled language with Python-flavoured syntax
(by way of Cobra). It compiles to Zig, and from there to native code. The
language and compiler live at
[github.com/torial/zebra-language](https://github.com/torial/zebra-language);
this book's source is at
[github.com/torial/zebra-language-book](https://github.com/torial/zebra-language-book).

## How the book is organised

| Part | What it covers |
|---|---|
| **Part 1: Foundations** | Installing the toolchain, values and types, collections, functions, control flow, strings. |
| **Part 2: Objects and Interfaces** | Classes, structs and unions, interfaces, composition and mixins, properties, modules. |
| **Part 3: Advanced Features** | Nil tracking, exception-based error handling (`throws`, `raise`, `catch`), generics, contracts, memory and lifetimes, concurrency, pipelines. |
| **Part 4: Practical Projects** | Three worked projects (a CLI tool, an HTTP server, a text-analysis tool) plus GUI applications. |
| **Part 5: Ecosystem** | Standard library tour, file I/O, regular expressions, FFI, the build system, testing. |
| **Appendices** | Grammar, standard library, troubleshooting, and attribute references. |
| **Quick References** | A 30-minute quickstart, a one-page syntax cheat sheet, and copy-paste patterns for common tasks. |

## Where to start

- **Never programmed?** Start with [00: Before You Start](Part-1-Foundations/00-Before-You-Start.md)
  (terminals, editors, indentation) and read the book in order.
- **New to Zebra, but you program?** Start with [01: Getting Started](Part-1-Foundations/01-Getting-Started.md)
  and read Part 1 in order.
- **Coming from Python or JavaScript/TypeScript?** Read
  [Coming from Python](reference/coming-from-python.md) or
  [Coming from JavaScript and TypeScript](reference/coming-from-javascript.md) first:
  the habits that carry over, and the ones that do something different here.
- **Deciding whether to run it in production?** [Production Limits](Part-5-Ecosystem/22d-Production-Limits.md)
  says what fails how, and what does not exist yet.
- **In a hurry?** Read the [30-Minute Quickstart](reference/quickstart.md), then keep the
  [Syntax Cheat Sheet](reference/cheatsheet.md) open while you work.
- **Coming from an OOP language?** Chapters 07–10b, then 11 and 12.
- **Interested in safety features?** Chapters 11 (nil tracking), 12 (results), 14 (contracts), 14b (lifetimes).

Use the sidebar (or the `←` / `→` keys) to move between chapters, and the search icon
(or `S`) to search the whole book.

## Status

The chapters are re-verified against the current Zebra compiler on a rolling basis;
`validate-examples.py` in the repository is the source of truth for which code examples
compile. Found a mistake? See
[CONTRIBUTING.md](https://github.com/torial/zebra-language-book/blob/main/CONTRIBUTING.md).
