# Appendix E: Command-Line Reference

![](../img/zebra-command-line.png)

This appendix lists every command and flag of the `zebra` compiler in the release this book
targets (0.9.2). `zebra --help` prints the same list on your machine, and the book's CI fails if
the two ever differ. The chapters teach each command in context; this is the place to look one up.

Flag conventions: a whole word takes two dashes (`--turbo`); a single letter takes one (`-c`).
Flags are case-sensitive, and an unrecognised flag is an error, not ignored. A flag that takes a
value accepts both `--NAME VALUE` and `--NAME=VALUE`, except `--census=host`, which takes only
the `=` form (with a space, `host` is read as the source file).

**Put the command word first** when you combine it with a value flag: `zebra test --only
test_add f.zbr` reads most clearly. Since 0.9.2 `zebra --only test_add test f.zbr` works too;
in 0.9.1 a value given with a space before the command could be read as the command itself.

## Commands

| Command | What it does | Chapter |
|---|---|---|
| `zebra FILE.zbr` | Compile and run the program | 01 |
| `zebra repl` | Interactive session: each cell is checked and run, and declarations stay in scope | 22b |
| `zebra test FILE.zbr` | Run the file's `def test_*()` functions | 22c |
| `zebra build` | Run the project's `build.zbr` (the Build API) | 22b |
| `zebra debug FILE.zbr` | Compile and start a debug adapter for an editor (needs `lldb-dap`) | 22b |
| `zebra lsp` | Language server for an editor, over stdin/stdout | 01 |
| `zebra diagnostics FILE.zbr` | The editor's view of the file: front-end diagnostics as JSON | — |
| `zebra fmt FILE.zbr` | Normalise formatting in place (tabs to spaces, trailing whitespace) | 22b |
| `zebra check FILE.zbr` | Dead-code analysis: unused functions and union arms | 22b |
| `zebra types FILE.zbr` | Print the inferred type at each `var` declaration | — |
| `zebra typecheck-merge FILE.zbr` | Type-check both sides of a file that holds git conflict markers | — |
| `zebra up` | Update an installed release | 01 |
| `zebra --version` | Print the version and exit | 01 |

### Options of the commands

| Command | Option | Effect |
|---|---|---|
| `zebra test` | `--tag TAG` | Run only the tests tagged `@tag("TAG")` |
| | `--only a,B.test_b` | Run only the named tests (a label or a bare name; comma-separated, exact) |
| | `--list` | Print `label<TAB>line` for each test that would run; build nothing |
| | `--coverage` | Write line coverage to `zebra-coverage.json` |
| `zebra build` | `--build-file=FILE` | Run `FILE` instead of `build.zbr` |
| | `--list-targets` | Print the build's target graph as JSON |
| `zebra debug` | `--dump-map FILE` | Print the `.zbr` to `.zig` line map the debugger uses |
| | `--dump-transform FILE` | Read one debug-protocol message on stdin and print what the relay would forward |
| `zebra diagnostics` | `--out F` | Write the JSON to `F` instead of stdout |
| `zebra diagnostics` | `--module-path DIR` | Resolve `use` on `DIR` too, as a build would; without it a module found only there is reported as not found |
| `zebra fmt` | `--check` | Change nothing; exit 1 if the file would be reformatted |
| | `--print` | Print the formatted file to stdout instead of rewriting it |
| `zebra up` | `--check` | Only report whether a newer release exists |
| | `--to VER` | Install a specific version |

## Checking without running

| Flag | Effect |
|---|---|
| `-c` | Front-end check only: parse, resolve, type-check. Fast (tens of milliseconds) and never runs Zig, so it can pass on a program that then fails to build |
| `--check-full` | Front end plus Zig's analysis of the generated code; never runs the program |
| `-c --strict` | Also report what the editor reports: an annotated local whose initialiser has no inferable type |
| `--print-signatures` | Check the file, then print its functions' and types' signatures as JSON; no build |
| `--warn-non-exhaustive` | Warn where a `branch ... else` silently catches union variants |
| `--warnings-as-errors` | Fail the compile on any warning (a call to a `@deprecated` function, a function used as a value) |
| `--allow-inference-guess` | One-release migration aid: where a type cannot be inferred, guess it with a warning instead of refusing |

