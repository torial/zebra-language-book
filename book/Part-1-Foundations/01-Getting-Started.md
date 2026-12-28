# 01: Getting Started

![](../img/zebra-professor.png)

**Audience:** All  
**Time:** 30 minutes  
**Prerequisites:** A terminal and a text editor you can use (new to both? [00: Before You Start](00-Before-You-Start.md))  
**You'll learn:** Install Zebra, run your first program, understand the toolchain

---

## The Big Picture

Zebra is a **modern, statically-typed language** that prioritizes **safety, clarity, and correctness**. It combines ideas from Python, C#, Objective-C, and Eiffel into a pragmatic language for building robust systems.

This book teaches you to write Zebra code fluently. By the end, you'll understand:
- How Zebra's type system catches bugs at compile time
- Why nil tracking and error handling are first-class citizens
- How to write clean, expressive code that reads almost like pseudocode

Let's get your environment set up and run your first program.

---

## What is Zebra?

**Short version:** A statically-typed language that feels dynamic, with compile-time safety guarantees that prevent entire categories of bugs.

**Key properties:**
- **Compiled** — Zebra code compiles to Zig (which then compiles to machine code)
- **Strongly typed** — Types are checked at compile time, preventing type mismatches
- **Nil-safe** — You explicitly mark values that can be `nil`, preventing null pointer errors
- **Error-aware** — A function that can fail says so (`throws`); every caller either handles the error (`catch`) or passes it on explicitly (`?`), so a failure cannot be silently dropped
- **Expressive** — Clear, readable syntax that emphasizes intent over cleverness

**Who uses it:** People building systems where reliability matters (CLI tools, servers, data processing, embedded systems).

---

## Installation

