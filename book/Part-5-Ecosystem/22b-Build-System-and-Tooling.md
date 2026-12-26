# 22b: Build System and Tooling

![](../img/zebra-builder.png)

**Audience:** All — required for any multi-file project  
**Time:** 120 minutes  
**Prerequisites:** 01-Hello-World, 04-Functions-and-Scope  
**You'll learn:** The `zebra` compiler's subcommands, the project build system (`zebra build` + `Build` module), the REPL, dead-code analysis, and the DAP debugger

---

## The Big Picture

Up to this point every example has been a **single `.zbr` file** run with
`zebra hello.zbr`. That works for examples and small tools. Real projects need:

- **Multi-file builds** — `src/main.zbr` plus a dozen modules, all compiled into one binary
- **Optimization** — `zebra build --release` for what you ship
- **Target settings** — `platform` and `option` are recorded in the build file but **not
  applied yet** (GH-167): `zebra build` builds for the machine it runs on
- **Library targets** — produce a `.dll` / `.so` for plugin use
- **A REPL** — try a snippet without writing a file
- **A debugger** — set breakpoints, inspect variables
- **Dead-code analysis** — find functions and union arms you forgot to remove

This chapter covers the tooling that turns Zebra from a scripting language
into a project-shaped language.

---

## Compiler Subcommands

`zebra` is a single binary with several subcommands. Run `zebra --help` for
the full list, or see Appendix E, which lists every command and flag; the everyday ones:

| Command | What it does |
|---|---|
| `zebra file.zbr` | Compile and run a single file |
| `zebra build` | Project build — reads `build.zbr` (see below) |
| `zebra repl` | Launch the interactive REPL |
| `zebra test file.zbr` | Run the test suite in `file.zbr` (see Chapter 22c) |
| `zebra check file.zbr` | Dead-code analysis — unused functions and union arms |
| `zebra debug file.zbr` | Launch under `lldb-dap` for breakpoint debugging |
| `zebra fmt file.zbr` | Normalise formatting in place (`--check` to only report, `--print` to write to stdout) |
| `zebra up` | Update an installed release (`--check` reports only; `--to VER` picks a version) |
| `zebra --emit-zig file.zbr` | Emit the generated Zig source instead of compiling |

The default subcommand (no flag) is "compile and run." Almost all your
day-to-day work goes through this or `zebra build`.

---

## Single-File Workflow

For a single file, `zebra` does everything in one step:

```bash
$ zebra hello.zbr
Hello, world!
```

Under the hood the compiler:
1. **Parses** `hello.zbr` into an AST
2. **Resolves** identifiers and types
3. **Type-checks** the program
4. **Emits Zig source** to a temp directory
5. **Invokes `zig build-exe`** on the generated Zig
6. **Runs the resulting binary**

If you want to inspect the intermediate Zig, use `--emit-zig`:

```bash
$ zebra --emit-zig hello.zbr > hello.zig
$ head -20 hello.zig
const std = @import("std");
const _allocator = std.heap.page_allocator;
...
```

Or `--output-dir DIR` to keep the generated files in a project directory:

```bash
$ zebra --output-dir build/ hello.zbr
# generates build/hello.zig + build/zig-out/bin/hello[.exe]
```

The output directory becomes a normal Zig project — useful if you want to
hand-tune the build or audit what got generated.

---

## The REPL

Launch with `zebra repl`. Enter Zebra statements one at a time:

```
$ zebra repl
Zebra REPL  (:help for commands, Ctrl-D to exit)
>>> var x = 10 + 5
>>> print(x)
15
>>> def double(n: int): int
...     return n * 2
>>> print(double(x))
30
```

A bare expression such as `double(x)` is evaluated but not echoed — wrap it in
`print(...)` to see its value.

The REPL uses an **accumulation model** — each input is appended to a
running session, recompiled, and re-run; only the new output is shown.
Redefining a name is refused (the compiler reports the redeclaration), so
use `:clear` to start over.

### REPL commands

All REPL commands begin with `:`.

| Command | Action |
|---|---|
| `:help` (or `:h`) | List all REPL commands |
| `:clear` | Reset the accumulated session — start fresh |
| `:history` | Print everything entered so far |
| `:save <file.zbr>` | Save the current session to a `.zbr` file |
| `:quit` (or `:q`, or Ctrl-D) | Quit |

