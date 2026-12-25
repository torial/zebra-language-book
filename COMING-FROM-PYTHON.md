# Coming from Python

Zebra's syntax is Python's in outline (`def`, `class`, indentation, `for x in xs`), and
most habits carry over. This page is the short list of where they do not, sorted by how
the difference shows up: as a **compile error** (safe: the compiler stops you), or as a
**different answer** (the ones to learn first). Read it once before chapter 1, and come
back to it when something surprises you.

## Different answers: these compile, and mean something else

```zebra
def main()
    print(7 / 2)                # 3 -- `/` on two ints is integer division
    print(7 / 2.0)              # 3.5 -- one float operand makes it float division
    print(-7 / 2)               # -3 -- it truncates toward zero (Python's -7 // 2 is -4)
    print(-7 % 2)               # -1 -- the remainder takes the dividend's sign (Python: 1)
    print("café".len)           # 5 -- `.len` counts UTF-8 bytes, not characters
    print("café".codePointCount())  # 4 -- this counts characters
    print("abc"[0])             # 97 -- indexing a string gives a byte, not a 1-character str
```

- **Division and remainder** follow C, Java and Go, not Python. They agree with Python
  for non-negative numbers and disagree on every negative one.
- **`s.len` and `s[i]` work on bytes.** For ASCII text you cannot tell; for anything else
  you can. Iterate `s.chars()` when you mean characters; chapter 06 has the details.
- **Integers do not grow.** An `int` is 64 bits, and arithmetic past its range stops the
  program with a message instead of producing a bigger number (or a wrong one).

## Compile errors: the compiler catches these

Every one of these is refused by `zebra -c` and in the editor, so you find out before the
program runs; many of the messages name the Zebra form:

| Python | Zebra |
|---|---|
| `1 if c else 2` | `if(c, 1, 2)` |
| `elif` | `else if` |
| `if x:` / `for x in xs:` | no colon: the header, then the indented block |
| `def f() -> int` | `def f(): int` |
| `f"n={x}"` | `"n=${x}"` (every string interpolates) |
| `len(s)`, `len(xs)` | `s.len`, `xs.count()` |
| `range(3)` | `0..3` (the end is exclusive) |
| `None`, `True`, `False` | `nil`, `true`, `false` |
| `lambda x: x * 2` | `def(x) = x * 2` |
| `s[1:3]`, `s[::-1]` | `s[1..3]`, `s.reverse()` |
| `class Dog(Animal)` | no inheritance: `class Dog implements Animal` (an interface), or `adds` a mixin |
| statements at the top of a file | everything runs from `def main()` |
| `if items:` / `if not name:` | a condition must be a `bool`: `items.count() > 0`, `name.len == 0`, `x != nil` |
| indenting by 2 or with tabs | 4 spaces per level |

## Same idea, different spelling

| Python | Zebra | where |
|---|---|---|
| `self.name` | `this.name`, or `.name` for short | ch 07 |
| `__init__`, `__str__`, `__eq__`, `__hash__`, `__lt__`, `__iter__` | `cue init`, `cue toString`, `cue equals`, `cue hash`, `cue compare`, `cue iter` | ch 07 |
| `list.append(x)` | `xs.add(x)` | ch 03 |
| `d = {"a": 1}`, `d["a"]` | `var d = {"a": 1}`, `d.get("a")` (gives `int?`: nil when missing) | ch 03 |
| `import x` | `use x` | ch 10b |
| `raise ValueError("bad")` | `raise "bad"` | ch 12 |
| `try: ... except: ...` | a `catch` clause on the `def`, or `expr catch fallback` | ch 12 |
| `x is None` | `x == nil` | ch 11 |
| `with open(p) as f` | `File.read(p)`; `using obj` for your own resources. (Zebra's `with` exists and means something else: "contextual self", ch 07) | ch 20, 14b |

## What Python does not have

These are the reasons to be here, and each has its chapter:

- **Types are checked before the program runs.** Parameters are annotated; locals are
  inferred (`var n = 3` is an `int`). A wrong type is a compile error, not a crash
  in production. Chapter 02.
- **`nil` is tracked.** `str?` may be nil and `str` may not. Using a `str?` as a `str` is
  refused until you check it (`if name != nil`, `if name as n`, or an early `return`),
  and after the check the compiler knows. Chapter 11.
- **A call that can fail is marked.** A function that can raise (`def load(p: str): Config
  throws`) is called as `load(p)?` to pass the error on, or handled with `catch`; a call
  with neither is a compile error, so an error cannot slip past a caller unnoticed.
  Chapter 12. (A *panic*, such as reading a file that
  does not exist with `File.read`, is different: it ends the program. Chapter 20 and
  [Production Limits](../Part-5-Ecosystem/22d-Production-Limits.md).)
- **Contracts.** `require` and `ensure` state what a function needs and promises, and are
  checked when it runs. Chapter 14.
- **One native executable.** `zebra --emit-exe=app app.zbr` writes a program that runs
  with nothing installed beside it. Chapter 22b.

## The same as Python

So you can stop checking: lists, maps and objects are shared by reference (`var b = a`
shares the list; `a.copy()` makes a new one); `and`, `or` and `not` are words; chained
comparisons (`0 < x < 10`) and swapping (`a, b = b, a`) work; `for x in xs` iterates;
`print(x)` prints; `#` starts a comment; `map`, `filter` and `reduce` exist on lists:

```zebra
def main()
    var xs = [1, 2, 3, 4]
    var evens = xs.filter(def(x) = x % 2 == 0)
    print(evens)                                    # [2, 4]
    print(xs.map(def(x) = x * 10))                  # [10, 20, 30, 40]
    print(xs.reduce(0, def(acc, x) = acc + x))      # 10
    var a = 1
    var b = 2
    a, b = b, a
    print("${a} ${b}")                              # 2 1
```