## Building and output

| Flag | Effect |
|---|---|
| `--release` | Optimised build (the default is a debug build). Contracts still fire |
| `--turbo` | Strip `require` / `ensure` / `invariant` checks. `assert` still fires |
| `--cpu=CPU` | Target CPU for Zig: `native`, `x86_64+avx2`, ... (matters for SIMD, Chapter 19) |
| `--single-threaded` | Promise the program starts no threads: the allocator drops its lock, and starting a thread becomes a compile error |
| `--emit-exe=PATH` | Build once and keep the executable at `PATH` (`.exe` added on Windows); do not run it |
| `--emit-zig` | Print the generated Zig to stdout |
| `--emit-zig --output-dir DIR` | Write the generated `.zig` files to `DIR` |
| `--keep-temp` | Keep the scratch build directory and print where it is (it is kept anyway when a build fails) |
| `--source-root DIR` | Spell source paths in the generated Zig relative to `DIR`, so two machines produce the same files |
| `--shared` | Build a shared library (`.dll` / `.so` / `.dylib`) next to the source; its `@export("sym") class` factories are the symbols (Chapter 22) |

`--release` and `--turbo` are independent: `--release` optimises, `--turbo` strips contracts,
and neither implies the other. A shipping build is `zebra --release --turbo app.zbr`
(Chapter 14).

## Modules

| Flag | Effect |
|---|---|
| `--module-path DIR` | Also look in `DIR` for `use`d modules and prebuilt libraries |

A `.zbr` file found on `--module-path` is read **for its types only**. Its code is not compiled
into your program. That is for a program built into a host that supplies the module's
generated code. The compiler prints a note naming each such module. To build a program that
uses another `.zbr` file on its own, put that file beside the source (Chapter 10b). A C source
(`.c`) found there is compiled and linked, and a prebuilt library (`.lib`, `.a`, `.so`,
`.dylib`) is linked (Chapter 22).

## Measuring a program

| Flag | Effect |
|---|---|
| `--coverage` | Write line coverage to `zebra-coverage.json` when the program exits |
| `--census` | Count every allocation by source line; report on stderr and in `zebra-census.json` at exit (Chapter 14b) |
| `--census=host` | Compile the census in without starting it: the program, or the host it is embedded in, starts it with `_zbr_cens_install()` |

## Other targets

| Flag | Effect |
|---|---|
| `--target node-addon` | Build a Node.js native addon (`.node` + `.js` + `.d.ts`) |
| `--target v` | Write `FILE.v` for the V compiler. This is a subset of the language; anything outside it is refused by name, with exit 1 and no file |
| `--target v --output-dir DIR` | ... and write it in `DIR`, not beside the source |
| `--target v --also=a.zbr,b.zbr` | ... and emit these modules into the V file too (what a host calls that the root file does not `use`) |
| `--target v --partial` | ... and keep the partial `.v` of a refused emit (still exit 1; for working on the emitter) |
| `--target v --no-gc` | ... and write the run line with V's garbage collector off |
| `--target v --gc` | Accepted and unneeded: V's collector is the default (kept so an older command line still runs) |
| `zebra test --target v FILE` | Write a V test runner instead of the program: the same tests, order, `RUN:`/`PASS:`/`FAIL:` lines and exit code as `zebra test` |

`--target v` refuses the flags it cannot honour yet, by name, with exit 2 and no file:
`--release` (build the `.v` with `v -prod` yourself), `--coverage`, `--cpu` and
`--library-mode`. `--turbo` works with it.

## GUI programs

| Flag | Effect |
|---|---|
| `--gui-backend=libui_ng` | Compile a GUI program with native OS controls (Win32 / GTK3 / Cocoa) (Chapter 18b) |
| `--gui-backend=X --scaffold-only` | Write the GUI project beside the generated code; do not build or run it |

`--gui-backend=tui` is refused on this release: the terminal backend's library has no
version for Zig 0.17.

## Retired flags

These were removed and are refused, so an old script fails loudly rather than doing
something else: `--zig-backend`, `--gui-backend=glfw`, `zebra debug --listen`,
`--allow-implicit-try`.