### Multi-line input

A line that starts a declaration (`def`, `class`, `struct`, `interface`,
`extend`) switches the REPL to continuation mode and shows `...`:

```
>>> def factorial(n: int): int
...     var r = 1
...     for i in 2..n + 1
...         r = r * i
...     return r
...
>>> print(factorial(6))
720
```

Finish a definition with an **empty line** — press Enter on a blank `...` line — and
the REPL submits it. The body can be as long as you like. (Before Zebra 0.9.0-rc3 a
definition was submitted after its first body line, so only one-line bodies worked.)

### When the REPL helps

The REPL is great for:
- Trying syntax you're not sure about ("does this expression parse?")
- Exploring a module's API interactively
- Quick math or one-off computations
- Demonstrating language features to others

It's not a replacement for `.zbr` files for real work. There's no
incremental compilation yet — each new input recompiles the entire
accumulated session. Long sessions get slow.

---

## Project Builds: `zebra build`

For anything bigger than a single file, write a `build.zbr` file in your
project root and run `zebra build`. The `build.zbr` file is a regular
Zebra program; its `main()` function declares the build targets.

```zebra
# file: build.zbr
# A minimal build script

def main()
    var b = Build.new()
    b.exe("myapp", "src/main.zbr")
```

That's the whole build script. Run it from the project root:

```bash
$ zebra build
# compiles src/main.zbr → zig-out/bin/myapp[.exe]
```

The `Build` module is **built-in** — no `use` import is needed.

### Why a Zebra file for builds?

Many languages use a custom DSL (Make, CMake, package.json) for builds. Zig
uses Zig itself for `build.zig`. Zebra follows Zig's lead: your `build.zbr`
is real Zebra, so you can compute target names, loop over files, and call
helper functions — anything you'd do in a regular program.

---

## The Build Module API

The `Build.new()` call returns a build context. Add targets with `b.exe()`
and `b.lib()`. Each target supports method chaining:

```zebra
# file: build.zbr
# teaches: imperative-style build script
# chapter: 22b-Build-System-and-Tooling

def main()
    var b = Build.new()

    # exe(name, entry_source) → BuildTarget
    var app = b.exe("myapp", "src/main.zbr")
    # app.platform("x86_64-linux")     # not applied yet: zebra build refuses it (GH-167)
    # app.option("optimize", "Debug")  # not applied yet: zebra build refuses it (GH-167)

    # lib(name, entry_source) → BuildTarget (stub for now)
    var support = b.lib("support", "src/support.zbr")

    # linkLib records a dependency edge
    app.linkLib(support)

    # b.run() — compile all exe targets
    b.run()
```

### BuildTarget chain methods

`platform`/`option`/`linkLib` are documented as returning the target — but in
today's compiler, chaining two of them together (`t.platform(...).option(...)`,
or `b.exe(...).option(...)` directly) fails to compile, whichever position the
chain is in (bare statement, `var` init, or after a stored target). Call each
one as its own statement on a stored target instead.

`platform` and `option` are not applied yet. Since Zebra 0.9.2, `zebra build`
refuses a target that calls either one, naming the target and the value, and
builds nothing. Before 0.9.2 they were recorded and silently ignored, so the
build was for the host at the default optimisation (GH-167):

```text
build: app: platform("aarch64-linux") is not applied yet: zebra build cannot cross-compile, so it would build for this machine. Remove the call to build for this machine.
```

For an optimised build, pass `--release` on the command line: `zebra build --release`.

| Method | Effect |
|---|---|
| `b.exe(name, entry)` | Add an executable target |
| `b.lib(name, entry)` | Add a library target (stub — prints a placeholder message at build time) |
| `b.run()` | Compile all registered exe targets |
| `target.platform(str)` | A target triple (e.g. `"aarch64-linux"`). **Not applied yet: `zebra build` refuses it** (GH-167) |
| `target.option(key, val)` | A key/value for the target. **Not applied yet: `zebra build` refuses it** (GH-167); use `zebra build --release` for an optimised build |
| `target.linkLib(other)` | Record a dependency on another target |
| `b.dependency(name, ver)` | Reserve a package-manager dependency (post-1.0 stub) |