> **Which Zebra this book targets.** The book tracks Zebra **0.9.2**, the current
> release, and every example in it is checked against that release on each change.
> Earlier releases lack parts of what the later chapters teach (0.9.1 added
> several-target assignment, chained comparisons and `sys.targetOs()`; the 0.9.0 release
> candidates lack the GUI chapter's toolbars, trees, `g.scope` and hotkeys), and 0.9.2
> changed a few answers a 0.9.1 program may see (`--` now ends a program's flags, and
> `orelse` on a value that cannot be nil is refused; the release notes list them all), so
> install 0.9.2. `zebra --version` tells you what you have.

A release is one folder: the `zebra` compiler, the Zig toolchain it was built and tested
with, the language guide and the examples. **You do not need to install Zig
separately** — Zebra compiles your program to Zig and builds it with the bundled copy.

### Windows (PowerShell)

```powershell
irm https://raw.githubusercontent.com/torial/zebra-language/main/install/install.ps1 | iex
```

This installs to `%USERPROFILE%\.zebra\current` and adds it to your user `PATH`. Open a
**new** terminal so the `PATH` change takes effect, then:

```
zebra --version
```

### Linux and macOS

```sh
curl -fsSL https://raw.githubusercontent.com/torial/zebra-language/main/install/install.sh | sh
```

This installs to `~/.zebra/current` and prints the `export PATH=...` line to add to your
shell profile (`~/.bashrc`, `~/.zshrc`). Add it, open a new terminal, then run
`zebra --version`.

### Updating

```
zebra up            # download the latest release, verify it, swap it in
zebra up --check    # only report whether a newer release exists
```

### Editor support (VS Code)

Each release also carries a VS Code extension, `zebra-vscode-<version>.vsix`. Besides syntax
colouring, it gives you the compiler's own diagnostics as you type, hover, go-to-definition,
rename, completion and formatting -- all from `zebra lsp`, the language server built into the
compiler you just installed. Download the `.vsix` from
[the latest release](https://github.com/torial/zebra-language/releases/latest), then in VS Code
open the **Extensions** view, choose **Install from VSIX...** from its `...` menu, and pick the
file. From a terminal:

```
code --install-extension zebra-vscode-<version>.vsix
```

The extension runs the `zebra` on your `PATH`; its
[README](https://github.com/torial/zebra-language/blob/main/editors/vscode/README.md) covers
the settings and what it does not do yet.

### Manual install

Download the archive for your platform from
[the Releases page](https://github.com/torial/zebra-language/releases), unpack it anywhere,
and put that folder on your `PATH`.

### From source

Building from source needs **Zig 0.17.1** on your `PATH` -- the version in the repository's
`.zig-version` (other versions are not supported):

```bash
git clone https://github.com/torial/zebra-language.git
cd zebra-language
zig build
```

The compiler is `zig-out/bin/zebra` (`zebra.exe` on Windows). Add `zig-out/bin` to your
`PATH` so `zebra` works from any directory. A source build uses the Zig on your `PATH`
to build your programs too.

---

## Your First Program

Create a file named `hello.zbr`:

```zebra
# file: hello.zbr
# teaches: hello world, the print function
# chapter: 01-Getting-Started

def main()
    print("Hello, Zebra!")
```

Run it:

```bash
zebra hello.zbr
```

**Output:**
```
Hello, Zebra!
```

Above that line Zebra prints a few of its own (`compiling: hello.zbr`, `parsing...`,
`parsed OK`, `resolved OK`, `wrote ...`). They are progress, not errors, and they go to the
error stream, so `zebra hello.zbr > out.txt` puts only `Hello, Zebra!` in the file.

### What just happened?

1. **`def main()`** — Defined the entry point function. Zebra runs `main` automatically when the program starts.
2. **`print("...")`** — Printed text to the console.
3. **`zebra hello.zbr`** — Compiled and ran the program.

That's the whole program. No class wrapper, no boilerplate.

**Indentation is the structure.** `print` is indented four spaces under `def main()`,
which is what makes it part of `main`. There are no braces and no `end`: a block is the
lines indented under the line that opens it, and it ends at the first line indented
less. Keep to four spaces.

### If you're new to programming

> A **function** is a reusable block of code. `main` is special — it runs automatically when you start the program.
>
> A **statement** is an instruction. `print("Hello, Zebra!")` is a statement that outputs text.
>
> Larger programs often group related code into **classes** (Chapter 07). Small scripts don't need them.

### If you know Python

```python
# Python
print("Hello, World!")

# Zebra — same call syntax
print("Hello, Zebra!")
```

Where Python's entry point is implicit (top-level statements run at import), Zebra's is explicit (you define `main`). The clarity scales: as programs grow you can group code into classes and modules without reshaping the entry point.

### Verbosity dial — annotations are optional when the type is obvious

Zebra has full type inference. You can write either:

```zebra
def main()
    var name: str = "World"        # explicit — annotation aids the reader
    var age: int = 30
    var pi: float = 3.14159
    print("${name} is ${age}")
```

or, equivalently:

```zebra
def main()
    var name = "World"             # inferred from the literal
    var age = 30
    var pi = 3.14159
    print("${name} is ${age}")
```

Both compile to the same Zig. **Use annotations when they aid the reader** (function signatures, public class fields, hairy generic returns) and **drop them when the right-hand side already makes the type obvious** (literals, named-constructor calls, expressions whose return type is plain). The book mostly uses the inferred form going forward; you'll see explicit annotations where they earn their keep.

You can also still use the class-based entry point if you prefer it (older code does):

```zebra
class Main
    static
        def main
            print("Hello, Zebra!")
```

Both forms work. Bare `def main()` is the recommended default for scripts and small programs.

---

## The Toolchain

Zebra's workflow is:

```
hello.zbr (Zebra code)
    ↓
zebra compiler
    ↓
hello.zig (Zig code)
    ↓
zig compiler
    ↓
hello.exe (Executable)
    ↓
Run: ./hello
```

**Why two steps?** Zebra targets Zig because Zig is:
- Low-level (good for systems programming)
- Safe (catches undefined behavior at compile time)
- Explicit (no hidden magic)
- Fast (compiles to efficient machine code)

As a Zebra programmer, you mostly ignore the Zig step. You write `.zbr`, run `zebra <file>`, and get a fast executable.

---

## Common Commands

```bash
# Compile and run
zebra hello.zbr

# Fast check: parse and type-check only (~60 ms), no Zig build.
# It can pass on a program that would still fail to build -- use --check-full for that.
zebra -c hello.zbr

# Full check: everything short of running (the front end plus Zig's analysis)
zebra --check-full hello.zbr

# Optimised build (the default is a debug build)
zebra --release hello.zbr

# Run the def test_*() functions in a file
zebra test hello.zbr

# Keep the generated Zig for inspection
zebra --emit-zig --output-dir out hello.zbr

# Every command and flag
zebra --help
```

Flags are exact: whole words take two dashes (`--release`), single letters one (`-c`),
and an unrecognised flag is an error rather than being ignored.

---

## Your Second Program (A Little Interesting)

```zebra
# file: greet.zbr
# teaches: variables, string interpolation
# chapter: 01-Getting-Started

def main()
    var name = "World"
    print("Hello, ${name}!")
```

**Output:**
```
Hello, World!
```

### What's new?

- **`var name = "World"`** — Declared a variable named `name` and initialized it with `"World"`. The type `str` is inferred from the literal; you could also write `var name: str = "World"` if you wanted to make the type explicit.
- **`"Hello, ${name}!"`** — String interpolation: `${name}` is replaced with the value of `name`.

---

## Understanding Errors

When you make a mistake, Zebra tells you clearly:

```zebra
def main()
    var count = 5
    print("Hello " + count)  # ❌ Can't add string + number
```

**Error:**
```
greet.zbr:3:11: error: cannot concatenate 'str' and 'int' — call .toString() on it, or use string interpolation
    print("Hello " + count)  # ❌ Can't add string + number
          ^
```

**What it means:**
- **File and line:** `greet.zbr:3:11` — error at line 3, column 11, pointing at the start of `"Hello "`
- **Error type:** "cannot concatenate 'str' and 'int'" — `+` doesn't mix strings and numbers in Zebra
- **The problem:** `+` expects both sides to be strings (or both numbers), but got `"Hello "` (a string) and `count` (an int)

**Fix:** Put the value inside the text with `${...}` (string interpolation):
```zebra
print("Hello ${count}")
```

Or convert it and join the two strings:
```zebra
print("Hello ".concat(count.toString()))
```

---

## Project Structure (Thinking Ahead)

As programs grow, organize them:

```
my-project/
├── main.zbr          # Entry point
├── utils.zbr         # Helper functions
├── data.zbr          # Data structures
└── lib/
    └── db.zbr        # Database utilities
```

Later chapters will show how to use multiple files. For now, keep everything in one `.zbr` file.

---

## Using Other Files: `use` and `exposing`

When your program spans multiple files, Zebra's `use` statement imports another module:

```zebra
# file: math_utils.zbr
def square(n: int): int
    return n * n

def cube(n: int): int
    return n * n * n
```

```zebra
# file: main.zbr
use math_utils exposing square

def main()
    var answer = square(5)
    print(answer)  # 25
```

> **Naming note:** inside an `ensure` block (Chapter 14), `result` means the function's return value. Everywhere else it is an ordinary name, so `var result = ...` is fine — but avoid it in a function that has an `ensure`, where it would be ambiguous to a reader.

### Selective Imports with `exposing`

`use math_utils` brings the module into scope as `math_utils.square(5)`. Adding `exposing square` lifts the name in directly so you can call `square(5)` without the prefix. You can expose multiple names at once:

```zebra
use math_utils exposing square, cube
```

This keeps your code clean when you use many names from a module. You'll see `use...exposing` extensively in later chapters.

---

## Exercises

### Exercise 1: Customize the Greeting

Modify `hello.zbr` to:
1. Declare a variable for your name
2. Print a greeting using that variable

<details>
<summary>Solution</summary>

```zebra
def main()
    var my_name = "Alice"
    print("Hello! My name is ${my_name}.")
```

**Output:**
```
Hello! My name is Alice.
```

**Why this works:** We declared `my_name` (inferred as `str`), then used it in interpolation.

</details>

### Exercise 2: Combine Multiple Variables

Create a program that:
1. Declares three variables: `first_name`, `last_name`, and `age`
2. Prints a sentence combining all three

<details>
<summary>Solution</summary>

```zebra
def main()
    var first_name = "Bob"
    var last_name = "Smith"
    var age = 30
    print("My name is ${first_name} ${last_name} and I'm ${age} years old.")
```

**Output:**
```
My name is Bob Smith and I'm 30 years old.
```

**Why this works:** We declared three variables — two strings and one integer, all inferred from their literals — and used all three in a single string interpolation.

</details>

---

## Next Steps

- → **02-Values-and-Types** — Dive into Zebra's type system
- → **03-Collections** — Work with Lists and HashMaps
- 🏋 **Project-1-CLI-Tool** — Build something real

---

## Key Takeaways

- **Zebra is compiled** — Code becomes fast executables
- **Entry point is explicit** — Every program defines `main` (top-level `def main()`, or `Main.main` inside a class for larger programs)
- **Type annotations are optional** — Use them where they aid the reader; lean on inference when the right-hand side is obvious
- **Strings use interpolation** — `"${variable}"` is easier to read than concatenation
- **Errors are clear** — The compiler helps you fix problems
- **Simple programs are simple** — Print and variables are enough for Hello World

---

## Troubleshooting

**"zebra: command not found"**
→ Zebra isn't in your PATH. Check the installation instructions for your OS.

**"error: file not found: hello.zbr"**
→ Make sure you're in the directory with `hello.zbr`. Try: `ls hello.zbr`

**"error: cannot concatenate 'str' and 'int'"**
→ You mixed types (like string + number). Use `toString()` or string interpolation instead.

**I want the executable itself**
→ `zebra hello.zbr` builds in a temporary folder and runs the program. To keep the
executable, build it to a path: `zebra --emit-exe=hello hello.zbr` (`.exe` is added
on Windows), then run `./hello` (Unix/Mac) or `hello.exe` (Windows).

---

**Ready?** Head to **02-Values-and-Types** and learn the full type system.
