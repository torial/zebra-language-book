"""
validate-examples.py --run: BUILD and RUN every example with a `main`, and check what
the book says it prints.

WHY (2026-12-22). The default check is `zebra -c`, the front end only. It cannot see a
program whose emitted Zig does not build, and it cannot see a wrong output claim: chapter 6
once promised `H` from `text[0].toString()` while the program printed `72`, and every run
of the -c check passed it. This mode builds each program with `zebra --emit-exe`, runs the
binary with stdin closed in a scratch directory, and compares its output with the book's
two kinds of claim:

  * an OUTPUT BLOCK -- a ```text block directly after the code, extracted by
    extract-examples.py as `<example>.expected`. Compared whole (stdout, or stdout then
    stderr for a program the book shows stopping with an error).
  * an INLINE CLAIM -- `print(x)   # 3`. The value is the comment up to " (", " --", " —"
    or a double space, and only a LITERAL counts: a number, true/false/nil, a quoted
    string, a [list]. Anything else (`# ✅ Both float`, `# Safe`) is counted as
    UNVERIFIABLE and never fails. A claimed value must equal some line the program
    printed. Order is not required: source order is not execution order once a print sits
    in a function defined above main.

THE GATE is a baseline, as for -c: validation-baseline-run.txt records, per example, how
it ended (exit 0 or not) and that its claims held. A later run fails when a baselined
example no longer builds, ends differently, or its claims stop holding. An example whose
claims do NOT hold today is never baselined: it is listed in the report as a finding, to
be fixed in the chapter, not locked in.

NOT RUN, with the reason printed every run: servers and network clients, GUI programs,
programs that read stdin or need arguments, programs that start other processes, and
programs that load a plugin library another example builds (`DynLib.open`).
Each would only spend the timeout, or act outside the scratch directory.

CONTROLS run first (validation-controls/): a right inline claim and a right output block
must pass, a wrong one of each must be caught. If any is misjudged, or fewer than
MIN_RAN programs ran, or no claim was parsed at all, the run REFUSES (exit 2): a checker
whose parser has collapsed reports "0 mismatches", which reads exactly like success.
"""

import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent
EXAMPLES = REPO / "examples"
CONTROLS = REPO / "validation-controls"
BASELINE = REPO / "validation-baseline-run.txt"
BUILD_LIMIT = 300
RUN_LIMIT = 20
MIN_RAN = 100

SKIPS = [
    (re.compile(r"\b(Ws|Tcp|Udp|Http)\.\w+|HttpRequest|\bserve\("), "network"),
    (re.compile(r"\bGui\b|def view\(|--gui-backend"), "GUI"),
    (re.compile(r"sys\.(readLine|readBytes|readStdin|readStdinAvailable|stdinClosed)\b"), "reads stdin"),
    (re.compile(r"sys\.args\(|Arg\.parse\("), "needs arguments"),
    (re.compile(r"sys\.(run|spawn\w*|shell|exec)\b|\bProcess\.|SysProcess"), "starts processes"),
    (re.compile(r"\bDynLib\.open\("), "loads a library built separately"),
]

LITERAL = re.compile(r'^(-?\d[\d_]*(\.\d+)?([eE][+-]?\d+)?|true|false|nil|"[^"]*"|\[.*\])$')
INLINE = re.compile(r'^\s*print\((?P<arg>.*)\)\s+#\s*(?P<c>.+?)\s*$')
CUT = re.compile(r'\s+\(|\s+--|\s+—|\s{2,}|\s+←')


