#!/usr/bin/env python3
"""
check-cli-appendix.py -- Appendix E must list exactly the commands and flags the compiler has.

Appendix E (book/Part-5-Ecosystem/Appendix-E-Command-Line.md) is a reference for every
`zebra` command and flag. Written by hand, a reference drifts: when the appendix was written
(2026-12-22), chapter 22b's flag table, the book's only flag list, was missing 9 of the 38 flags
0.9.1's `--help` prints. So this reads `zebra --help` from the compiler the book's CI installs
(the latest release) and checks both directions:

  * every flag (`--name`, and `-c`) and every command word (`zebra NAME`) in the help
    appears in the appendix -- nothing the compiler has is missing from the reference;
  * every flag the appendix names outside its "Retired flags" section is in the help --
    nothing is listed that the compiler no longer has.

Exit 0 when they agree, 1 when they do not (naming each difference), 2 when the instrument
cannot be trusted: the help yielded too few flags or commands to be a real parse, or the
self-test on synthetic input misjudged a case.

    python3 check-cli-appendix.py          # uses $ZEBRA, then PATH, then ../zebra-language
"""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
APPENDIX = REPO / "book" / "Part-5-Ecosystem" / "Appendix-E-Command-Line.md"
MIN_FLAGS, MIN_COMMANDS = 25, 8

FLAG = re.compile(r"(?<![\w-])(--[a-z][a-z0-9-]*[a-z0-9]|-c\b)")
COMMAND = re.compile(r"^\s+zebra ([a-z][a-z-]*[a-z])\b", re.M)


# `--help` prints the list, so it is the one flag the list does not name: the appendix may
# name it, and is not required to.
ALLOWED = {"--help"}


def help_items(text):
    return set(FLAG.findall(text)), set(COMMAND.findall(text))


def appendix_items(text):
    live = text.split("## Retired flags")[0]
    flags = set(FLAG.findall(live))
    commands = set(re.findall(r"`zebra ([a-z][a-z-]*[a-z])\b", live))
    return flags, commands


def compare(help_text, appendix_text):
    hf, hc = help_items(help_text)
    af, ac = appendix_items(appendix_text)
    problems = []
    for f in sorted(hf - af):
        problems.append("in `zebra --help`, missing from the appendix: " + f)
    for c in sorted(hc - ac):
        problems.append("in `zebra --help`, missing from the appendix: zebra " + c)
    for f in sorted(af - hf - ALLOWED):
        problems.append("in the appendix, not in `zebra --help` (removed? move it to Retired): " + f)
    return problems, len(hf), len(hc)


def selftest():
    """Both directions on synthetic input; a misjudged case means the checker cannot see."""
    help_t = "usage:\n  zebra build --list-targets\n  zebra -c <f>\n  zebra --turbo <f>\n"
    good = "`zebra build` `--list-targets` `-c` `--turbo`\n## Retired flags\n`--old`"
    missing = "`zebra build` `--list-targets` `-c`"
    extra = good.replace("## Retired", "`--gone`\n## Retired")
    cases = [(good, 0), (missing, 1), (extra, 1)]
    return [i for i, (a, want) in enumerate(cases) if len(compare(help_t, a)[0]) != want]


def find_compiler():
    env = os.environ.get("ZEBRA")
    if env and Path(env).exists():
        return env
    found = shutil.which("zebra") or shutil.which("zebra.exe")
    if found:
        return found
    sib = REPO.parent / "zebra-language" / "zig-out" / "bin" / "zebra.exe"
    if sib.exists():
        return str(sib)
    raise SystemExit("check-cli-appendix: cannot find the compiler (set $ZEBRA or put zebra on PATH)")


def main():
    bad = selftest()
    if bad:
        print("[REFUSED] the self-test misjudged case(s) " + str(bad) + ": the checker cannot see.")
        return 2
    zebra = find_compiler()
    r = subprocess.run([zebra, "--help"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    help_text = (r.stdout or "") + (r.stderr or "")
    ver = subprocess.run([zebra, "--version"], capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout.strip()
    problems, nf, nc = compare(help_text, APPENDIX.read_text(encoding="utf-8"))
    print("compiler: " + zebra + " (" + ver + ")")
    print("help: " + str(nf) + " flags, " + str(nc) + " commands")
    if nf < MIN_FLAGS or nc < MIN_COMMANDS:
        print("[REFUSED] too few flags or commands parsed from `zebra --help` (floors " +
              str(MIN_FLAGS) + ", " + str(MIN_COMMANDS) + "): the parse has broken.")
        return 2
    if problems:
        print("[FAIL] Appendix E and `zebra --help` disagree:")
        for p in problems:
            print("   " + p)
        return 1
    print("[OK] Appendix E lists every command and flag in `zebra --help`, and nothing else.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
