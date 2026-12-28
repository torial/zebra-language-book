# Chapter 19: Standard Library Tour

![](../img/zebra-stdlib-tour.png)

**Time:** 90 min | **Audience:** Intermediate | **Prerequisites:** Chapters 01-06

---

## Learning Outcomes

After this chapter, you will:
- Know the major modules and APIs in Zebra's standard library
- Understand when to use built-in functions vs. writing your own
- Navigate API documentation effectively
- Use string, collection, math, and system operations fluently
- Recognize patterns you can apply to your own libraries

---

## Overview: What's Already Built

Zebra ships with a comprehensive standard library organized into builtin modules. Each module is available without importing — just use it by name.

| Module | Purpose |
|--------|---------|
| `List`, `HashMap` | Core collections |
| `StringBuilder` | Efficient string building |
| `Math` | Trig, rounding, constants (PI, E, TAU) |
| `File`, `Dir`, `Path` | File I/O and path utilities |
| `Shell` | Process execution |
| `Http`, `Tcp`, `Udp`, `Net` | Networking |
| `Json`, `JsonValue` | JSON parsing and generation |
| `Regex` | Regular expressions |
| `Csv`, `CsvWriter` | CSV parsing and writing |
| `Random` | Random number generation |
| `Arg`, `ArgResult` | Command-line argument parsing |
| `Terminal` | Terminal output with colors |
| `Log` | Structured logging |
| `DateTime`, `Calendar` | Date and time |
| `Hash` | Hashing utilities |
| `Uri` | URL parsing |
| `Compress` | gzip compression |
| `Timer` | Timing and benchmarks |
| `Reflect` | Runtime reflection |
| `sys` | Process control (args, exit) |
| `Gui` | UI toolkit (MVU; `libui_ng` native, `tui` terminal, and `stub` test backends — Chapter 18b) |

---

## String Operations

Strings are the most commonly used type. Zebra's string API covers the essentials.

### Basic Properties and Inspection

```zebra
# file: stdlib-string-inspect.zbr
# teaches: string properties and inspection methods
# chapter: 19

def main()
    var text = "Hello, World!"

    # Length
    print(text.len)  # 13

    # Character access — charAt returns a byte, not a str, so this prints
    # 72 (the ASCII code for 'H'), not "H"
    var first_char = text.charAt(0)
    print(first_char)

    # Check existence
    if text.contains("World")
        print("Found World")

    if text.startsWith("Hello")
        print("Greeting detected")

    if text.endsWith("!")
        print("Exclamation found")
```

### Case Conversion

```zebra
# file: stdlib-string-case.zbr
# teaches: case conversion methods
# chapter: 19

def main()
    var text = "Zebra Programming"

    var upper = text.upper()        # "ZEBRA PROGRAMMING"
    print(upper)

    var lower = text.lower()        # "zebra programming"
    print(lower)
```

### String Splitting and Joining

```zebra
# file: stdlib-string-split-join.zbr
# teaches: splitting and joining strings
# chapter: 19

def main()
    # Split by delimiter
    var csv_line = "John,25,Engineer,San Francisco"
    var fields = csv_line.split(",")

    print(fields.count())  # 4
    print(fields.at(0))  # "John"

    # Join with separator
    var rejoined = fields.join(" | ")
    print(rejoined)  # "John | 25 | Engineer | San Francisco"
```

### Whitespace Trimming

```zebra
# file: stdlib-string-trim.zbr
# teaches: removing whitespace from strings
# chapter: 19

def main()
    var input = "  Hello, World!  "
    var trimmed = input.trim()      # "Hello, World!"
    print(trimmed)
```

### String Building

For building strings incrementally (e.g., in loops), use `StringBuilder`:

```zebra
# file: stdlib-string-builder.zbr
# teaches: efficient string building
# chapter: 19

def main()
    var sb = StringBuilder()
    sb.append("Hello")
    sb.append(", ")
    sb.append("World!")
    var result = sb.toString()
    print(result)  # "Hello, World!"
```

