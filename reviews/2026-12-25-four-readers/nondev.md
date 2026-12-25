# Persona review: the curious non-programmer

## 1. Who I am
An adult who uses email and spreadsheets and writes the odd Excel formula. I have never programmed. A friend said Zebra is readable.

## 2. Where I would have stopped reading
**Alone:** at installation (Part-1-Foundations/01-Getting-Started.md:53-57). I am asked to paste `irm ... | iex` into "PowerShell", and nothing says what that is, how to open it, or what success looks like. The front page had already said the book is "for experienced programmers" (introduction.md:5-6), so I would assume the problem is me.

**With my friend installing it:** in Chapter 2 around 02-Values-and-Types.md:63-175 (overflow, wrapping, saturating, literal suffixes). I skimmed the rest. The pictures of grades and shopping-style lists partly tempt me back, but Chapter 4's closures would lose me again.

## 3. Findings (most damaging first)
`01:`, `02:` and so on mean the matching chapter file under Part-1-Foundations/.

1. **[blocks]** 01-Getting-Started.md:53-81,126 — No explanation of a terminal, of how to create a `.zbr` file (which program? Word?), or of how to get the terminal into the folder holding it. "Prerequisites: None" (line 7) is not true for me.
   - Fix: add a short "Never used a terminal?" box: open it, make a folder, save plain text in Notepad or VS Code, `cd` there, run.

2. **[blocks]** introduction.md:5-6 vs 01:7 and 01:156 — One page says experienced programmers, the chapter says "All", with occasional "new to programming" boxes. I cannot tell whether this book is for me.
   - Fix: say plainly on the front page that it assumes programming experience, and name a path or resource for beginners. Or commit to beginners and supply what is below.

3. **[blocks]** Chapters 1-5 — Indentation is never taught as a rule, although it is how the program knows what belongs to `def`, `if` or `for`. The first mention is a lambda subtlety at 04-Functions-and-Scope.md:413. My first typing mistake would be spacing.
   - Fix: at 01:126-135, say lines inside `def main()` must be indented, by how much, and show the error if they are not.

4. **[confuses]** 02:63-175 — Before I have seen an `if` or a loop, I get bytes, `int8`, "panic", hashes, hex, `0xFF_32`, `+|`, `-%x`, `<<|`, and "Zig's operators". I cannot see why I would want any of it, and the refusal examples (02:135-141) use undeclared `k`, `u`, `n`.
   - Fix: move overflow, mixing and suffixes to a later "number details" section; leave one sentence and a link.

5. **[confuses]** 05-Control-Flow.md:691 vs 144-148 — The summary gives `var x = if cond: a else: b`. The body says that form does not work there. I ran it and it failed with `expected '(', got 'score'`. A beginner copies summaries.
   - Fix: change the takeaway to `var x = if(cond, a, b)`.

6. **[confuses]** 02:567-581 vs 03-Collections.md:332 — Chapter 2 says "Can't add int + float", then Chapter 3 divides a decimal by a count (`total / students.count()`) as working code. I ran the Chapter 2 case and got `13.14`, no error (perhaps a version difference). 02:699 also says "No silent type changes".
   - Fix: check against 0.9.1; if mixing is allowed, replace this mistake with one that really fails.

7. **[confuses]** 01:156-162 and throughout — Words used before, or without, explanation: "compile" (30, only drawn at 217), "type", "variable" (first used before 291), "statically-typed", "nil", "boilerplate", "string", "expression", "inferred", "class", "module". The "new to programming" box defines function and statement, but not variable or type, and comes after the code.
   - Fix: a ten-line "five words you need" box before the first program.

8. **[confuses]** 03-Collections.md:156-159 vs 79 — The beginner box says "Take items: `list.remove(item)`". Earlier in the chapter, remove takes a position, "not a value". The box written for me is the wrong one. For lists, counting from 0 is never stated as a rule either (02:287 says it for tuples; lists get only "`at(0)` gets the first").
   - Fix: write `list.remove(position)` and add "counting starts at 0".

9. **[confuses]** 01:318-325 — My error was "Hello " plus `count`. The "fix" prints `5`, and `count` has vanished. `.concat(5.toString())` is three new ideas, and the heading says "concatenation", a word not explained.
   - Fix: show `print("Hello ${count}")` as the one fix.

10. **[confuses]** 01:465-468 vs 152 — Troubleshooting says a program "compiles but doesn't run" and to type `./hello`, but 01:152 says `zebra hello.zbr` compiles and runs, and no `hello` file appeared in my folder (mine went to a temp folder). The diagram at 217-229 implies it would.
    - Fix: delete that entry or say which command leaves a `hello.exe` behind.

11. **[slows]** 02:527-541, 03:74-77, 03:310-333 — `class`, `def(x) = x == 20`, "predicate" and "Optional" appear before functions (ch 4) or classes (ch 7). I can type them but not read them.
    - Fix: use only lists, maps and text before chapter 4; say "don't worry, Chapter N" where unavoidable.

12. **[slows]** 04:60-67, 04:104-119, 05:521-535 — Examples whose point I can't see: `pad` returns its input unchanged; the scope lesson needs `class`, `static` and `pass`, none explained; "Forgetting the condition" shows code with a condition and claims "Both print regardless", which makes no sense beside the indented code.
    - Fix: give `pad` a real body or cut it; teach scope with two plain `def`s; replace the mistake with a mis-indented line.

## 4. What worked
- 01:126-154: a two-line first program with a three-point "what just happened". I understood it.
- 01:307-316: the error message with a caret, then translated into words.
- 01:292: `${name}` inside text reads like a mail merge. Very natural.
- 03:14: "Instead of declaring 100 separate variables" is the first time I saw why a list exists.
- 05:37-60: grades with `if / else if / else` reads like my Excel `IF`, only clearer.
- 05:428-467 and the exercises with hidden solutions: recognisable tasks (email check, phone book, grades).

## 5. Examples I ran
| File (in `nondev\`) | Book says | What happened |
|---|---|---|
| hello.zbr | prints `Hello, Zebra!` (01:145) | It did, after five lines: `compiling: … parsing… parsed OK, resolved OK, wrote …hello.zig`. A beginner would wonder about them; the book never shows them. |
| greet.zbr | concatenation error at 3:11 (01:308) | Matched. |
| mix.zbr | int + float is an error (02:572) | Printed `13.14`. |
| ifexpr.zbr | colon `if` form (05:691) | Parse error, as 05:147 says. |
| find.zbr | `find` prints 20, nil if none (03:75-77) | `20`, then `nil`. |

## 6. Verdict
The language does look readable, and the first page of code made me think I could do this. The book, though, is written for people who already program, and says so once while labelling itself "All" elsewhere. I would not get through installation alone, and with help I would give up in Chapter 2's number section. The one change that would help most is a true beginner on-ramp before Chapter 2: open a terminal, save a file, run it, indentation, and what a variable and a type are, with the overflow and suffix material moved out of the way.
