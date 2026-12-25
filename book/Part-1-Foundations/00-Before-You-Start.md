# 00: Before You Start

![](../img/zebra-before-start.png)

**Audience:** Readers who have never written a program  
**Time:** 30 minutes  
**Prerequisites:** A computer, and permission to install software on it  
**You'll learn:** What a program is, how to use a terminal and a text editor, how indentation works, and the few words the rest of the book assumes

---

If you have written programs before, in any language, skip to
[01: Getting Started](01-Getting-Started.md). This chapter is for everyone else: it
covers what every other chapter takes for granted.

## What a program is

A **program** is a list of instructions for a computer, written as text. You write the
text in a file. A tool called a **compiler** reads the file, checks that it makes sense,
and turns it into something the computer can run. Zebra's compiler is a program called
`zebra`; chapter 1 installs it.

So working with Zebra is always the same three steps:

1. **Write** instructions in a file whose name ends in `.zbr`.
2. **Run** `zebra` on that file.
3. **Read** what it prints: your program's output, or a message saying what is wrong.

There is no button to press. You give `zebra` its instructions by typing them into a
terminal.

## The terminal

A **terminal** is a window where you type a command, press Enter, and read the answer.
Everything in this book that looks like this is typed into one:

```
zebra --version
```

**Opening one:**

- **Windows:** open the Start menu, type `PowerShell`, and choose **Windows PowerShell**
  (or **Terminal**).
- **macOS:** press `Cmd`+`Space`, type `Terminal`, and press Enter.
- **Linux:** look for **Terminal** in your applications menu, or press
  `Ctrl`+`Alt`+`T` on many systems.

A terminal is always "in" one folder, called the **current directory**. Commands look
for files there. Three commands are enough to move around:

| Command | What it does |
|---|---|
| `pwd` | Print the folder you are in |
| `ls` | List the files in it (`dir` also works on Windows) |
| `cd name` | Go into the folder `name`; `cd ..` goes back up one level |

Try it now: open a terminal, type `pwd`, and press Enter. It prints a folder path,
something like `C:\Users\you` or `/home/you`. That is where you are.

Make a folder for the book's programs and go into it:

```
mkdir zebra-practice
cd zebra-practice
```

Every time you open a new terminal for this book, `cd zebra-practice` first.

> **Nothing happened?** Many commands print nothing when they succeed. `mkdir` and `cd`
> are two of them. Silence usually means it worked; an error always says so in words.

## A text editor

A program is **plain text**: letters, digits and punctuation, with no fonts or
formatting. Word processors such as Word or Pages add formatting, so they cannot be used.
Use a text editor:

- **Visual Studio Code** (free, every system) is what we recommend. Chapter 1 shows how
  to add Zebra support, which colours your code and points at mistakes as you type.
- **Notepad** (Windows) or **TextEdit** (macOS, after choosing *Format → Make Plain Text*)
  will also do for a start.

To create your first file:

1. Open the editor and start a new file.
2. Type the two lines of the first program from chapter 1 (or any text for now).
3. Save it into your `zebra-practice` folder as `hello.zbr`.

> **Watch the file name.** Notepad likes to save as `hello.zbr.txt`. In the Save dialog,
> set **Save as type** to **All files** before you save. Back in the terminal, `ls`
> should show `hello.zbr` exactly.

## Indentation: how Zebra knows what belongs together

Zebra uses the **space at the start of a line** to group instructions. Look at this:

```zebra
# file: indent.zbr
# teaches: indentation groups lines under the line above them
# chapter: 00-Before-You-Start

def main()
    print("one")
    print("two")
```

The two `print` lines are **indented** (pushed right) under `def main()`, so they belong
to it, and running the file prints `one` and then `two`. Now suppose the second line had
lost its spaces:

```text
def main()
    print("one")
print("two")
```

`print("two")` is no longer inside `main`; it sits on its own at the top of the file.
Zebra refuses to compile this and names that line, because an instruction cannot stand
outside a function.

The rules:

- A line ending a "heading" (`def main()`, and later `if`, `for`, `while` and others) is
  followed by lines indented **one step** further. They are its **block**.
- One step is **four spaces** in this book. Use the same amount every time.
- The block ends at the first line that is indented less.
- Use spaces, not the Tab key, unless your editor turns Tab into spaces (VS Code does).

Most beginner mistakes in Zebra are indentation mistakes, and the compiler's message
always gives the line number, so look there first.

## Comments

A line, or the end of a line, starting with `#` is a **comment**: a note for people,
which the compiler skips. The book's examples start with comment lines like
`# file: hello.zbr`, which say what each example is for. You can type them or leave them
out.

## Words the book uses

| Word | Meaning |
|---|---|
| **value** | A piece of data: the number `42`, the text `"hello"`, the answer `true` |
| **variable** | A name for a value, so you can use it later: `var age = 42` |
| **type** | What kind of value something is: `int` (whole number), `float` (number with a decimal point), `str` (text), `bool` (`true` or `false`) |
| **string** | A piece of text, written in double quotes: `"hello"`. Its type is `str` |
| **function** | A named block of instructions you can run by name. `main` is the one Zebra runs first |
| **call** | Running a function: `print("hi")` calls `print` with the value `"hi"` |
| **statement** | One instruction, usually one line |
| **expression** | Anything that produces a value: `2 + 3`, `age`, `"a".upper()` |
| **compile** | Turn your `.zbr` file into a runnable program, checking it on the way |
| **error message** | The compiler's explanation of what is wrong, with a file name and line number |

You do not need to memorise these. Each is explained again where it first matters.

## Reading what Zebra prints

When you run a program, Zebra first prints a few lines about its own work, and then
your program's output:

```
compiling: hello.zbr
  parsing...
  parsed OK
  resolved OK
wrote ...\hello.zig
Hello, Zebra!
```

The first five lines are **progress**, not problems: Zebra read your file (`parsing`),
checked it (`resolved`), and wrote it out as Zig, the language it builds through. Only
the last line came from your program. (The progress lines go to the error stream, so
if you send a program's output to a file, only its own output ends up there.)

When something is wrong, the message says where:

```
hello.zbr:3:11: error: cannot concatenate 'str' and 'int'
```

Read it as **file**, **line 3**, **column 11**, then what went wrong. Go to that line in
your editor; the mistake is there or just before it. Chapter 1 walks through one.

## Ready

You can now open a terminal, go into a folder, save a plain-text file and run a command.
That is everything [01: Getting Started](01-Getting-Started.md) assumes. It installs
Zebra and runs your first program.

---

## Key Takeaways

- A program is plain text in a `.zbr` file; `zebra file.zbr` checks it, builds it and runs it
- A terminal runs commands in a current folder: `pwd`, `ls`, `cd`
- Use a text editor, not a word processor; check the file name ends in `.zbr`
- **Indentation groups lines**: four spaces under the line that opens the block
- Zebra's progress lines come first; your program's output comes after
- An error message names the file, line and column: look there
