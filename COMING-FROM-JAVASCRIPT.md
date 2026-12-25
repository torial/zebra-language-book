# Coming from JavaScript and TypeScript

If you write TypeScript, much of Zebra will feel familiar: static types, interfaces,
`T | null` tracking, closures, and `map` / `filter` / `reduce`. The surface is different
(indentation instead of braces, words instead of symbols), and three things you rely on
every day are absent or work differently: the event loop, npm, and objects as
dictionaries. This page maps one to the other.

## Syntax at a glance

| JavaScript / TypeScript | Zebra |
|---|---|
| `{ ... }` blocks | the lines indented (4 spaces) under the header; no braces, no semicolons |
| `const x = 1` / `let x = 1` | `var x = 1` (the compiler works out what is never reassigned) |
| `function f(a: number): string` | `def f(a: int): str` |
| `(x) => x * 2` | `def(x) = x * 2` |
| `` `n=${x}` `` | `"n=${x}"` (every string interpolates) |
| `a ? b : c` | `if(a, b, c)` |
| `===`, `!==` | `==`, `!=` (there is no loose `==`) |
| `&&`, `\|\|`, `!` | `and`, `or`, `not` |
| `null`, `undefined` | `nil` (one of them, and only where the type allows it) |
| `x ?? fallback` | `x orelse fallback` |
| `user?.address?.city` | `user?.address?.city` (the same) |
| `for (const x of xs)` | `for x in xs` |
| `for (let i = 0; i < n; i++)` | `for i in 0..n` |
| `class Dog extends Animal` | no inheritance: `class Dog implements Animal` (an interface), or `adds` a mixin |
| `constructor(...)` | `cue init(...)` |
| `this.name` | `this.name`, or `.name` |
| `throw new Error("bad")` | `raise "bad"` |
| `try { } catch (e) { }` | a `catch` clause on the `def`, or `expr catch fallback` |
| `import { x } from "./m"` | `use m` (a file `m.zbr` beside this one) |
| `console.log(x)` | `print(x)` |
| top-level code in a module | everything runs from `def main()` |

## null and undefined become one checked `nil`

In TypeScript with `strictNullChecks`, `string | null` must be narrowed before use.
Zebra has the same rule with less syntax: `str?` may be nil, `str` may not, and a check
narrows. A guard clause works as it does in TypeScript.

```zebra
class Address
    var city: str = ""

class User
    var name: str = ""
    var address: Address? = nil

def cityOf(u: User?): str
    return u?.address?.city orelse "unknown"

def greet(name: str?): str
    if name == nil
        return "hello, stranger"
    return "hello, ${name}"          # name is a str here

def main()
    var u = User()
    print(cityOf(u))                  # unknown
    var a = Address()
    a.city = "Lisbon"
    u.address = a
    print(cityOf(u))                  # Lisbon
    print(greet(nil))                 # hello, stranger
    print(greet("ana"))               # hello, ana
```

There is no `undefined`: a field always holds a value (its default, or `nil` if it is
optional), and reading a missing map key gives `nil` through `get`.

## Objects, JSON and maps

A JavaScript object does three jobs that Zebra splits:

- **A record with known fields** is a `class` (or a `struct`, a value type: chapter 07b).
- **A dictionary with keys you discover at run time** is a `HashMap`: `{"a": 1}` is a
  `HashMap(str, int)`; read with `m.get("a")` (an `int?`), write with `m.set("a", 2)`.
- **Parsed JSON** is a `JsonValue`. `Json.parse(text)` gives one (or `nil` if the text is
  not JSON), and you read it with `tryStr`, `tryInt`, `tryObj`, `tryList`, each `nil` when
  the key is missing or of another type:

```zebra
def main()
    var text = "{\"users\": [{\"name\": \"ana\", \"age\": 31}, {\"name\": \"bo\"}]}"
    if Json.parse(text) as doc
        if doc.tryList("users") as users
            for u in users
                var name = u.tryStr("name") orelse "?"
                var age = u.tryInt("age") orelse -1
                print("${name} ${age}")
    var out = Json.object()
    out.put("ok", "yes")
    print(out.stringify())            # {"ok":"yes"}
```

That prints `ana 31` and then `bo -1`. When the JSON has a fixed shape, a
`@reflectable` class and `Json.parseStrict(User, text)` read it into the class in one
call (fields of type `int`, `float`, `bool` and `str`; Appendix D).

## Arrays

`List(T)` is the array. It has the methods you expect, taking `def(x) = ...` lambdas:

```zebra
def main()
    var prices = [12, 5, 30, 8]
    var cheap = prices.filter(def(p) = p < 10)
    print(cheap)                                       # [5, 8]
    print(prices.map(def(p) = p * 2))                  # [24, 10, 60, 16]
    print(prices.reduce(0, def(sum, p) = sum + p))     # 55
    print(prices.any(def(p) = p > 25))                 # true
    print(prices.count())                              # 4
```

Like JavaScript arrays, lists are shared by reference: `var b = a` is the same list, and
`a.copy()` makes a new one. Two lists compare equal with `==` when their contents are
equal, which JavaScript's `===` never does.

## No event loop: calls block, and concurrency is threads

There is no `async`, `await` or `Promise`. A call such as `Http.get(url)`,
`File.read(path)` or `sock.recv()` **waits** until it is done, and the program carries on
after it. When you need several things at once you use threads:

- `sys.go(def() ...)` runs a function on a new thread;
- `Chan(T)` is a channel the threads send values through (a queue between them);
- `ThreadPool(n)` runs submitted tasks on `n` threads, for bounded work.

Chapter 14c covers all three. The model is Go's rather than Node's: blocking calls on
several threads instead of callbacks on one. A server built with `Http.serve` handles
each connection on its own thread, so a slow request does not stop the others.

## Fetching and serving HTTP

```zebra
def main()
    if Http.get("https://example.com") as r
        print(r.status)
        print(r.text.len)
    else
        print("the request did not complete")
```

`Http.get` gives `nil` only when no response arrived (no connection, DNS, TLS); a 404 is
a response whose `status` is 404. `Http.post(url, body)`, `Http.request(method, url,
headers: {...}, body: s)` and `Http.json(url)` (GET and parse) are the others. A
response's headers are not captured yet: only the status and the body come back.
Serving HTTP is chapter 17.

## Packages: there is no npm yet

Zebra has no package manager. A program is built from:

- the **standard library**: JSON, HTTP, files, regex, SQLite, CSV, time, crypto,
  threads and more are built in, nothing to install (chapter 19);
- **your own modules**: `use m` reads `m.zbr` beside the file;
- **C and Zig code**: `use` a `.c` file or a prebuilt library (chapter 22).

`b.dependency(...)` in a build file is a placeholder for a future package manager and
does nothing today.

## Shipping

`zebra --emit-exe=app app.zbr` writes one native executable with nothing to install
beside it: no runtime, no `node_modules`. Add `--release` for an optimised build
(chapter 22b). Building for another operating system from yours is not supported yet.