### How `b.run()` works

For each `exe` target, `b.run()`:
1. Builds the entry module and every module it `use`s into `zig-out/bin/<name>`
   (`.exe` on Windows), as a run would, with `--release` / `--turbo` passed on
2. Refuses, before building anything, a target that calls `platform` or `option`:
   neither is applied yet (GH-167). The binary is for the host, at the optimisation
   `--release` chose

`lib` and `test_` targets are stubs — they print a "not yet implemented"
message. Library output is on the post-1.0 roadmap.

### `b.dependency()` — package manager stub

```zebra
b.dependency("some-pkg", "0.1.0")
```

This is a no-op today. It records the request so a future package manager
can read it from your `build.zbr`. Including it now keeps your scripts
future-compatible.

---

## Declarative Style (Recommended)

Omit the `b.run()` call entirely. `zebra build` automatically calls it
after `main()` returns:

```zebra
# file: build.zbr
# teaches: declarative-style build script
# chapter: 22b-Build-System-and-Tooling

def main()
    var b = Build.new()
    var t = b.exe("myapp", "src/main.zbr")
    # no b.run() needed — zebra build calls it automatically
```

The auto-run is a no-op if you also called `b.run()` explicitly, so both
styles work. **Prefer declarative** — it matches Zig's `build.zig`
convention and reads more like a manifest.

---

## Compiler Flags

These flags apply to `zebra file.zbr` (the single-file form). The
project build takes `--release`, `--turbo`, `--cpu=` and `--single-threaded` on the
`zebra build` command line, for every target (`target.option(...)` is not applied yet, and `zebra build` refuses it).

| Flag | Effect |
|---|---|
| `--emit-zig` | Write generated Zig source to stdout instead of compiling |
| `--emit-exe=PATH` | Build once and keep the executable at `PATH` (`.exe` added on Windows); do not run it |
| `--print-signatures` | Check the file, then print its functions' and types' signatures as JSON; no build (for tools that would otherwise scrape `def` lines) |
| `--single-threaded` | Promise no threads: the allocator drops its mutex; spawning a thread is then a compile error |
| `--keep-temp` | Keep the scratch build directory and print where it is (it is kept anyway when the build fails) |
| `--output-dir DIR` | Write generated Zig files to `DIR/` (project-style output) |
| `--release` | Build optimised; contracts still fire |
| `--turbo` | Strip all contract checks (`require`/`ensure`/`invariant`) — see Ch14; `assert` still fires |
| `--coverage` | Write line coverage to `zebra-coverage.json` on exit (also `zebra test --coverage`) |
| `--census` | Count every allocation by source line; report on stderr and in `zebra-census.json` at exit (Chapter 14b) |
| `--census=host` | The census compiled in but not started: the program or its embedding host calls `_zbr_cens_install()` to open the window |
| `-c --strict` | Front-end check that also reports what the editor reports (an annotated local whose initialiser has no inferable type) |
| `--source-root DIR` | Spell source paths in the generated Zig relative to `DIR`, so builds on two machines produce the same text |
| `--warnings-as-errors` | Fail the compile on any warning (e.g. a call to a `@deprecated` function) |
| `--cpu=VALUE` | Pass `-mcpu=VALUE` to Zig (e.g. `native`, `x86_64+avx2`) |
| `--gui-backend=libui_ng` | Use native OS controls (Win32/GTK3/Cocoa) |
| `--scaffold-only` | With `--gui-backend`: write the GUI project beside the emitted code; do not build or run it |
| `--allow-inference-guess` | One-release migration aid: guess a type the compiler cannot infer, with a warning, instead of refusing |

`--release` and `--turbo` are **independent** and compose: `--release`
optimises, `--turbo` strips contracts, and neither implies the other. A
shipping build is `zebra --release --turbo app.zbr`. `--cpu` matters for SIMD
(Chapter 19 covers SIMD vector types).

