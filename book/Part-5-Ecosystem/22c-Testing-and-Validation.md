# 22c: Testing and Validation

![](../img/zebra-bugnet.png)

**Audience:** All  
**Time:** 90 minutes  
**Prerequisites:** 04-Functions-and-Scope, 12-Error-Handling, 22b-Build-System-and-Tooling  
**You'll learn:** Writing tests with `assert`, the `zebra test` runner, filtering with `@tag`, organising tests across a project

---

## The Big Picture

Tests are the safety net that lets you change code without fear. Without
tests, every refactor is a leap of faith; with tests, regressions surface
the moment they're introduced.

Zebra has a **built-in test runner**: any top-level function whose name
starts with `test_` is auto-discovered and run by `zebra test`. No
`use Test` import, no test-class boilerplate, no fixture registration —
just write `def test_something()` and the runner finds it.

This chapter covers the test-writing primitives, the runner CLI, and
patterns for organising tests as your project grows.

> **Tests vs. contracts.** Tests check examples — "for input X, output Y."
> Contracts (`require`/`ensure`/`invariant`, Chapter 14) check invariants
> that should hold for *all* inputs at runtime. Both are useful; they catch
> different bugs. This chapter is about tests.

---

## Writing a Test

A test is a **zero-parameter top-level function whose name starts with
`test_`**:

```zebra
# file: 22c_first_test.zbr
# teaches: writing a single test
# chapter: 22c-Testing-and-Validation

def test_addition()
    assert 1 + 1 == 2
    assert 0 != 1
```

Run it:

```bash
$ zebra test 22c_first_test.zbr
PASS: test_addition

1 passed, 0 failed
```

The runner discovers `test_addition` automatically, calls it, and reports
the result. No `main()`, no `Test.register(...)`, no manual list.

### What the runner does

Internally, `zebra test`:

1. Compiles the file in **test mode** — any `def main()` is suppressed
2. Generates a synthetic `main()` that calls every `def test_*()` in turn
3. Each `test_*` function is automatically typed `anyerror!void` — assertions can throw without you marking the function `throws`
4. Runs the synthetic main and counts pass/fail
5. Exits `0` if all passed, `1` if any failed

If there is nothing to run (the file has no `test_*` functions, or an `--only` or `--tag`
filter matches none of them), `zebra test` exits `2` before building and says which case
it is; `zebra test --list FILE` prints the tests a file has.

Tests run **sequentially in declaration order**. A failure in one test
does not abort the others — every test gets a chance to run, so you see
all the failures in one pass.

---

## Assertion Statements

Zebra has one assertion **statement**, `assert <expr>` (optionally `assert <expr>,
"message"`). It is parsed specially: when the expression is a comparison (`==`, `!=`,
`<`, `<=`, `>`, `>=`) the failure message names both sides, so `assert a == b` reports
`left == right -- left: 3, right: 2` rather than "expected true". That is why the
four forms of earlier builds -- `assert_eq`, `assert_ne`, `assert_true`, `assert_false`
-- were retired on 2026-09-15: `assert a == b` already says everything `assert_eq a, b`
said, and `assert not x` covers `assert_false`.

| Statement | Passes when | On failure the message shows |
|---|---|---|
| `assert lhs == rhs` | `lhs == rhs` | both values |
| `assert lhs != rhs` | `lhs != rhs` | both values |
| `assert <expr>` | `expr` is `true` | the expression |
| `assert not <expr>` | `expr` is `false` | the expression |

Examples:

```zebra
# file: 22c_assertions.zbr
# teaches: assert on comparisons, and what its failure says
# chapter: 22c-Testing-and-Validation

def test_equality()
    assert 1 + 1 == 2
    assert "hello" == "hello"
    assert [1, 2, 3].count() == 3

def test_inequality()
    assert 1 != 2
    assert "foo" != "bar"

def test_booleans()
    assert 5 > 3
    assert not false
    assert not (1 > 2)
    assert not ("x".len == 0)
```

On failure, each assertion throws `error.ZebraError` with a descriptive
message that includes both operands.

### What about `assert`?