def inline_claims(src):
    """(claims, maybes, unverifiable) from `print(...)  # value` comments.

    A CLAIM is a literal or a single token (`# 3`, `# true`, `# H`, `# olleh`), and a claim
    that does not hold is a finding. The first version took literals only, and the
    red-check against chapter 6's real wrong comment (`# H` where the program printed
    `72`) passed it as "unverifiable" -- a bare word is how the book states most string
    output. A MAYBE is several words (`# Name: Alice`, but also `# Safe to use`): checked,
    and listed for a reader when it is not a printed line, but never a failure, because
    prose and output look alike there. Approximations (`~0.785`, `3.14159...`), labels
    (`mean:`) and ✅ / ❌ notes are neither."""
    claims, maybes, unverifiable = [], [], 0
    for ln in src.split("\n"):
        m = INLINE.match(ln)
        if not m:
            continue
        c = m.group("c")
        c = re.sub(r'^(output|prints|->|=>)\s*:?\s*', '', c, flags=re.I)
        v = CUT.split(c, 1)[0].strip()
        whole = c.strip()   # `# |hello  |`: the spaces ARE the output, so the uncut form counts too
        # `print("Sum: ${s}")  # 100` states the VALUE, not the line: for a print whose
        # argument is a string, the value may stand as a whole token inside a printed line.
        labelled = m.group("arg").lstrip().startswith('"')
        if v.startswith('"') and v.endswith('"') and len(v) >= 2:
            claims.append((v[1:-1], whole, labelled))
        elif LITERAL.match(v) and not v.endswith(","):
            claims.append((v, whole, labelled))
        elif not v or v[0] in "~✅❌⚠✓✗" or "..." in v or "…" in v or v.endswith(":") \
                or not re.search(r"\w", v):
            unverifiable += 1
        elif " " not in v:
            claims.append((v, whole, labelled))
        else:
            maybes.append((v, whole, labelled))
    return claims, maybes, unverifiable


def skip_reason(src):
    for pat, why in SKIPS:
        if pat.search(src):
            return why
    return None


TID = re.compile(r"\bthread \d+ panic")


def norm(text):
    # A panic header carries the THREAD ID, which changes every run (and the book prints one
    # it happened to see): `thread 20484 panic:`. Normalised on both sides, as the language
    # repo's output_sweep does; nothing else in a line is touched.
    text = TID.sub("thread <TID> panic", text)
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def _exe(path):
    for p in (path, path.with_name(path.name + ".exe")):
        if p.exists():
            return p
    return None


def build(zebra, src_path, work):
    out = work / "prog"
    for attempt in (1, 2):
        try:
            r = subprocess.run([str(zebra), "--emit-exe=" + str(out), src_path.name],
                               cwd=src_path.parent, capture_output=True, text=True,
                               timeout=BUILD_LIMIT, encoding="utf-8", errors="replace")
        except subprocess.TimeoutExpired:
            if attempt == 2:
                return None, "build timeout (>" + str(BUILD_LIMIT) + "s, twice)"
            continue
        exe = _exe(out)
        if r.returncode == 0 and exe:
            return exe, ""
        text = (r.stderr or "") + (r.stdout or "")
        first = next((ln.strip() for ln in text.split("\n") if "error" in ln.lower()), "")
        return None, (first or ("build exit " + str(r.returncode)))[:300]
    return None, "unreachable"


def run(exe, work):
    for attempt in (1, 2):
        try:
            r = subprocess.run([str(exe)], cwd=work, stdin=subprocess.DEVNULL,
                               capture_output=True, timeout=RUN_LIMIT)
        except subprocess.TimeoutExpired:
            if attempt == 2:
                return None
            continue
        dec = lambda b: (b or b"").decode("utf-8", errors="replace")
        return r.returncode, dec(r.stdout), dec(r.stderr)
    return None


def _held(v, whole, labelled, got):
    if v in got or whole in got:
        return True
    if labelled:
        # A whole token: `25` is not in `Average: 25.0` (the `.` belongs to the number).
        tok = re.compile(r"(?<![\w.])" + re.escape(v) + r"(?![\w.])")
        return any(tok.search(ln) for ln in got)
    return False


