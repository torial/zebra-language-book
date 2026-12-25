"""install.py PICKS.txt -- put the chosen renders into the book.

PICKS.txt: one `slug seed` per line. Each pick is cut out (cutout.py), scaled to 360 px tall,
saved as book/img/zebra-<slug>.png with the DPI that prints it within 1.5 x 1.9 in, and
inserted on the line after its chapter's title (skipped if the chapter already has one)."""
import io, os, subprocess, sys
from PIL import Image

BOOK = "C:/Projects/zebra-language-book/book"
D = "C:/Projects/.zebra-tmp/zz_mascots"
CHAPTER = {
 "before-start": "Part-1-Foundations/00-Before-You-Start.md",
 "production": "Part-5-Ecosystem/22d-Production-Limits.md",
 "values-types": "Part-1-Foundations/02-Values-and-Types.md",
 "collections": "Part-1-Foundations/03-Collections.md",
 "functions": "Part-1-Foundations/04-Functions-and-Scope.md",
 "control-flow": "Part-1-Foundations/05-Control-Flow.md",
 "strings": "Part-1-Foundations/06-Strings-and-Unicode.md",
 "classes": "Part-2-Objects-and-Interfaces/07-Classes-and-Instances.md",
 "structs": "Part-2-Objects-and-Interfaces/07b-Structs-Unions-and-Value-Types.md",
 "interfaces": "Part-2-Objects-and-Interfaces/08-Interfaces-and-Protocols.md",
 "mixins": "Part-2-Objects-and-Interfaces/09-Composition-and-Mixins.md",
 "properties": "Part-2-Objects-and-Interfaces/10-Properties-and-Computed-Values.md",
 "modules": "Part-2-Objects-and-Interfaces/10b-Modules-Namespaces-and-Visibility.md",
 "nil-safety": "Part-3-Advanced-Features/11-Nil-Tracking-and-Safety.md",
 "errors": "Part-3-Advanced-Features/12-Error-Handling-with-Results.md",
 "generics": "Part-3-Advanced-Features/13-Generics-and-Type-Constraints.md",
 "memory": "Part-3-Advanced-Features/14b-Memory-Management-and-Lifetimes.md",
 "concurrency": "Part-3-Advanced-Features/14c-Concurrency-Channels-and-Threads.md",
 "pipelines": "Part-3-Advanced-Features/15-Pipelines-and-Function-Composition.md",
 "cli-tool": "Part-4-Practical-Projects/16-Project-1-CLI-Tool.md",
 "http-data": "Part-4-Practical-Projects/17-18_Projects-2-3.md",
 "gui": "Part-4-Practical-Projects/18b-GUI-Applications.md",
 "stdlib-tour": "Part-5-Ecosystem/19-Standard-Library-Tour.md",
 "file-io": "Part-5-Ecosystem/20-File-IO-and-System-Access.md",
 "regex": "Part-5-Ecosystem/21-Regular-Expressions.md",
 "where-next": "Part-5-Ecosystem/19-22_Final-Chapters.md",
 "grammar": "Part-5-Ecosystem/Appendix-A-Grammar.md",
 "stdlib-ref": "Part-5-Ecosystem/Appendix-B-Stdlib.md",
 "attributes": "Part-5-Ecosystem/Appendix-D-Attributes.md",
 "command-line": "Part-5-Ecosystem/Appendix-E-Command-Line.md",
}

picks = [l.split() for l in open(sys.argv[1]) if l.strip() and not l.startswith("#")]
for slug, seed in picks:
    ch = os.path.join(BOOK, CHAPTER[slug])
    raw = f"{D}/raw/{slug}_{seed}.png"
    cut = f"{D}/cut/{slug}_{seed}.png"
    r = subprocess.run([sys.executable, f"{D}/cutout.py", raw, cut], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout.strip()); sys.exit(2)
    im = Image.open(cut)
    h = 360
    w = round(im.width * h / im.height)
    im = im.resize((w, h), Image.LANCZOS)
    dpi = max(w / 1.5, h / 1.9)
    png = f"{BOOK}/img/zebra-{slug}.png"
    # 128-colour palette keeps the soft transparent edge at a fifth of the size (BUILD.md).
    im = im.quantize(colors=128, method=Image.Quantize.FASTOCTREE)
    im.save(png, optimize=True, dpi=(dpi, dpi))
    s = io.open(ch, encoding="utf-8", newline="").read()
    if "img/zebra-" in s:
        print(f"{slug}: {CHAPTER[slug]} already has a mascot; image written, not inserted")
        continue
    first, rest = s.split("\n", 1)
    assert first.startswith("# "), ch
    rel = ("../img/" if "/" in CHAPTER[slug] else "img/") + f"zebra-{slug}.png"
    io.open(ch, "w", encoding="utf-8", newline="\n").write(first + "\n\n![](" + rel + ")\n" + rest)
    print(f"{slug}: {os.path.getsize(png)//1024} KB -> {CHAPTER[slug]}")