`assert` (used as `assert cond` and `assert cond, "msg"`)
inside a `test_*` function — as of 2026-09-09 — fails *that test*
(`FAIL: name: assert failed at file.zbr:NN`, or your message if you gave
one) and the runner moves on to the next test, same as every other
assertion form. Before that fix (BUG-386) a failing plain `assert` inside a
test panicked the *whole run* at the first failure instead of just failing
the test — if you're on an older build, that's the difference you'll see.

Outside a `test_*` function, `assert` is still the ordinary process-ending
check it always was — it isn't caught or converted to a test failure there.

Prefer a comparison inside `assert` (`assert got == 4`) over a pre-computed
boolean (`assert ok`): the comparison form prints both *values* on failure, not
just "expected true, got false."

---

## Running Tests

The basic invocation:

```bash
zebra test path/to/test_file.zbr
```

Output format:

```
PASS: test_addition
PASS: test_strings
FAIL: test_subtraction — expected 5, got 4

2 passed, 1 failed
```

Exit code:

| All passed | Some failed | Compile error |
|---|---|---|
| `0` | `1` | non-zero (compiler-defined) |

This makes `zebra test` suitable for CI: a failing test fails the build.

### Selecting which tests to run

```bash
zebra test --tag NAME file.zbr           # only tests with @tag("NAME") or auto-tags matching
zebra test --only test_a,Calc.test_b file.zbr   # only the named tests (comma-separated)
zebra test --list file.zbr               # list what would run — label<TAB>line, no build
zebra test file.zbr                      # everything in the file (default)
```

There's no `--filter`-by-substring flag — `--only` takes exact, comma-separated
labels instead (either a bare test name like `test_a`, or a class-qualified one
like `Calc.test_b`), and composes with `--tag`. `--list` prints exactly what a
real run would execute — using the same inclusion rule the runner uses (so a
parameterized `def test_x(n: int)` correctly doesn't show up, and neither
does a non-static `test_*` method inside a class) — without compiling
anything, which makes it useful for an IDE's tests pane or a quick sanity
check before a real run.

`--tag` is the recommended way to organise large suites — see the next
section.

---

## Filtering with `@tag`

Apply one or more string tags to a test function:

```zebra
# file: 22c_tags.zbr
# teaches: @tag-based test filtering
# chapter: 22c-Testing-and-Validation

@tag("unit", "math")
def test_addition()
    assert 1 + 1 == 2

@tag("integration")
def test_database_roundtrip()
    # Sqlite.open returns SqliteDb? — unwrap before calling methods on it.
    var db = Sqlite.open(":memory:")!
    db.exec("CREATE TABLE t (x INTEGER)")
    db.exec("INSERT INTO t VALUES (42)")
    var rows = db.query("SELECT x FROM t")
    var row = rows.at(0)
    # Row accessors take the COLUMN NAME, not an index.
    assert row.asInt("x") == 42

@tag("slow")
def test_large_dataset()
    # ... long-running test ...
    assert true
```

Run only the fast unit tests on every commit, leaving slow integration
tests for nightly runs:

```bash
$ zebra test --tag unit suite.zbr           # only "unit"-tagged tests
$ zebra test --tag integration suite.zbr    # only integration tests
$ zebra test suite.zbr                       # everything
```

`--tag` is matched against the union of: explicit `@tag(...)` arguments,
the file stem (see Auto-Tags below), and the enclosing class/struct name.

---

## Auto-Tags

Two tags are applied to every test without an annotation:

| Auto-tag | Source | Use case |
|---|---|---|
| **File stem** | `foo_test.zbr` → tag `"foo_test"` | Run all tests in one file by name |
| **Class/struct name** | `static def test_X()` inside `class Arithmetic` → tag `"Arithmetic"` | Group tests by the type they exercise |

This means a test inside a class gets *three* tag sources (explicit tags,
the file stem, and the class name), and the runner matches against any
of them.

Given `math_test.zbr` containing:

```zebra
class Arithmetic
    static
        @tag("unit")
        def test_add()
            assert 2 + 2 == 4

        def test_subtract()
            assert 5 - 3 == 2
```

(`@tag` goes *inside* a `static` group block, directly above the `def` it
tags — `@tag(...)` immediately before the inline `static def` form doesn't
parse.)

