# Persona review: back-end engineer

## 1. Who I am
Ten years of Java/C# and Go: web services, pipelines, SQL, queues, Linux containers. I am deciding whether Zebra could go to production.

## 2. Where I would have stopped reading
I did not quit. My trust first dropped at 12:146, where a two-line example's comment says the wrong value. I would have stopped *evaluating for production* after finding that a failed SQL statement just carries on (finding 1) and a panicking pool task kills the process (finding 2).

## 3. Findings (most damaging first)

1. **[blocks]** Part-5-Ecosystem/19-Standard-Library-Tour.md:546 and :557: `db.exec` returns `void`, and I found nowhere in the book saying what a failing statement does. I ran one: it printed `sqlite: exec failed` to stderr, continued, and exited 0. The row was lost and my code had no way to know. By inference, a `begin`/`commit` around it would commit the rest.
 - Fix: State the failure behaviour next to the table, say how to detect it (or that you cannot), and warn that transactions cannot be made safe without that.

2. **[blocks]** Part-3-Advanced-Features/14c-Concurrency-Channels-and-Threads.md:312: "Task panics terminate the worker, not the program". A pool task reading a missing file ended the whole process (exit 1; "alive" never printed). Line 136 says the same kind of thing for `sys.go`; I did not test that one. The chapter's file processor calls `File.read` inside a pool (405, 418-422).
 - Fix: Say a panic in any thread ends the process, and list what panics.

3. **[blocks]** 19-Standard-Library-Tour.md:557: to parameterise, "build the SQL string explicitly". That is SQL injection as the official advice, with no warning or escaping function. "Use `Crypto`" for sensitive values does not address it. My ordinary name `O'Brien` broke the statement.
 - Fix: Say plainly that there is no safe way to pass user input yet, or show an escape routine and its limits.

4. **[blocks]** Part-5-Ecosystem/22b-Build-System-and-Tooling.md:18: "build a Linux binary from your Windows machine". I set `t.platform("x86_64-linux")`, `zebra build` reported success, and I got a Windows PE `app.exe`. The platform was silently ignored, at least on this development build. Lines 247-252 also describe different steps. The printed command showed neither the platform nor the `ReleaseSafe` option (282); the 15.7 MB binary looks unoptimised, though I did not compare.
 - Fix: Verify against 0.9.1; either fix it or say cross-compilation does not work, and give the working route.

5. **[confuses]** Part-3-Advanced-Features/12-Error-Handling-with-Results.md:21-22 (and Part-1-Foundations/01-Getting-Started.md:33): `throws` is "the only way a function can fail". Then 20-File-IO-and-System-Access.md:28-31 and 625-627 show `File.read`/`File.write` panicking uncatchably. The exists-then-read wrapper (20:78-81) races and does not cover permissions.
 - Fix: In chapter 12, separate "errors" from "panics", list the panicking stdlib calls, and drop "only".

6. **[confuses]** 14b-Memory-Management-and-Lifetimes.md:5 calls itself required for long-running services, yet 17-18_Projects-2-3.md's server never says what happens to per-request allocations. By 14b:21 they live until exit. Is that a leak per request? Threads share the arena (14c:16) and it has a mutex (22b:302), but is an `allocate` scope per-thread? I found no answer.
 - Fix: Show where `allocate` can go in a request handler and how the response and any stored `User` get out of it, state whether it is per-thread, and show a `--census` run under load.

7. **[confuses]** 17-18_Projects-2-3.md:168 sends me to 14c to guard a shared `List`. 14c offers `Atomic` int/bool and channels, and I found no mutex or lock type offered to the programmer. No owner-thread pattern is shown.
 - Fix: Show the channel-owner version of `users`, or say there is no lock.

8. **[confuses]** 12:146-147: `parse_int("abc") catch 0` is commented `# 0`. It prints 42. Line 49's `parse_int` never parses. The first error example teaches nothing.
 - Fix: Use `tryInt()` and raise on nil, as the exercise at 269 does.

9. **[confuses]** 14c:279 says `submit` "queues"; 14c:320 says it "waits if all workers are busy". Separately, by my reasoning (not run): in the `pool.wait()`-then-drain pattern (345-355), a channel smaller than the result count leaves workers blocked on `send`. The chapter never warns of that.
 - Fix: State which `submit` behaviour is true, and the capacity rule.

10. **[slows]** Deployment: 22b:19 says `ReleaseSafe` to ship; 22b:320 says `--release --turbo`, which strips contracts. `--emit-exe` appears only in flag tables. A search of the book found nothing on static linking, containers or shutdown signals, and nothing on which libc a built program needs.
 - Fix: One "Shipping a service on Linux" section.

11. **[slows]** Unbacked numbers: "under 1000 RPS" (20:511) and "fast executable" (01:237), with no measurement.
 - Fix: Give a measured figure with its setup, or remove the number.

12. **[nit]** Appendix-B-Stdlib.md:102 says `toInt()` returns `int?`; Appendix-C-Troubleshooting.md:53 says plain `int`, 0 on bad input. The router (17-18:116) uses `toInt`, so by Appendix C `/api/users/abc` looks up id 0 instead of returning 400 (not run).
 - Fix: Correct Appendix B and use `tryInt` in the router.

## 4. What worked
- Stated limits raise my trust: no join, no backpressure (14c:131-135); build stubs (22b:254-255); the unlocked list race (17-18:153-157); all responses labelled `text/html` (17-18:212-213).
- 14b:136-151 openly says the compiler cannot always catch a dangling reference.
- `--census` (14b:389-410) is exactly the tool I would want for leak hunting, and `-1` rather than `0` when unmeasured is good.
- Testing needs no setup, with exit codes and `--only`/`--tag` for CI (22c:156-178).
- Mandatory `?` propagation reads well to a Go developer (12:165, 311).

## 5. Examples I ran
Files are in `C:\Projects\.zebra-tmp\zz_persona\backend\`, on the development build, so differences from 0.9.1 are possible.

| File | Book says | Happened |
|---|---|---|
| `poolpanic.zbr` | panic kills only the worker | `thread panic: File.read error`, program exited 1 |
| `hmrebuild.zbr` | rebuild a HashMap to get it out of `allocate` (14b:187-193) | Worked in this run: 200/200 keys |
| `ch12.zbr` | `catch 0` gives 0 | Printed 42; method-level `catch` worked |
| `sqlerr.zbr` | nothing about errors | Error on stderr, continued, 0 rows, exit 0 |
| `xc\build.zbr` | Linux binary | Windows PE, reported success |

## 6. Verdict
I would keep reading out of interest, but would not put a service on this today: a failed database write carries on silently, there are no bound parameters, a panic in a pool task takes the process down although the book says it will not, and the advertised cross-compile produced a Windows binary. The single change that would help most is an honest "Production limits" chapter that states failure behaviour (what panics, what only prints, what kills the process), memory behaviour under load, and what does not exist yet.