Printing the builder itself shows the same text: `print(sb)` prints `Hello, World!`
(since 0.9.2; before, it printed the builder's bytes as numbers).

---

## Collection Operations

### List Operations

Lists are ordered, mutable collections that grow dynamically.

```zebra
# file: stdlib-list-ops.zbr
# teaches: list operations and patterns
# chapter: 19

def main()
    var items = List(str)()

    # Add items
    items.add("apple")
    items.add("banana")
    items.add("cherry")
    print(items.count())  # 3

    # Access by index
    print(items.at(0))  # "apple"

    # Check contents
    if items.contains("banana")
        print("Found banana")

    # Remove a specific item BY VALUE: `.remove()` takes an index, not a
    # value — List has no indexOf either, so filter() is the idiom for
    # "everything except this value."
    var filtered: List(str) = items.filter(def(x) = x != "banana")
    print(filtered.count())  # 2

    # Iterate over list
    for fruit in filtered
        print("Fruit: ${fruit}")
```

### HashMap Operations

HashMaps store key-value pairs with `.set()` and `.get()` — despite reading
like they should be, `set` and `get` are **not** reserved words in Zebra;
they work fine as ordinary method (or variable) names, and `.set`/`.get`
are the documented HashMap API. (`.put`/`.fetch` also work as aliases on
today's compiler, but aren't in the documented method table — prefer
`.set`/`.get`.)

```zebra
# file: stdlib-hashmap-ops.zbr
# teaches: hashmap operations and patterns
# chapter: 19

def main()
    var scores = HashMap(str, int)()

    # Add key-value pairs
    scores.set("Alice", 95)
    scores.set("Bob", 87)
    scores.set("Charlie", 92)

    # Retrieve value — .get() returns V? (int? here)
    var alice_score = scores.get("Alice")
    if alice_score != nil
        print("Alice scored: ${alice_score}")

    # Check if key exists
    if scores.contains("Bob")
        print("Bob's record found")

    # Update value (overwrites previous)
    scores.set("Bob", 89)

    # Iterate over entries
    for name, score in scores
        print("${name}: ${score}")
```

---

## Math Module

Zebra provides a `Math` module with constants and functions:

### Constants

```zebra
# file: stdlib-math-constants.zbr
# teaches: Math module constants
# chapter: 19

def main()
    print(Math.PI)  # 3.14159...
    print(Math.E)  # 2.71828...
    print(Math.TAU)  # 6.28318... (2 * PI)
    print(Math.INF)  # inf (infinity)
    print(Math.NAN)  # nan (not a number)
```

### Functions

```zebra
# file: stdlib-math-functions.zbr
# teaches: Math module functions
# chapter: 19

def main()
    # Trigonometry
    print(Math.sin(Math.PI / 2))  # 1.0
    print(Math.cos(0.0))  # 1.0
    print(Math.atan2(1.0, 1.0))  # ~0.785

    # Powers and roots
    print(Math.sqrt(16.0))  # 4.0
    print(Math.pow(2.0, 10.0))  # 1024.0
    print(Math.exp(1.0))  # ~2.718

    # Rounding
    print(Math.floor(3.7))  # 3.0
    print(Math.ceil(3.2))  # 4.0
    print(Math.round(3.5))  # 4.0

    # Logarithms
    print(Math.log(Math.E))  # 1.0
    print(Math.log2(8.0))  # 3.0
    print(Math.log10(100.0))  # 2.0

    # Utilities
    print(Math.abs(-42))  # 42
    print(Math.min(3, 7))  # 3
    print(Math.max(3, 7))  # 7
```

---

## Type Conversions

Zebra's type system is strict — convert between types explicitly:

```zebra
# file: stdlib-type-conversions.zbr
# teaches: converting between types and strings
# chapter: 19

def main()
    # String to int
    var num_str = "42"
    var num = num_str.toInt()
    print(num)  # 42

    # String to float
    var float_str = "3.14"
    var float_val = float_str.toFloat()
    print(float_val)  # 3.14

    # Int to string
    var n = 100
    var s = n.toString()
    print(s)  # "100"

    # Safe conversions with nil checking — toInt() returns a plain int
    # (0 on bad input, not nil), so nil-checking it is a type error.
    # tryInt() is the nil-checkable form.
    var user_input = "not a number"
    var parsed = user_input.tryInt()
    if parsed == nil
        print("Invalid number")
```

---

## System Access

### Command-Line Arguments

Use `sys.args()` for raw access or `Arg.parse()` for structured parsing:

```zebra
# file: stdlib-sys-args.zbr
# teaches: accessing command-line arguments
# chapter: 19

def main()
    # Raw arguments
    var args = sys.args()
    for arg in args
        print(arg)

    # Exit with status code
    if args.count() == 0
        print("No arguments provided")
        sys.exit(1)
```

### Which Platform Was This Built For?

`sys.targetOs()` and `sys.targetArch()` name the operating system and CPU the program was
**built for**, as Zig names them (`"windows"`, `"linux"`, `"macos"`; `"x86_64"`, `"aarch64"`).
A cross-compiled program reports its target, not the machine it happens to run on. These are
ordinary run-time values, so both branches of an `if` on them must compile everywhere:

```zebra
# file: 19_target_os.zbr
# teaches: sys.targetOs / sys.targetArch
# chapter: 19

def main()
    var sep = "/"
    if sys.targetOs() == "windows"
        sep = "\\"
    print("built for ${sys.targetOs()} on ${sys.targetArch()}; path separator ${sep}")
```

### Argument Parsing with `Arg`

`Arg.parse()` returns an `ArgResult` with accessor methods — printing the
result directly just dumps its internal representation, so use the
accessors instead:

```zebra
# file: stdlib-arg-parse.zbr
# teaches: structured argument parsing
# chapter: 19

def main()
    var args = Arg.parse()

    # flag() takes a long form and, optionally, a short one.
    var verbose = args.flag("--verbose", "-v")
    var output = args.option("--out", "default.txt")

    var path = args.positional(0)
    if path as p
        print("path: ${p}")
    else
        print("no positional arg")

    print("verbose: ${verbose}")
    print("output: ${output}")
```

| Call | Returns | Notes |
|---|---|---|
| `args.positional(i)` | `str?` | i-th non-flag argument, 0-based; everything after `--` counts |
| `args.flag(long)` / `args.flag(long, short)` | `bool` | true if either form is present |
| `args.option(name, default)` | `str` | value after `name`, or `default` if absent |
| `args.optionInt(name, default)` | `int` | same, parsed as an integer |
| `args.contains(name)` | `bool` | true if `name` appears before any `--` |

Nothing after the first `--` is a flag (since 0.9.2): `prog -v -- -x in.txt` has the flag `-v`
and the positionals `-x` and `in.txt`. An option's value written with a space (`--out
a.txt`) also counts as a positional, since nothing knows which flags take values, so a
program that reads positionals should ask for `--out=a.txt`. With compile-and-run,
`zebra prog.zbr -- -c` hands `-c` to the program rather than to the compiler.

---

## JSON

Parse and generate JSON with the `Json` and `JsonValue` modules. `Json.parse`
returns `JsonValue?` — printing it directly dumps the internal tagged-union
representation, so unwrap it and read fields out. A field the program *requires* is read
with `v["key"]?`, which converts to the type the variable names and throws — naming the
key — if it is missing or the wrong type. A field that *may* be absent is read with
`tryStr` / `tryInt` / `tryFloat` / `tryBool` (or `get` / `has`), which answer `nil`:

```zebra
# file: stdlib-json.zbr
# teaches: JSON parsing and generation
# chapter: 19

def main()
    var text = "{\"name\": \"Alice\", \"age\": 30}"
    var parsed = Json.parse(text)
    if parsed as v
        var name: str = v["name"]?                   # required: throws if absent
        var age: int = v["age"]?
        print(name)
        print(age)
        print(v.tryStr("nickname") orelse "(none)")  # optional: nil if absent
    else
        print("invalid JSON")
```

---

## File I/O

Use `File`, `Dir`, and `Path` for file system operations:

```zebra
# file: stdlib-file-io.zbr
# teaches: file system operations
# chapter: 19

def main()
    # File.read/File.write are plain-value calls, not `throws` — they are
    # NOT paired with `catch`. A missing file panics the process, so guard
    # with File.exists() first. See Chapter 20 for the full explanation.
    if File.exists("data.txt")
        var content = File.read("data.txt")
        print(content)
    else
        print("could not read")

    # Write a file
    File.write("output.txt", "Hello from Zebra!")
```

See **Chapter 20** for a deeper dive into file I/O.

---

## Console I/O

```zebra
# file: stdlib-console-io.zbr
# teaches: printing to console
# chapter: 19

def main()
    # Simple output
    print("Hello, World!")

    # String interpolation
    var name = "Alice"
    var age = 30
    print("${name} is ${age} years old")

    # Formatted output
    var price = 19.99
    print("Price: $${price}")
```

---

## Structured Logging

`Log` writes timestamped lines to stderr (or a file you pick) at four
severity levels:

```zebra
def main()
    Log.info("server starting on :8080")
    Log.warn("config key missing — using default")
    Log.err("database connection failed")   # `Log.error` is the same call

    # JSON-lines output for ingestion by log aggregators. `data` is a plain
    # str that gets embedded as the JSON-string value of the "data" field —
    # it is NOT merged in as structured key/value pairs, so pre-format it
    # yourself if you want nested JSON there.
    Log.json("info", "request handled", "method=GET path=/api")

    # Also append each later JSON line to a file (stderr still gets it):
    Log.setFile("./out.log")
    Log.json("info", "now also in out.log", "")
```

| Call | Notes |
|---|---|
| `Log.info(msg)` / `Log.warn(msg)` | Timestamped line; uppercase level prefix |
| `Log.err(msg)` / `Log.error(msg)` | Same, at error level; the two names are one call |
| `Log.json(level, msg, data)` | One JSON object per line; `data` is a `str`, embedded as the "data" field's string value |
| `Log.setFile(path)` | Also append each later `Log.json` line to `path` (stderr still gets it); `info`/`warn`/`err` lines are not written there; `""` closes it |

For interactive output use `print`; for diagnostic output meant for
operators or log files, use `Log`.

---

## SQL via `Sqlite`

`Sqlite` opens a SQLite database file (or an in-memory database) and
runs queries. The whole module is built on the SQLite C amalgamation
linked into the binary — no separate DB server.

```zebra
def main()
    # Sqlite.open returns SqliteDb? — nil on failure — so unwrap before
    # calling methods on it.
    var db = Sqlite.open("./data.db")!        # or ":memory:" for in-memory
    db.exec("CREATE TABLE IF NOT EXISTS users (id INTEGER, name TEXT)")
    db.exec("INSERT INTO users VALUES (1, 'Alice')")
    db.exec("INSERT INTO users VALUES (2, 'Bob')")

    for row in db.query("SELECT id, name FROM users")
        print("${row.asInt("id")}: ${row.asStr("name")}")

    db.close()
```

| Call | Returns | Notes |
|---|---|---|
| `Sqlite.open(path)` | `SqliteDb?` | `nil` on failure — always unwrap/check before use; `:memory:` for in-memory |
| `db.exec(sql)` / `db.exec(sql, [params])` | `void` | Run a statement without expecting rows; `?` in the SQL is bound, in order, to the list's values (`int`, `str`, `float`) |
| `db.query(sql)` / `db.query(sql, [params])` | list | Snapshot of rows — `for row in db.query(...)` iterates it. A refused query gives an empty list: check `lastError()` |
| `db.lastError()` / `db.lastErrorCode()` | `str?` / `int` | SQLite's message and result code for the last call's refusal (`19` constraint, `5` busy, ...); `nil` / `0` after a call that succeeded |
| `row.asInt(col)` / `asStr(col)` / `asFloat(col)` / `asBool(col)` | typed | Column value at `col` — the **column name**, not an index. Each converts as SQLite does (a `REAL` read by `asInt` truncates; `asBool` is "the number is not zero"); `NULL` reads as the zero value |
| `row.has(col)` / `row.isNull(col)` | `bool` | Does the row have that column; is its stored value `NULL` |
| `db.begin()` / `db.commit()` / `db.rollback()` | `void` | Transaction control |
| `db.close()` | `void` | Release the database handle |

A column name the row does not have **stops the program**, naming the columns it does have
(`no column 'nmae' in this row (columns: id, name)`): a misspelt name is a bug, not a zero.
Ask with `row.has(col)` when a column may be missing.

**Pass user input as parameters, never by building the SQL string:**
`db.exec("INSERT INTO users VALUES (?, ?)", [id, name])`. A name like
`O'Brien` then needs no escaping, and input cannot change the statement.

**A refused statement does not stop the program.** SQLite's message is printed on
stderr and kept until the next call: `exec` returns as usual, so check `db.lastError()`
straight after each write whose failure matters (a later call that succeeds clears it):

```zebra
db.begin()
db.exec("INSERT INTO users VALUES (?, ?)", [3, "carol"])
if db.lastError() as why
    db.rollback()
    print("insert refused: ${why}")
else
    db.commit()
```

---

## Compression: `Compress`

`Compress.gzip` and `gunzip` round-trip gzip. Both actually work on `str`
values, not `List(byte)` — the compressed bytes come back as a `str` (use
`.len`, not `.count()`), and `gunzip` returns `str?` since decompression
can fail on invalid input:

```zebra
def main()
    var src = "the quick brown fox jumps over the lazy dog"
    var compressed = Compress.gzip(src)
    print(compressed.len)  # smaller than src.len for typical input

    var decompressed = Compress.gunzip(compressed)
    if decompressed as d
        print(d)  # same as src
    else
        print("gunzip failed")
```

| Call | Returns | Notes |
|---|---|---|
| `Compress.gzip(data)` | `str` | gzip-compress a string; result is raw bytes packed into a `str`, not text |
| `Compress.gunzip(data)` | `str?` | gzip-decompress; `nil` on invalid input, including a wrong CRC-32 or length trailer (since 0.9.2) |

Useful when reading or writing `.gz` files, or when sending compressed
payloads over the network without depending on the transport's
compression.

---

## Cryptography: `Crypto`

`Crypto` provides authenticated symmetric encryption (AES-256-GCM). It's
the right tool for "encrypt this value so an operator can't read it". It
also hashes passwords (argon2id), makes secure random tokens and compares
secrets in constant time. It is not for TLS (use the `Ws` / `Http` modules,
which handle TLS themselves).

> **Deriving a key.** `Crypto.deriveKey(secret, salt)` turns a secret and a salt into a
> 32-byte key, returned as 64 hex characters (HKDF-SHA256). HKDF is fast by design, so
> it does not slow down someone guessing a weak human password: derive from a long
> random secret (from a secrets manager or an environment variable). To store a
> password a person typed, use `Crypto.hashPassword` instead (below).

```zebra
def main()
    var key = "a-fixed-32-byte-demo-key-value!!"
    var ciphertext = Crypto.encrypt(key, "secret message")
    print(ciphertext)  # hex-encoded blob

    var plaintext = Crypto.decrypt(key, ciphertext)
    if plaintext as msg
        print(msg)  # "secret message"
    else
        print("decrypt failed — wrong key or tampered ciphertext")
```

| Call | Returns | Notes |
|---|---|---|
| `Crypto.encrypt(key, plaintext)` | `str` | AES-256-GCM; output is hex-encoded |
| `Crypto.decrypt(key, ciphertext)` | `str?` | `nil` on authentication failure (wrong key or tampered ciphertext) |
| `Crypto.deriveKey(secret, salt)` | `str` | HKDF-SHA256; a 32-byte key as 64 hex characters |
| `Crypto.hashPassword(pw)` | `str` | argon2id, as a PHC string carrying its own random salt; store the whole string |
| `Crypto.verifyPassword(pw, phc)` | `bool` | true when `phc` is that password's hash; a malformed string is `false` |
| `Crypto.randomToken(n)` | `str` | `n` bytes from the OS's secure random source, as `2n` hex characters |
| `Crypto.equal(a, b)` | `bool` | compare tokens and MACs in time that does not depend on where they differ |

Notice the key comes **first** in both calls — some older notes show
`Crypto.encrypt(plaintext, key)` with the arguments reversed, which
compiles (both are `str`) but silently encrypts the wrong value and
then fails to decrypt. Check argument order against the table above.

The `str?` return on `decrypt` is the API's safety mechanism — checking
for `nil` is **mandatory** because that's how you detect a tampered or
forged ciphertext. Don't `!` the result without thinking about it.

Storing a password is a different job: keep only its hash, and check a login against it.

```zebra
# file: stdlib-crypto-password.zbr
# teaches: hashing and verifying a password
# chapter: 19

def main()
    var stored = Crypto.hashPassword("correct horse battery staple")
    print(stored.startsWith("$argon2id$"))
    print(Crypto.verifyPassword("correct horse battery staple", stored))
    print(Crypto.verifyPassword("wrong guess", stored))
```

It prints `true`, `true`, `false`. The hash carries its own random salt, so hashing the
same password twice gives two different strings, and both verify.

---

## Dates with Time Zones: `DateTime.inZone`

The `DateTime` module ships with an embedded IANA timezone table covering
82 zones. `inZone("Region/City")` is an **instance** method — call it on
a `DateTime` value (such as the one `DateTime.now()` returns), not on the
`DateTime` module itself: `DateTime.inZone(...)` is refused, and the message
names the module's static functions (`fromEpoch`, `local`, `now`, `of`).
There's also no `toString()` on `DateTime`; printing a value directly dumps its
internal struct, so format it with `toIso8601()` (or `format(pattern)`,
covered in Appendix B) instead. `inZone` returns `DateTime?`: a zone name that is not in
the table gives `nil`, never a silent UTC, so bind the result before using it:

```zebra
def main()
    var now_utc = DateTime.now()
    print("UTC:    ${now_utc.toIso8601()}")
    for zone in ["America/New_York", "Asia/Tokyo", "Australia/Sydney", "Mars/Olympus"]
        if now_utc.inZone(zone) as local
            print("${zone}: ${local.toIso8601()}")
        else
            print("${zone}: not in the zone table")
```

> **The zoned value is the same moment.** Since 0.9.2 a value from `inZone` keeps the
> instant and carries its offset in `offsetMinutes`: `toIso8601()` prints New York's
> wall clock with its offset (`11:07:41-05:00`, where a UTC value ends in `Z`), and
> `==`, `before` and `secondsBetween` compare instants, so a zoned view and its UTC
> original are equal. In 0.9.1 the zoned value printed `11:07:41Z` and compared off by
> the offset ([#107](https://github.com/torial/zebra-language/issues/107)).

The table includes the major US, EU, AU, and NZ zones plus the typical
international set. Each zone follows its current rules, so offsets are right for
dates from 2027 on and for recent years; a date before a zone's current rules
(US summer time before 2007, the EU's before 1996) can be an hour off
([#173](https://github.com/torial/zebra-language/issues/173)).

> **There is no way to list the zone table at run time.** `DateTime.listZones()`
> does not exist (the compiler refuses it by name), so treat the zone families
> above as the reference.

---

## Practical Patterns: Data Processing

```zebra
# file: stdlib-data-processing.zbr
# teaches: combining stdlib functions for data processing
# chapter: 19

def main()
    # Parse CSV and calculate statistics
    var data = "Alice,95\nBob,87\nCharlie,92"

    var lines = data.split("\n")
    var scores = HashMap(str, int)()

    for line in lines
        var parts = line.split(",")
        if parts.count() == 2
            var name = parts.at(0)
            # tryInt(), not toInt() — toInt() returns a plain int (0 on bad
            # input), which can't be nil-checked.
            if parts.at(1).tryInt() as score
                scores.set(name, score)

    # Report
    for name, value in scores
        print("${name}: ${value}")
```

---

## Key Takeaways

1. **Know Your Tools** — The standard library covers 80% of common tasks. Check the API before rolling your own.

2. **String Operations** — Master `.split()`, `.join()`, `.contains()`, `.replace()` and type conversions — you'll use them constantly.

3. **Collections** — `List` for sequences, `HashMap` for key-value lookups. Use `.set()` / `.get()` for HashMap access.

4. **Math Module** — `Math.sin()`, `Math.sqrt()`, `Math.PI` etc. — a real module, not just arithmetic operators.

5. **System Access** — `sys.args()` for raw args, `sys.exit()` for process control, `Arg.parse()` for structured CLI parsing.

6. **Read Documentation** — This chapter is a tour, not exhaustive. The full API reference is in **Appendix B**.

---

## Exercises

1. **Word Frequency Counter** — Split a string by spaces, count unique words with a HashMap
2. **Case Converter** — Read user input, convert to upper/lower case based on command-line flag
3. **CSV Validator** — Parse CSV data, ensure all rows have same number of columns, report errors
4. **Math Calculator** — Use `Math.sin`, `Math.cos`, and `Math.sqrt` to compute the distance between two points

---

## What's Next

You now understand what's available in the standard library. Chapter 20 covers extending that capability with file I/O and system access for real-world programs.