def judge(src, expected, out, err):
    """-> (claims_status, problems, n_claims, n_unverifiable)."""
    problems = []
    claims, maybes, unver = inline_claims(src)
    got = set(norm(out)) | set(norm(err))
    for v, whole, labelled in claims:
        if not _held(v, whole, labelled, got):
            problems.append("inline claim `" + v + "` is not " +
                            ("in a line" if labelled else "a line") + " the program printed")
    unmatched = [v for v, whole, labelled in maybes if not _held(v, whole, labelled, got)]
    n = len(claims)
    if expected is not None:
        n += 1
        exp = norm(expected)
        if any(ln.strip() in ("...", "…") for ln in exp):
            unver += 1
            n -= 1
        elif exp != norm(out) and exp != norm(out) + norm(err) and exp != norm(err):
            problems.append("output block differs:\n        book: " +
                            " | ".join(exp)[:240] + "\n        got:  " +
                            " | ".join(norm(out) + norm(err))[:240])
    status = "none" if n == 0 else ("ok" if not problems else "MISMATCH")
    return status, problems, n, unver, unmatched


def check_one(zebra, path, scratch):
    """-> record dict."""
    src = path.read_text(encoding="utf-8", errors="replace")
    rec = {"skip": skip_reason(src)}
    if rec["skip"]:
        return rec
    work = scratch / (path.parent.name + "__" + path.stem)   # stems repeat across chapters
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    exe, why = build(zebra, path, work)
    if exe is None:
        rec["build"] = why
        return rec
    res = run(exe, work)
    if res is None:
        rec["timeout"] = True
        return rec
    rc, out, err = res
    exp_path = path.with_suffix(".expected")
    expected = exp_path.read_text(encoding="utf-8") if exp_path.exists() else None
    status, problems, n, unver, unmatched = judge(src, expected, out, err)
    if status == "MISMATCH":
        res2 = run(exe, work)   # a second run that differs means the program is nondeterministic
        if res2 is not None and (res2[1], res2[2]) != (out, err):
            status, problems = "NONDETERMINISTIC", ["output differs between two runs"]
    rec.update({"exit": "0" if rc == 0 else "nonzero", "rc": rc, "claims": status,
                "problems": problems, "n_claims": n, "unverifiable": unver,
                "maybe_unmatched": unmatched})
    return rec


def signature(rec):
    """The baseline line's outcome part, or None if this example must not be baselined."""
    if rec.get("skip") or "build" in rec or rec.get("timeout"):
        return None
    if rec["claims"] not in ("ok", "none"):
        return None
    return "exit=" + rec["exit"] + " claims=" + rec["claims"]


# Each control must be judged as its name says. wrong_inline is chapter 6's real wrong
# comment (`# H` from a program printing `72`); wrong_labelled is `# 25` beside a line
# printing `25.0`, which the whole-token rule must still catch.
CONTROL_WANT = {"right_inline": "ok", "right_block": "ok",
                "wrong_inline": "MISMATCH", "wrong_block": "MISMATCH",
                "wrong_labelled": "MISMATCH"}


def controls(zebra, scratch):
    """Each control must be judged as its name says, or the instrument cannot see."""
    bad = []
    for name, w in CONTROL_WANT.items():
        p = CONTROLS / (name + ".zbr")
        if not p.exists():
            bad.append(name + ": control file missing")
            continue
        rec = check_one(zebra, p, scratch / "controls")
        got = rec.get("claims") or ("build failed: " + rec.get("build", "?"))
        if got != w:
            bad.append(name + ": expected " + w + ", judged " + got)
    return bad


def load_baseline():
    if not BASELINE.exists():
        return None
    out = {}
    for ln in BASELINE.read_text(encoding="utf-8").split("\n"):
        if ln.strip() and not ln.startswith("#"):
            rel, _, sig = ln.partition("\t")
            out[rel] = sig
    return out