| `--tag` value | Selects |
|---|---|
| `math_test` | All tests in the file (file-stem auto-tag) |
| `Arithmetic` | Both tests in the class |
| `unit` | Only `test_add` (explicit tag) |

The class-name auto-tag is what makes it convenient to group tests by the
type under test without writing `@tag("Arithmetic")` on every method.

---

## Tests in Classes

Tests can live inside a class as `static def test_*()` — the auto-tag for
the class name applies:

```zebra
# file: arithmetic_test.zbr
# teaches: class-scoped tests
# chapter: 22c-Testing-and-Validation

class Arithmetic
    static def test_add()
        assert 2 + 2 == 4

    static def test_subtract()
        assert 10 - 3 == 7

class Strings
    static def test_concat()
        assert "foo" + "bar" == "foobar"

    static def test_len()
        assert "hello".len == 5
```

`zebra test arithmetic_test.zbr` runs all four. Use `--tag Arithmetic` or
`--tag Strings` to run just one class.

This is the cleanest organisation for tests that exercise a specific
class's behaviour — the auto-tag makes filtering free, and the class
groups related tests together.

---

## File Organisation

Conventions that have proven useful:

- **One test file per module.** `cli.zbr` → `cli_test.zbr`. The file-stem
  auto-tag means `zebra test --tag cli_test` runs everything for that module.
- **Co-locate or separate.** Some projects put tests next to source
  (`src/cli.zbr` + `src/cli_test.zbr`); others use a separate `test/`
  directory. Either works; consistency matters more than which.
- **Don't write `def main()` in test files.** The runner generates its
  own. If you do define one, it's silently dropped in test mode.
- **Don't share test state.** Each `test_*` function should be
  independent. If you need setup, write a helper called by each test —
  don't rely on previous tests having run.

---

## Real World: Testing a Module

Here's a small module and the test file that covers it.

### `src/calc.zbr`

```zebra
class Calc
    static def add(a: int, b: int): int
        return a + b

    static def divide(a: int, b: int): int throws
        if b == 0
            raise "division by zero"
        return a / b

    static def max_of(items: List(int)): int throws
        if items.count() == 0
            raise "empty list"
        var best = items.at(0)
        for n in items
            if n > best
                best = n
        return best
```

### `src/calc_test.zbr`

```zebra
use calc

class CalcTests
    static def test_add_basic()
        assert Calc.add(2, 3) == 5

    static def test_add_negatives()
        assert Calc.add(-2, -3) == -5
        assert Calc.add(-5, 10) == 5

    static def test_divide_normal()
        assert (Calc.divide(10, 2) catch 0) == 5
        assert (Calc.divide(15, 3) catch 0) == 5

    static def test_divide_by_zero()
        # divide(_, 0) raises; the inline catch substitutes -1
        assert (Calc.divide(10, 0) catch -1) == -1

    static def test_max_of_normal()
        var nums = [3, 1, 4, 1, 5, 9, 2, 6]
        assert (Calc.max_of(nums) catch 0) == 9

    static def test_max_of_empty()
        var empty: List(int) = []
        assert (Calc.max_of(empty) catch -1) == -1
```

Run them:

```bash
$ zebra test src/calc_test.zbr
PASS: CalcTests.test_add_basic
PASS: CalcTests.test_add_negatives
PASS: CalcTests.test_divide_normal
PASS: CalcTests.test_divide_by_zero
PASS: CalcTests.test_max_of_normal
PASS: CalcTests.test_max_of_empty

6 passed, 0 failed
```

Two patterns worth noticing:

1. **Inline `catch` for throwing functions.** `Calc.divide(10, 2) catch 0`
   gives the test a numeric value to compare against, even when the call
   could throw. For the error path, choose a sentinel (`-1` here) that
   can never appear in the success path.
2. **No `def main()`.** The runner generates one; defining your own would
   be ignored.

---

## Common Mistakes

> ❌ **Mistake:** Naming a test function without the `test_` prefix
>
> ```zebra
> def addition_test()        # Wrong — runner doesn't see this
>     assert 1 + 1 == 2
> ```
>
> ✅ **Better:**
> ```zebra
> def test_addition()        # Discovered by the runner
>     assert 1 + 1 == 2
> ```

