"""Make one small change to a well-known program, run its own tests, and check whether the report names a failed test.

    python3 run.py git|redis|django|go FOLDER COUNT SEED

FOLDER holds the unpacked sources. Every change replaces one thing in a file picked at random, for example `==` by
`!=` or `&&` by `||`, and is undone afterwards. Changes that no test notices are not counted. A run counts as named if one
of the lines shown names a failed test, and as explained if one of them is the reason that the test tool printed.
"""
import glob
import json
import os
import random
import re
import subprocess
import sys

PROJECTS = {
    "git": {
        "files": ["config.c", "branch.c", "builtin/branch.c", "diff.c", "builtin/stash.c", "builtin/commit.c", "ref-filter.c"],
        "build": "make -j4 NO_CURL=1 NO_OPENSSL=1 NO_EXPAT=1 NO_GETTEXT=1 NO_PERL=1 NO_PYTHON=1 NO_TCLTK=1 CFLAGS=-O1",
        "test": "for t in t0012-help t1300-config t3200-branch t3903-stash t4013-diff-various t7502-commit-porcelain; do ./$t.sh -v || r=1; done; exit ${r:-0}",
        "at": "t",
        "name": r"^not ok (\d+ - .*)",
        "why": None,
    },
    "redis": {
        "files": ["src/t_list.c", "src/t_hash.c", "src/t_zset.c", "src/listpack.c", "src/quicklist.c", "src/expire.c", "src/t_string.c"],
        "build": "make -j4 MALLOC=libc",
        "test": "./runtest --clients 2 --single unit/type/list --single unit/type/hash --single unit/expire --single unit/type/zset",
        "at": ".",
        "name": r"^\[(?:err|exception)\]: (.*)",
        "why": r"^(Expected .*|\[exception\].*|.*crashed.*|.*assertion.*)",
    },
    "django": {
        "files": ["django/utils/*.py", "django/forms/*.py", "django/template/*.py", "django/db/models/sql/*.py"],
        "build": None,
        "test": "PYTHONPATH=.. python3 runtests.py -v 2 --parallel 1 utils_tests forms_tests queries template_tests",
        "at": "tests",
        "name": r"^(?:FAIL|ERROR): (\S+ \(\S+\))",
        "why": r"^(\w[\w.]*(?:Error|Exception|Warning)\b.*)",
    },
    "go": {
        "files": [f"src/{p}/*.go" for p in ("strings", "strconv", "sort", "text/template", "net/url", "encoding/json", "bytes")],
        "build": None,
        "test": "../bin/go test -v strings strconv sort text/template net/url encoding/json bytes",
        "at": "src",
        "name": r"^\s*--- FAIL: (\S+)",
        "why": r"^\s+(\w+_test\.go:\d+: .*)|^(panic: .*)",
    },
}
SWAPS = [
    (r" == ", " != "), (r" != ", " == "), (r" < ", " <= "), (r" > ", " >= "), (r" <= ", " < "), (r" >= ", " > "),
    (r" \+ 1\b", " + 2"), (r" - 1\b", " - 2"), (r" \+ 1\b", ""), (r" and ", " or "), (r" or ", " and "),
    (r" && ", " || "), (r" \|\| ", " && "), (r"\bTrue\b", "False"), (r"\bFalse\b", "True"), (r"\bif not ", "if "),
    (r"if \(!", "if ("), (r"\breturn 1;", "return 0;"), (r"\breturn 0;", "return 1;"),
]


def found(pattern, log):
    matches = (re.match(pattern, line) for line in log) if pattern else ()
    return {next(g for g in m.groups() if g) for m in matches if m}


def main():
    name, folder, count, seed = sys.argv[1], os.path.abspath(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    project, choose = PROJECTS[name], random.Random(seed)
    memory = f"/tmp/tourniquet-changes-{name}-{seed}"
    os.environ.update(TOURNIQUET_HOME=memory, NO_COLOR="1")

    def build():
        return not project["build"] or subprocess.run(project["build"], shell=True, cwd=folder, capture_output=True).returncode == 0

    def test(*options):
        run = subprocess.run(["tourniquet", *options, "sh", "-c", project["test"]], cwd=f"{folder}/{project['at']}",
                             capture_output=True, text=True, errors="replace", timeout=300)
        log = open(glob.glob(memory + "/*/*/last.log")[0], errors="replace", newline="").read().split("\n")
        return run.returncode, run.stdout + run.stderr, log

    build()
    test("--good")
    _, _, good = test("--good")
    before, known = found(project["name"], good), set(good)
    files = [f for pattern in project["files"] for f in glob.glob(f"{folder}/{pattern}") if not f.endswith("_test.go")]
    done = []
    while len(done) < count:
        path = choose.choice(files)
        source = open(path, errors="surrogateescape").read()
        rows = source.split("\n")
        spots = [(i, a, b) for i, row in enumerate(rows) for a, b in SWAPS
                 if re.search(a, row) and not row.lstrip().startswith(("#", "//", "*", "/*"))]
        if not spots:
            continue
        i, a, b = choose.choice(spots)
        changed = rows[:i] + [re.sub(a, b, rows[i], count=1)] + rows[i + 1:]
        with open(path, "w", errors="surrogateescape") as out:
            out.write("\n".join(changed))
        try:
            if not build():
                continue
            code, report, log = test()
        except subprocess.TimeoutExpired:
            continue
        finally:
            with open(path, "w", errors="surrogateescape") as out:
                out.write(source)
        failed = found(project["name"], log) - before
        if code == 0 or not failed:
            continue
        shown = [log[int(n.replace(",", "")) - 1] for n in re.findall(r"^ +([\d,]+)  ", report.split("\n\n", 1)[1], re.M)]
        reasons = found(project["why"], [line for line in log if line not in known])
        row = {
            "file": os.path.relpath(path, folder), "line": i + 1, "was": rows[i].strip(), "now": changed[i].strip(),
            "log": len(log), "shown": len(shown), "failed": len(failed),
            "named": len(found(project["name"], shown) - before),
            "reasons": len(reasons), "explained": len(found(project["why"], shown) & reasons),
        }
        done.append(row)
        print(json.dumps(row), flush=True)
    build()


if __name__ == "__main__":
    main()