def main(zebra):
    update = "--update-baseline" in sys.argv
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1]
    scratch = Path(os.environ.get("BOOK_RUN_SCRATCH") or (REPO.parent / ".zebra-tmp" / "book-run"))
    if str(scratch.resolve()).startswith(str(REPO.resolve())):
        print("[REFUSED] the scratch directory is inside the book repo: " + str(scratch))
        return 2
    scratch.mkdir(parents=True, exist_ok=True)
    print("=" * 70)
    print("Zebra Programming Book - build and run the examples")
    print("=" * 70)
    print("compiler: " + str(zebra))
    print("scratch:  " + str(scratch))

    bad = controls(zebra, scratch)
    if bad:
        print("\n[REFUSED] the controls were misjudged, so no verdict can be given:")
        for b in bad:
            print("   " + b)
        return 2
    print("controls: " + str(len(CONTROL_WANT)) + "/" + str(len(CONTROL_WANT)) + " judged right (a right and a wrong claim of each kind)")

    examples = sorted(f for f in EXAMPLES.rglob("*.zbr")
                      if not f.stem.endswith("__asfragment")
                      and "def main(" in f.read_text(encoding="utf-8", errors="replace"))
    if only:
        examples = [f for f in examples if only in f.as_posix()]
    print("programs with a main: " + str(len(examples)) + "\n")

    recs = {}
    for i, f in enumerate(examples, 1):
        rel = f.relative_to(EXAMPLES).as_posix()
        recs[rel] = check_one(zebra, f, scratch)
        if i % 25 == 0 or i == len(examples):
            ran = sum(1 for r in recs.values() if "exit" in r)
            print("  [" + str(i) + "/" + str(len(examples)) + "] " + str(ran) + " ran")

    skipped = {}
    for r in recs.values():
        if r.get("skip"):
            skipped[r["skip"]] = skipped.get(r["skip"], 0) + 1
    ran = {k: r for k, r in recs.items() if "exit" in r}
    build_fail = {k: r["build"] for k, r in recs.items() if "build" in r}
    timeouts = sorted(k for k, r in recs.items() if r.get("timeout"))
    mismatch = {k: r for k, r in ran.items() if r["claims"] == "MISMATCH"}
    nondet = sorted(k for k, r in ran.items() if r["claims"] == "NONDETERMINISTIC")
    n_claims = sum(r["n_claims"] for r in ran.values())
    n_unver = sum(r["unverifiable"] for r in ran.values())
    held = sum(r["n_claims"] for r in ran.values() if r["claims"] == "ok")

    lines = ["ZEBRA PROGRAMMING BOOK - BUILD AND RUN REPORT", "=" * 70, "",
             "Generated: " + datetime.now().isoformat(), "Compiler:  " + str(zebra), "",
             "Programs with a main: " + str(len(examples)),
             "Not run:  " + str(sum(skipped.values())) + "  " +
             ", ".join(k + " " + str(v) for k, v in sorted(skipped.items())),
             "Ran:      " + str(len(ran)) + "  (exit 0: " +
             str(sum(1 for r in ran.values() if r["exit"] == "0")) + ")",
             "Build failed: " + str(len(build_fail)), "Timed out:    " + str(len(timeouts)),
             "Claims checked: " + str(n_claims) + "  unverifiable: " + str(n_unver),
             "Claims that do not hold (findings): " + str(len(mismatch)) + " example(s)",
             "Nondeterministic output: " + str(len(nondet)), ""]
    if mismatch:
        lines += ["CLAIMS THAT DO NOT HOLD", "-" * 70]
        for k in sorted(mismatch):
            lines.append("  " + k)
            for p in mismatch[k]["problems"]:
                lines.append("      " + p)
    maybe = {k: r["maybe_unmatched"] for k, r in ran.items() if r.get("maybe_unmatched")}
    if maybe:
        lines += ["", "SEVERAL-WORD COMMENTS THAT ARE NOT A PRINTED LINE (prose, or a wrong claim:",
                  "read them; they never fail the run)", "-" * 70]
        for k in sorted(maybe):
            lines.append("  " + k + ": " + " | ".join("`" + m + "`" for m in maybe[k]))
    if build_fail:
        lines += ["", "BUILD FAILURES", "-" * 70]
        for k in sorted(build_fail):
            lines += ["  " + k, "      " + build_fail[k]]
    if timeouts or nondet:
        lines += ["", "TIMED OUT / NONDETERMINISTIC", "-" * 70] + ["  " + k for k in timeouts + nondet]
    (REPO / "validation-report-run.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    (REPO / "validation-report-run.json").write_text(json.dumps(recs, indent=2, sort_keys=True),
                                                     encoding="utf-8", newline="\n")
    print("\n" + "\n".join(lines[6:15]))

    if not only:
        if len(ran) < MIN_RAN:
            print("\n[REFUSED] only " + str(len(ran)) + " programs ran (floor " + str(MIN_RAN) +
                  "): the build or run step has probably broken.")
            return 2
        if n_claims == 0:
            print("\n[REFUSED] no output claim was parsed in any program: the claim parser has collapsed.")
            return 2

    sigs = {k: signature(r) for k, r in recs.items()}
    if update:
        if only:
            print("[REFUSED] --update-baseline with --only would write a baseline of one slice.")
            return 2
        keep = sorted(k for k, s in sigs.items() if s)
        BASELINE.write_text(
            "# Examples that build and run, with how they end and whether the book's output claims\n"
            "# held. Regenerate with:  python validate-examples.py --run --update-baseline\n"
            "# Take it on Linux (CI, workflow_dispatch update_baseline): see validation-baseline.txt.\n"
            "# An example whose claims do not hold is NOT listed here: it is a finding in\n"
            "# validation-report-run.txt, to be fixed in its chapter.\n"
            + "".join(k + "\t" + sigs[k] + "\n" for k in keep), encoding="utf-8", newline="\n")
        print("\nbaseline updated: " + str(len(keep)) + " examples")
        return 0

    base = load_baseline()
    if base is None:
        print("\n[WARN] no " + BASELINE.name + " -- nothing to gate against. Take one with "
              "--run --update-baseline (on Linux).")
        return 0
    present = set(recs)
    gone = sorted(set(base) - present)
    if not only and base and len(gone) > max(25, len(base) // 4):
        print("\n[REFUSED] " + str(len(gone)) + " of " + str(len(base)) +
              " baselined examples no longer exist: the extraction has probably broken.")
        return 2
    regressed = []
    gained = []
    for k, want in base.items():
        if k not in present:
            continue
        r = recs[k]
        now = sigs[k]
        # An example that gained a claim that holds (same exit, `none` -> `ok`) is checked
        # MORE than its baseline says: a gain to lock in, not a regression. The reverse, a
        # claim lost, still fails -- that is coverage gone.
        if now is not None and want.endswith(" claims=none") and \
                now == want[:-len("none")] + "ok":
            gained.append(k)
            continue
        if now != want:
            why = (r.get("skip") and "now skipped (" + r["skip"] + ")") or r.get("build") or \
                  (r.get("timeout") and "timed out") or \
                  (r.get("claims") in ("MISMATCH", "NONDETERMINISTIC") and "; ".join(r["problems"])) or \
                  ("was " + want + ", now " + str(now))
            regressed.append((k, why))
    if gained:
        print("\n[GAINED] " + str(len(gained)) + " example(s) now carry output claims that hold "
              "(baselined as claims=none); re-take the baseline (--run --update-baseline, on "
              "Linux) to lock them in:")
        for k in gained[:25]:
            print("   " + k)
    if regressed:
        print("\n[FAIL] " + str(len(regressed)) + " example(s) that used to run as the book says no longer do:")
        for k, why in regressed[:25]:
            print("   " + k + "\n       " + why[:300])
        return 1
    print("\n[OK] no regressions vs the run baseline (" + str(len(base)) + " examples)." +
          ("" if not mismatch else "  " + str(len(mismatch)) +
           " example(s) with claims that do not hold are listed in validation-report-run.txt."))
    return 0