Retired flags: `--gui-backend=glfw` (the Dear ImGui backend), `--zig-backend`,
and `zebra debug --listen` were removed on 2026-09-15, and the Zig-implemented
bootstrap compiler they delegated to (`zebra-bootstrap.exe`) was deleted the
next day. `glfw` is refused by name; the other two are unrecognised flags.
`--gui-backend=tui` is refused by name on Zig 0.17: the terminal-UI backend is built on
ZigZag, which does not support 0.17 yet.

---

## Dead-Code Analysis: `zebra check`

`zebra check file.zbr` walks your module graph and reports:

- **Unused union arms** — variants that no `branch` ever matches
- **Unreachable functions** — top-level `def` declarations never called

```bash
$ zebra check src/codegen.zbr
warning: union arm 'Type_.str_slice' never matched
warning: def 'genDebugPrint' never called
```

Output is one warning per line on stdout. Exit code is `0` whether or not
warnings were emitted — `zebra check` is informational, not a gate.

**Use it before refactors.** Dead code can hide subtle bugs (a function
you thought was being called isn't) and bloats the binary. Running
`zebra check` over your module catches both.

**Limitations:**
- Doesn't detect unused class methods (only top-level `def`)
- Doesn't detect unused fields
- Doesn't detect unused parameters

Future versions may extend coverage.

---

## Debugging: `zebra debug`

`zebra debug file.zbr` compiles the program and launches it under
`lldb-dap`, relaying the Debug Adapter Protocol over its own stdin/stdout.
An IDE starts `zebra debug` as its debug adapter and gets:

- **Breakpoints** at any `.zbr` source line
- **Stepping** (step over / into / out)
- **Variable inspection** at the current frame
- **Stack traces** with proper `.zbr` file:line mapping

The compiler emits `// zbr:file:line` markers in the generated Zig, so the
DAP proxy translates lldb-dap's `.zig` locations back to your `.zbr` source
automatically.

### IDE setup

VS Code: install the [LLDB-DAP extension] and add to `.vscode/launch.json`:

```json
{
    "version": "0.2.0",
    "configurations": [{
        "type": "zebra",
        "request": "launch",
        "name": "Debug",
        "program": "${workspaceFolder}/src/main.zbr"
    }]
}
```

ZebraIDE has a **Debug** button in the toolbar that wires this up
automatically — see `docs/DEBUGGING.md` for full details.

### Standalone DAP

A custom tool drives the relay the same way an IDE does: start
`zebra debug src/main.zbr` as a child process and speak DAP on its stdin and
stdout. (An older `zebra debug --listen PORT` socket mode was removed on
2026-09-15; the relay is stdio-only.)

### Prerequisites

You need `lldb-dap` installed and on `PATH`. On Windows, the LLVM installer
includes it. The compiler emits a clear error message if it can't find it.

---

## Real World: A Multi-Module Project

Here's a realistic project layout for a CLI tool that uses three modules:

```
my-tool/
├── build.zbr                  # build script
├── src/
│   ├── main.zbr               # entry point
│   ├── cli.zbr                # argument parsing
│   └── work.zbr               # core logic
└── test/
    └── work_test.zbr          # tests for work.zbr
```

### `src/main.zbr`

```zebra
use cli
use work

def main()
    var opts = cli.parse_args(sys.args())
    work.run(opts)
```

### `src/cli.zbr`

```zebra
class Options
    var verbose: bool = false
    var input_path: str = ""

def parse_args(args: List(str)): Options
    var opts = Options()
    # ... parse args ...
    return opts
```

### `src/work.zbr`

```zebra
use cli

def run(opts: cli.Options)
    if opts.verbose
        print("Processing ${opts.input_path}")
    # ... do work ...
```

### `build.zbr`

```zebra
def main()
    var b = Build.new()
    var t = b.exe("my-tool", "src/main.zbr")
```

Run it (`--release` for an optimised binary):

```bash
$ zebra build --release
$ zig-out/bin/my-tool --verbose somefile.txt
Processing somefile.txt
```

The compiler resolves `use cli` by looking for `cli.zbr` next to the
importing file — `src/cli.zbr` is found relative to `src/main.zbr`.

### Debug and release builds

`--release` applies to every target of one `zebra build`, and a target cannot
choose its own optimisation yet (`option(...)` is refused, GH-167). So a debug
build is a `zebra build` without `--release`, and a release build is one with
it. For breakpoint sessions, `zebra debug src/main.zbr` builds its own debug binary.

---

## Common Mistakes

> ❌ **Mistake:** Forgetting that `Build` is built-in
>
> ```zebra
> use Build   # Wrong — Build is not a user module
>
> def main()
>     var b = Build.new()
> ```
>
> ✅ **Better:**
> ```zebra
> def main()
>     var b = Build.new()   # Build is built-in; no use needed
> ```

> ❌ **Mistake:** Calling `b.run()` AND relying on auto-run
>
> Both work, but mixing styles makes scripts confusing for readers.
> Pick one: declarative (no `b.run()`) or imperative (explicit `b.run()`).

> ❌ **Mistake:** Using `b.lib()` and expecting an actual `.so` / `.dll`
>
> The `lib` target is a stub. Use `@export class` + `zebra --shared file.zbr`
> for the DynLib plugin path (see Chapter 22 / FFI). `b.lib()` exists to
> reserve the API shape.

> ❌ **Mistake:** Running `zebra repl` for production-shaped work
>
> The REPL recompiles the accumulated session on every input. After ~50
> statements it gets slow. For exploratory work that turns into "I'm
> building something," promote to a `.zbr` file and run with `zebra`.

---

## Exercises

### Exercise 1: Two-Target Build

Write a `build.zbr` that produces two programs from one project: `app` from
`src/main.zbr` and `admin` from `src/admin.zbr`.

<details>
<summary>Solution</summary>

```zebra
def main()
    var b = Build.new()
    var app = b.exe("app", "src/main.zbr")
    var admin = b.exe("admin", "src/admin.zbr")
```

`zebra build` writes `zig-out/bin/app` and `zig-out/bin/admin`
(`.exe` on Windows); `zebra build --release` writes optimised builds of both.

</details>

### Exercise 2: What Is Not Applied Yet

Add `app.platform("aarch64-linux")` to Exercise 1's script and run `zebra build`.
What does it print, and what does it build?

<details>
<summary>Solution</summary>

It refuses the target by name and builds nothing:

```text
build: app: platform("aarch64-linux") is not applied yet: zebra build cannot cross-compile, so it would build for this machine. Remove the call to build for this machine.
```

Before Zebra 0.9.2 the call was recorded and ignored, so the "cross-compiled"
binary was quietly built for the host (GH-167). Remove the call; cross-compiling
from `zebra build` is not available yet.

</details>

### Exercise 3: REPL Workflow

Open `zebra repl` and do the following without writing any `.zbr` file:

1. Define `fib(n: int): int` that returns the n-th Fibonacci number
2. Call it with `n = 10` and print the result
3. Save your session to `fib_session.zbr`
4. Open the saved file and check that running it as `zebra fib_session.zbr` produces the same output

This exercise has no programmatic solution — its goal is to build muscle
memory for the REPL's accumulate-and-save loop. Try it.

---

## Next Steps

- → **22c-Testing-and-Validation** — write tests for your build targets
- → **10b-Modules-Namespaces-and-Visibility** — structure a multi-file project
- → **22-FFI-and-Interop** — produce shared libraries with `@export class`

---

## Key Takeaways

- **`zebra file.zbr`** runs a single file end-to-end; everything else builds on this
- **`zebra build`** reads `build.zbr` (a regular Zebra program) and produces project binaries
- **The `Build` module is built-in** — no `use` import; `Build.new()` returns a context, `b.exe(name, entry)` adds targets
- **Declarative style is recommended** — drop `b.run()` and let `zebra build` auto-invoke it
- **`zebra repl`** is for exploration, not production work; use `:save` to promote a session to a file
- **`zebra check`** finds dead union arms and unreachable functions — run it before refactors
- **`zebra debug`** launches under `lldb-dap` for breakpoint debugging with proper `.zbr` source mapping
- **`--release` optimises and `--turbo` strips contract checks** — they are independent, and a shipping build uses both; `--gui-backend` selects the GUI renderer; `--cpu` enables SIMD targets

---

**Next:** Chapter 22c covers testing — how to write, run, and organize tests with the `Test` stdlib module and `zebra test` subcommand.
