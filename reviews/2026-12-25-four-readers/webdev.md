# Persona review: front-end web developer (`webdev`)

## 1. Who I am
Four years of JavaScript/TypeScript (React, some Angular), npm and Vite, async/await and JSON everywhere.
Comfortable with closures and map/filter/reduce; new to significant indentation.

## 2. Where I would have stopped reading
I would finish the path, but stop believing I could ship with this after chapter 20. My first app calls a JSON API, and I found no client call, no statement about async, and nothing on packages where I was reading.

## 3. Findings

1. **[blocks]** Part-5-Ecosystem/20-File-IO-and-System-Access.md:494 — It promises HTTP "client and server", then shows only a server. I found no `Http.get`, `post` or `request` anywhere in the book. The "API Client" at 12:193 makes no request. The language repo's QUICKSTART:4989 documents `Http.get`, which I would not have found.
   - Fix: add a client example: GET, check the status, parse the JSON.

2. **[blocks]** Part-5-Ecosystem/19-Standard-Library-Tour.md:404 — JSON is off my path; I found it by grep and would probably not have guessed "Standard Library Tour" early. It reads only flat fields. `tryList`/`tryObj` are nowhere in the book, so I cannot walk an array of users. Typed `parseStrict` is only in Appendix-D-Attributes.md:159. Its example works, but with a `List(str)` field I got `use of undeclared identifier '_json_parse_strict_User'` (dev build).
   - Fix: add a nested-array JSON example, and state which field types `parseStrict` supports (or fix the error).

3. **[confuses]** Part-3-Advanced-Features/11-Nil-Tracking-and-Safety.md:100 — "Narrowing follows the `if x != nil` block, not an early `return`." The same chapter then relies on early-return narrowing (229-231, 259-266, 272-278, 426-432), and my guard-clause test compiled and ran without `!`. This is TypeScript's everyday pattern, so the warning hurts. (Possibly a version difference.)
   - Fix: delete or correct lines 100-111.

4. **[confuses]** Part-5-Ecosystem/20-File-IO-and-System-Access.md:28 — `File.read` panics, uncatchable. But 12:21 says `throws` "is the only way a function can fail", and 01:33 says a failure cannot be silently dropped. In JS I wrap `readFile` in try/catch; here the book contradicts itself about what I can rely on.
   - Fix: in chapter 12, say which stdlib calls panic and which failures are not `throws`.

5. **[confuses]** Part-3-Advanced-Features/12-Error-Handling-with-Results.md:311 — "Mark every call to a `throws` function with `?`". Yet unmarked calls appear at 12:97, 12:214, 15:281, 20:94 and 20:568. They seem to be exactly the defs with a `catch` clause, but I never saw that exception stated.
   - Fix: one sentence: "Inside a def with a `catch` clause, no `?` is needed."

6. **[confuses]** Part-5-Ecosystem/20-File-IO-and-System-Access.md:424 — `Tcp.serve(..., def(conn)` blocks, `ws.recv()` blocks, and nowhere on my path does it say there is no async/await, promise or event loop. My first question ("does a slow request freeze the server?") is answered off path, at 17-18:153 (thread per connection).
   - Fix: a short "No async/await" box in chapter 20: calls block, concurrency is threads and channels, link 14c.

7. **[slows]** Part-1-Foundations/03-Collections.md:346 — "Filter and Transform" is a hand-written loop, as is 15:439's "List Filtering Pipeline". I assumed Zebra had no `map`/`reduce`. It does: my `filter -> map -> reduce` pipeline over objects printed `30`, first try. The book has no `.map(` or `.reduce(`; `.filter(` first shows at 19:183. Chapter 15's opening pipelines only repeat dot-chaining.
   - Fix: teach `map`/`filter`/`reduce` in chapter 3, and use them in chapter 15.

8. **[slows]** Part-3-Advanced-Features/11-Nil-Tracking-and-Safety.md:256 — "Optional Chaining" shows nested `if == nil` returns. I found no `?.` anywhere in the book, though the repo's QUICKSTART:1533 documents `node?.next`. A TS developer would conclude it does not exist.
   - Fix: show `user?.address?.city orelse "unknown"`, and say `orelse` is `??`.

9. **[slows]** Part-1-Foundations/01-Getting-Started.md:468 — "The executable was created" and run `./hello`. No command shown in this chapter keeps one. `--emit-exe=PATH`, which is how I would ship, appears only in 22b:300 and Appendix E.
   - Fix: add `zebra --emit-exe=hello hello.zbr` to "Common Commands" and correct the troubleshooting entry.

10. **[slows]** Part-1-Foundations/01-Getting-Started.md:128 — "Your First Program" never says indentation makes the blocks: no braces, no colons, spaces or tabs. I found no explanation in chapters 1-3. Then 02:701 and 11:468 write `if value != nil { ... }`, which sends me back to braces.
    - Fix: three lines on indentation after hello world, and remove the braces in both takeaways.

11. **[slows]** Part-5-Ecosystem/22b-Build-System-and-Tooling.md:257 — I looked for npm. `b.dependency()` "is a no-op today", off my path. The introduction and chapter 1 say nothing about packages.
    - Fix: say in chapter 1: no package manager yet; you use the stdlib, local files (`use`), C and Zig.

12. **[nit]** Part-1-Foundations/03-Collections.md:158 — `list.remove(item)` ("Take items"), but 03:79 says remove takes an index. Line 216 calls `set`/`get` canonical while the examples use `put`. In JS terms I cannot tell which is right.
    - Fix: use `remove(index)` and `set` throughout.

Also seen: 11:32 says `name` "Can't be nil", but `User()` is built before it is set and I never learn what it holds; 08:228 has an editorial "(BUG to file)" left in.

## 4. What worked
- 02:63-112: overflow stops the program, with explicit wrap and clamp operators. Clearer than anything about JS numbers.
- 11:113-134: `if x as n` is obvious and pleasant.
- 04:175-199 (seen by search, off path): closure sharing explained precisely, including loop variables, which answers a JS scar.
- 08:31-57: interfaces read like TS; explicit `implements` is easy.
- 15:165-168: "left value becomes the first argument" is stated plainly.
- 20:23-41: honest about what `File.read` does, before I got bitten.

## 5. Examples I ran
All in `C:\Projects\.zebra-tmp\zz_persona\webdev\`, development build.

| File | Book says | Happened |
|---|---|---|
| guard.zbr | early return does not narrow (11:100) | compiled, printed `HI` |
| fp.zbr | (not taught on my path) | pipeline with filter/map/reduce printed `30`, `["ann", "bob"]` |
| json.zbr | typed parse via `@reflectable` (Appendix D), with a `List(str)` field added by me | build failed: undeclared `_json_parse_strict_User` |
| json2.zbr | Appendix D's example, trimmed | printed `Alice` |
| iface.zbr | `def error` in an interface fails to build (08:223) | failed as warned, with a raw Zig parse error |

## 6. Verdict
I would keep reading: nil tracking, `throws` and interfaces map well from TypeScript, and the syntax was less foreign than I feared. I would not yet build something to ship, because the book leaves me without its HTTP client, JSON arrays, the async story or packages, and hides map/reduce and `?.`. The one change that would help most is a "Coming from JavaScript/TypeScript" page near chapter 1: `=>` → `def(x) = …`, `??` → `orelse`, `?.`, objects → class or `HashMap`, `fetch` → `Http.get`, `JSON.parse` → `Json.parse`, no async/await, no npm.
