## 1. Who I am
Five years of Django, pandas and scripts; a little TypeScript. I came for "looks like Python, but compiles", I skim the familiar, and I stop at anything that looks like Python and isn't.

## 2. Where I would have stopped reading
No hard stop. I nearly quit trusting the book at Chapter 12, where an example's comment says it prints `0` but the code shown returns 42, and the closing `?` rule contradicts the examples above it.

## 3. Findings (most damaging first)
Paths are relative to `book/` except QUICKSTART-30-Minutes.md.

1. **[blocks]** Part-1-Foundations/02-Values-and-Types.md:59 - "3 (integer division)" is all I get about `/`. In Python `/` gives 3.33, and `//` and `%` floor. Here `-7 / 2` printed `-3` and `-7 % 2` printed `-1` (Python: -4 and 1). My scripts would be silently wrong.
   - Fix: add an "If you know Python" box: `/` on ints truncates toward zero, `%` takes the dividend's sign, with the negative example.

2. **[blocks]** Part-1-Foundations/02-Values-and-Types.md:232 (also QUICKSTART-30-Minutes.md:173) - `.len` is labelled "Length" / "Total characters". `"café".len` printed `5`, so it counts bytes. No warning in my path (Chapter 06 is only pointed to). This breaks truncation, padding and counts on real data.
   - Fix: at 242 say "`.len` is the UTF-8 byte count, unlike Python's `len`", and name the character-count call. Change the quickstart label to "bytes".

3. **[confuses]** Part-3-Advanced-Features/12-Error-Handling-with-Results.md:146 - The comment says `parse_int("abc") catch 0` prints `0`. The only `Validator.parse_int` shown (40-46) raises only on empty text and returns 42 otherwise.
   - Fix: make the function really parse (`text.tryInt()`, raise on nil), as Exercise 2 does.

4. **[confuses]** 12-Error-Handling-with-Results.md:311 - "Mark every call to a `throws` function with `?`". Lines 97, 118 and 214 call one without `?`, as does QUICKSTART-30-Minutes.md:139, while QUICKSTART:202 adds it. My test without `?` inside a `def` with `catch` ran fine. I can't tell what the rule is, and coming from unchecked Python exceptions it is the thing I most need.
   - Fix: state it once: "`?` sends the error to your caller; inside a `def` that has its own `catch` it is optional" (if that is the intended rule).

5. **[confuses]** Part-1-Foundations/02-Values-and-Types.md:200-218 - The Booleans section, where the rule belongs, never says there is no truthiness. `if not xs` on a list failed with "expected type 'bool', found 'List(int)'", after "resolved OK", in compiler-internal wording with no suggested fix.
   - Fix: add one line: "Conditions must be `bool`: write `xs.count() == 0`, `name.len > 0`, `x != nil`."

6. **[confuses]** 02-Values-and-Types.md:572 and Part-2-Objects-and-Interfaces/07-Classes-and-Instances.md:951 - Both say int plus float is rejected. My `var x = 10; var y = 3.14; print(x + y)` compiled and printed `13.14` (development compiler; possibly newer than 0.9.1). The section "Mixing Integer Types" says nothing about floats.
   - Fix: re-check on 0.9.1 and state the actual int/float rule in Chapter 02.

7. **[confuses]** Part-3-Advanced-Features/11-Nil-Tracking-and-Safety.md:100-102 vs 271-279 - First: an early return "does **not** narrow". Then "Guard Clauses" does exactly that and passes `data` on with no `!`. Lines 228-231, 260-266 and 363-366 lean on early return too, and 67-70 uses the `== nil` else-branch that line 102 lists as unsupported. The chapter contradicts itself; the guard version also ran for me.
   - Fix: verify on 0.9.1 and delete or correct lines 100-111. Also line 299 says an unchecked `email.len` would "Crash", while 02:588 calls the similar case an error; say whether it is compile-time.

8. **[confuses]** Part-2-Objects-and-Interfaces/07-Classes-and-Instances.md:721 - `count = 0` inside a method means the field (also 730). In Python that makes a local. Elsewhere it is `this.count` (07:93) and then `.cents` (07:267), and I never get the rule.
   - Fix: say at 07:39 that `this.x`, `.x` and bare `x` all reach the field (if so), and what a local of the same name does.

9. **[confuses]** 07-Classes-and-Instances.md:699-705 - A `var name: str` with no default is called a mistake ("Uninitialized!"), yet 02:527-541, 02:665-675 and 11:31-38 teach exactly that. Is reading it a compile error, a crash or junk? Python would raise `AttributeError`. (Untested.)
   - Fix: state what happens, and make the early examples follow the advice.

10. **[confuses]** QUICKSTART-30-Minutes.md:112-121 - Looks like a Python script with top-level `if`/`while`. Pasted as a file, it fails: "'if' is a statement and can't appear at the top level". The compiler message is excellent; the page never warned me. Troubleshooting at line 238 comes too late.
   - Fix: wrap the snippet in `def main()`, or say "no top-level statements" at Minute 4.

11. **[confuses]** 02-Values-and-Types.md:8 - Promises "value vs. reference semantics"; the chapter never covers it. I only learn that class variables alias at 07:331-334, and nothing in my path says whether `var b = a` on a list copies, or whether a `List(Product)()` field default (07:922) is per instance. Python's mutable-default trap makes me ask.
   - Fix: a short Chapter 02 section on assignment and passing for lists, maps, classes and structs.

12. **[slows]** Part-1-Foundations/04-Functions-and-Scope.md:171-173 and 591 - Lambdas "read" outer locals directly, yet Exercise 2 (531-534) adds a `capture` block to do that, and `var count: int = count` (212) is baffling. Line 591 then says inline `def(T): R` is not a valid parameter type, but line 300 uses exactly that.
    - Fix: say when `capture` is needed (private state per closure), drop it from Exercise 2, and remove the line 591 claim if it is stale.

## 4. What worked
- "If you know Python" boxes: 07:247-254 maps cues to dunders, including the `with` difference (though it comes at 250, after `with` is taught at 187; move it up). I wanted one per chapter.
- 02:295-298 and 394-396: tells me plainly which Python habits (swap, chained comparisons) work.
- 02:63-90: integers trap instead of growing forever, with the output shown.
- 04:175-199: closure sharing and loop-variable copying, which fixes a Python gotcha.
- 07:331-372: identity vs equality, shown with output.
- 01:296-316: a real error message, explained.

## 5. Examples I ran (under `zz_persona\python\`)
| File | Book led me to expect | Happened |
|---|---|---|
| ex1_numbers.zbr | integer division; int+float error; `.len` = characters | `-3`, `-1`, `5`, `13.14`; no error |
| ex2_guard.zbr | 11:100: guard doesn't narrow, so compile error | compiled, printed `hi` |
| ex3_nocatch.zbr | 12:311: `?` required | ran without `?`; `err.message` and `${err}` both `Empty string` |
| ex4_truthy.zbr | unstated (Python: prints `empty`) | refused: expected bool, found List(int) |
| ex5_toplevel.zbr | quickstart snippet (I trimmed `else`/`while`) runs | refused clearly: no top-level `if` |

All on the development compiler, so finding 6 (the int/float one) may be a version difference.

## 6. Verdict
I'd keep going: the syntax is easy, the errors are mostly good, and where the book does compare with Python it is very helpful. But it warns me about Python differences only now and then, and the dangerous ones (negative division and modulo, byte length, no truthiness, what assignment copies) are silent. The one change that would help most is a single "Python habits that behave differently" page right after Chapter 01, with runnable lines and outputs.