> ❌ **Mistake:** Using plain `assert` for value comparisons
>
> ```zebra
> def test_addition()
>     assert (1 + 1) == 2    # works, but failure says only "assertion failed"
> ```
>
> ✅ **Better:**
> ```zebra
> def test_addition()
>     assert 1 + 1 == 2     # failure message includes both values
> ```

> ❌ **Mistake:** Sharing state between tests
>
> ```zebra
> var counter = 0
>
> def test_increment_once()
>     counter = counter + 1
>     assert counter == 1   # passes the first time, breaks if run after another test
>
> def test_increment_twice()
>     counter = counter + 1  # depends on counter == 0 — fragile
>     assert counter == 1
> ```
>
> ✅ **Better:** rebuild the state inside each test, or use a helper:
> ```zebra
> def fresh_counter(): int
>     return 0
>
> def test_increment_once()
>     var c = fresh_counter()
>     c = c + 1
>     assert c == 1
> ```

> ❌ **Mistake:** Putting `def main()` in a test file
>
> ```zebra
> def test_thing()
>     assert true
>
> def main()                 # silently dropped in test mode — confusing
>     print("this never runs under zebra test")
> ```
>
> Just delete the `main()` — the runner generates one.

---

## Exercises

### Exercise 1: A First Test

Write a file `string_test.zbr` with three tests that check basic string
operations.

<details>
<summary>Solution</summary>

```zebra
def test_concat()
    assert "foo" + "bar" == "foobar"

def test_length()
    assert "hello".len == 5
    assert "".len == 0

def test_contains()
    assert "hello world".contains("world")
    assert not ("hello world".contains("zebra"))
```

Run it with `zebra test string_test.zbr`.

</details>

### Exercise 2: Class-Scoped Tests with Tags

Write a test file for a hypothetical `User` class. Tag each test with
either `"unit"` (no I/O) or `"integration"` (uses the database). Show how
you'd run just the unit tests.

<details>
<summary>Solution</summary>

```zebra
class UserTests
    static
        @tag("unit")
        def test_email_validation()
            assert User.is_valid_email("a@b.com")
            assert not (User.is_valid_email("not-an-email"))

        @tag("unit")
        def test_name_normalization()
            assert User.normalize_name("  Alice  ") == "Alice"

        @tag("integration")
        def test_save_and_load()
            # ... uses Sqlite or a file ...
            assert true
```

Run only unit tests:

```bash
zebra test --tag unit user_test.zbr
```

</details>

### Exercise 3: Testing a Throwing Function

Add a test file for the `Calc.divide` function from the chapter. Verify
both the success and the throwing paths.

<details>
<summary>Solution</summary>

```zebra
use calc

def test_divide_success()
    assert (Calc.divide(20, 4) catch 0) == 5
    assert (Calc.divide(7, 1) catch 0) == 7

def test_divide_zero_raises()
    # Sentinel: divide on success can't return -1 for positive inputs
    assert (Calc.divide(10, 0) catch -1) == -1
```

The inline `catch` lets `assert` see a value either way. Pick a
sentinel that the success path can't produce.

</details>

---

## Next Steps

- → **22b-Build-System-and-Tooling** — register a test target in your `build.zbr`
- → **14-Contracts-and-Assertions** — runtime invariants alongside tests
- → **10b-Modules-Namespaces-and-Visibility** — organise modules + their test files

---

## Key Takeaways

- **Tests are `def test_*()` top-level (or `static def test_*()` in a class)** — the runner discovers them automatically; no registration needed
- **`zebra test file.zbr`** compiles in test mode (suppressing `main()`), generates a synthetic entry point, runs every discovered test, reports pass/fail
- **Put the comparison inside `assert`** (`assert got == want`) — the failure message then shows both values
- **`@tag("name")`** marks tests for filtered runs; `zebra test --tag X` runs only matching tests
- **Auto-tags** include the file stem and the enclosing class/struct name — most filtering needs no explicit `@tag`
- **Each test is independent** — no shared state, no setup/teardown framework; if you need setup, write a helper called from each test
- **Inline `catch` is the test-time idiom for throwing functions** — `expr catch sentinel` lets `assert` see a value either way

---

**Next:** Chapter 10b covers modules and namespaces — the structural primitives that let you split a growing test suite (and the rest of your code) across files.
