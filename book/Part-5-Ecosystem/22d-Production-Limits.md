# 22d: Production Limits

![](../img/zebra-production.png)

**Audience:** Anyone deciding whether to run a Zebra program as a service, or to ship one to users  
**Time:** 20 minutes  
**Prerequisites:** Chapters 12 (errors), 14b (memory) and 14c (threads) help, but are not required  
**You'll learn:** How a Zebra program fails, how its memory behaves when it runs for a long time, what threads may share, what a release build keeps, and what does not exist yet

---

The rest of the book teaches what Zebra does. This chapter is about where it stops: the
behaviour you need to know before a program runs unattended. Everything here is true of
Zebra 0.9.2. Where a limit has an issue in the
[compiler's tracker](https://github.com/torial/zebra-language/issues), it is named, so you
can see whether it has changed since.

## How a program fails

A Zebra program can fail in three different ways, and they need three different responses:

| kind | what happens | examples | what you do |
|---|---|---|---|
| **an error** | the function stops and its caller decides | anything that `raise`s; a `throws` function | `f()?` to pass it on, `catch` to handle it (chapter 12) |
| **a panic** | the **whole program** stops, with a message on stderr | a failed `File.read`, `x!` on nil, integer overflow, an index out of range, a broken contract | prevent it: check first, validate input |
| **a refusal** | the call reports and the program **carries on** | a SQLite statement refused; an HTTP request that never completed; malformed JSON | check the result every time |

### Errors

An error is part of a function's type. A function that can `raise` is called with `?`
(pass the error to my caller) or inside a `def` that has a `catch` clause, and a call with
neither is a compile error. So an error cannot be dropped by accident, and the place that
handles it is always visible in the code.

### Panics

A panic is not an error and cannot be caught. It ends the process, on whichever thread it
happens: a panic in a `ThreadPool` task or a `sys.go` thread ends the program, not just
that thread. The common causes:

- **File calls on a file that is not there or cannot be read.** `File.read(path)` and
  `File.write(path, text)` panic on failure, and there is no form that returns nil
  instead. `File.exists(path)` before the call avoids the common case, but it is not a
  guarantee: it is also true for a directory, a file can be unreadable, and it can
  disappear between the check and the read. Where the path comes from a user, check
  first and treat a panic as possible.
- **`x!` on a nil value.** Prefer `if x as v` or `x orelse fallback`, which cannot panic.
- **Integer overflow.** `+`, `-`, `*` and the other arithmetic operators stop the program
  when the true result does not fit, **in every build, `--release` included**. A program
  never carries on with a wrapped or invented number. Use the wrapping (`+%`) or
  saturating (`+|`) operators where wrapping is what you mean (chapter 02).
- **An index out of range**, in a list or a string. A negative index is refused, not
  counted from the end.
- **A contract that does not hold**: `require`, `ensure`, `invariant` and `assert`
  (chapter 14). `--turbo` removes the first three; `assert` stays.
- **Converting a float that does not fit** (`NaN`, or one beyond `int`) with `.toInt()`.

A string that is not a number is **not** a panic: `"abc".toInt()` is `0`. Use
`tryInt()`, which gives `nil`, whenever `0` and "not a number" must be told apart.

**Servers.** A handler that panics ends the whole server process. Start an HTTP server
with `restart: true` (`Http.serve(8080, handle, restart: true)`) and the process becomes a
supervisor that starts the server again after a crash, waiting 100 ms and doubling the
wait per crash; the sixth crash within 60 seconds stops it for good. The request that
crashed it gets a closed connection. Everything `main` does before the call runs again in
each new server process, and every module-level variable starts over, so state that must
survive a crash (a rate limit, a failed sign-in count) belongs in a database, not in
memory. `Ws.serve` and `Tcp.serve` have no `restart:`; run them under your system's
service manager (systemd, a Windows service) if they must come back after a crash.

### Refusals

Some calls report failure and return instead of stopping the program. These are the ones
to check every time:

- **SQLite.** A statement SQLite refuses (a constraint, a lock held past the busy timeout,
  a full disk) prints `sqlite: exec failed: ...` on stderr and returns as usual.
  `db.lastError()` holds the message for the **last call only**: the next call that
  succeeds sets it back to nil. So check it after each statement whose failure matters,
  not once at the end; a check before `commit()` alone misses a refusal followed by a
  statement that worked. A refused `query` returns an **empty list**, the same as a query
  that matched nothing, so check `lastError()` when the two must be told apart.

```zebra
def main()
    var db = Sqlite.open(":memory:")!
    db.exec("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER NOT NULL)")
    db.begin()
    var failed = false
    for id in [1, 1, 2]                  # the second insert reuses id 1
        db.exec("INSERT INTO accounts VALUES (?, ?)", [id, 100])
        if db.lastError() != nil
            failed = true
            break
    if failed
        db.rollback()
        print("rolled back")           # rolled back
    else
        db.commit()
    print(db.query("SELECT id FROM accounts").count())        # 0
```

  Pass values as parameters (`?` in the SQL, a list after it), never by building the
  SQL text: that is what keeps input from changing the statement.
- **HTTP client.** `Http.get` and the others return `nil` when no response arrived (no
  connection, DNS, TLS). A response with status 500 is not nil; check `r.status`.
- **JSON.** `Json.parse` returns `nil` for text that is not JSON; `tryInt`, `tryStr` and
  the rest return `nil` for a key that is missing or of another type.

## Memory in a long-running program

By default every allocation (strings, lists, objects) comes from one program-wide arena
and stays until the process exits. For a command-line tool that is ideal: no frees, no
leaks to chase, and the operating system takes it all back at exit. For a program that
runs for days, it means **memory grows with the work done**, and nothing returns it
before the process ends.

Two tools measure it. `sys.memStats().arenaBytes` is the arena's current size, cheap
enough to log every few minutes. `zebra --census app.zbr` counts allocations by source
line and reports, at exit, what each line still holds (chapter 14b).

An `allocate Arena()` block bounds memory: what is allocated inside it is freed when the
block ends. **But an `allocate` block is single-threaded only.** While a block is
open, what any thread allocates is treated as the block's, and is freed when the block
ends, so running one while another thread allocates corrupts memory and crashes the
program, on both backends (through Zig and through V)
([#168](https://github.com/torial/zebra-language/issues/168)). Every server
(`Http.serve`, `Ws.serve`, `Tcp.serve`) runs each connection on its own thread, so:

- do **not** put `allocate` blocks in a server's handlers, or anywhere a thread is running;
- expect a server's memory to grow with the requests it has handled;
- keep what handlers store bounded (cap caches, keep history in a database);
- for heavy batch work, run it in a separate single-threaded program, where `allocate`
  is safe, or restart the service on a schedule.

## Servers

- **A server listens on this machine only** unless it names an address. `Http.serve`,
  `Ws.serve` and `Tcp.serve` listen on `127.0.0.1` without a `host:`; pass
  `host: "0.0.0.0"` to accept connections from other machines. A server that works on your
  laptop and cannot be reached once deployed is usually this.
- **Fixed request limits.** `Http.serve` answers a request body over 1 MB with `413` and a
  header block over 16 KB with `431`, before the handler runs. Neither limit can be
  changed yet.
- **No TLS on the serving side.** `Ws.serve` and the other servers speak plain TCP: put a
  reverse proxy (nginx, Caddy) in front for HTTPS.

## Threads

- **Calls block.** There is no `async`/`await` or event loop. A call to `Http.get`,
  `File.read` or `sock.recv()` waits; concurrency is threads (chapter 14c).
- **A slow client holds a thread.** A server has no read deadline yet: a connection that
  sends slowly keeps its thread for as long as it stays open.
- **Sharing.** `Atomic(T)` is safe to update from any thread (counters, flags). A `List`
  or `HashMap` shared between threads has no guarantee: two threads writing one can
  corrupt it. Give data one owner thread and send it work and results through a
  `Chan(T)`. There is no lock type for programs to use.
- **A pool's channel needs room.** A `ThreadPool` task that `send`s on a channel blocks
  while the channel is full. If the pool's tasks send more results than the channel holds
  and nothing receives until `pool.wait()` returns, the tasks never finish: make the
  channel as large as the number of results, or receive while the pool runs.

## Building and shipping

- `zebra --emit-exe=app --release --turbo app.zbr` is the shipping build: optimised, with
  contracts removed (`--turbo`) and `assert`s, overflow checks and nil checks kept.
  `--release` on its own keeps contracts too.
- The executable needs nothing beside it: the runtime, and SQLite if the program uses it,
  are linked in. On Windows a `--release` build also writes a `.pdb` (debug symbols) next
  to it, which the program does not need.
- `zebra build` builds for the machine it runs on. It refuses a target that calls
  `platform(...)` or `option(...)`, naming the call, and builds nothing
  ([#167](https://github.com/torial/zebra-language/issues/167)); to ship a Linux binary,
  build it on Linux.

## What does not exist yet

So you do not look for it:

- building for another operating system (#167);
- a package manager (`b.dependency(...)` is a placeholder);
- `async` I/O, and a read deadline on servers;
- TLS on a server, and a configurable request size;
- request bodies sent in chunks (`Transfer-Encoding: chunked` is answered with `501`), and
  response headers on the HTTP client (only the status and the body come back);
- memory scopes in threaded programs (#168);
- a lock type for programs.

## A checklist before you deploy

1. Every `File.read` / `File.write` either cannot fail in production or is preceded by a
   check, and you know what happens if it panics anyway.
2. Every database write whose failure matters is followed by its own `lastError()`
   check, inside a transaction too: the value describes only the last call.
3. Every SQL statement takes its values as parameters.
4. No `x!` on a value that could be nil in production; no `.toInt()` where bad input must
   be detected.
5. A server meant for other machines passes `host:`; an HTTP server runs with `restart: true` (other servers under a service manager), and
   nothing that must survive a crash lives only in memory.
6. Memory is logged (`sys.memStats().arenaBytes`) and has been measured under a
   realistic load with `--census`.
7. No `allocate` block runs while a thread is running.
8. Shared state between threads is an `Atomic` or goes through a `Chan`.
9. The binary is built with `--release --turbo` on the operating system it will run on.

---

## Key Takeaways

- **Three failure kinds**: errors are caught, panics end the program (from any thread),
  refusals return and must be checked
- **Memory grows** in a long-running program; measure it, bound what you keep
- **`allocate` blocks are single-threaded only**: never in a server handler (#168)
- **Threads share safely** through `Atomic` and `Chan`, not through a shared `List` or `HashMap`
- **Ship** with `--release --turbo`, built on the target operating system
