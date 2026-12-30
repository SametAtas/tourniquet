"""Count the failed builds for which the report contains the reason.

    python3 judge.py [--lines 20] [--half held-out|tuning] [--good 3] [--misses]

The reason of a failure is taken from the build's junit files, if the same words are also in the log: lines like `node_test.go:41: ...`, `panic: ...` and `Error: ...`, or else the first line of the message.
A failure counts as explained when one of those lines is among the lines shown. A build counts when all of its
failures are explained. The last lines of the log, and its first and last lines with a word like error in them,
are counted in the same way.
"""
import argparse
import glob
import multiprocessing
import re
import statistics
import subprocess
import xml.etree.ElementTree

COLOUR = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\([A-Z0-9]|\x1b.")
REASON = re.compile(r"^\w+_test\.go:\d+: |^panic: |^Error:|^fatal error")
TROUBLE = re.compile(r"(?i)error|fail|panic|fatal|exception")


def lines(path):
    text = COLOUR.sub("", open(path, errors="replace", newline="").read())
    return [line.removesuffix("\r").rsplit("\r", 1)[-1] for line in text.split("\n")]


def failures(folder, log):
    """The reason of every failed test in the junit files, if the log has the same words."""
    standing = {line.strip() for line in log}
    for path in glob.glob(folder + "/junit*.xml"):
        try:
            root = xml.etree.ElementTree.parse(path).getroot()
        except xml.etree.ElementTree.ParseError:
            continue
        for case in root.iter("testcase"):
            failure = case.find("failure")
            failure = case.find("error") if failure is None else failure
            if failure is None or case.get("name") in ("TestMain", "Test"):
                continue
            message = COLOUR.sub("", (failure.get("message") or "") + "\n" + (failure.text or ""))
            said = [line.strip() for line in message.split("\n") if line.strip()]
            why = [line for line in said if REASON.search(line) and line in standing]
            if not why and said and said[0] != "Failed":
                why = [line.strip() for line in log if said[0][:120] in line][:50]
            if why:
                yield why


def judge(job):
    folder, room, good = job
    log = lines(folder + "/bad.log")
    reasons = list(failures(folder, log))
    if not reasons:
        return None
    goods = sorted(glob.glob(folder + "/good?.log"))[:good]
    report = subprocess.run(
        ["tourniquet", "-n", str(room), *(goods or ["/dev/null"]), folder + "/bad.log"],
        capture_output=True, text=True, errors="replace",
    ).stdout.split("\n\n")
    part = report[1] if len(report) > 1 and report[1].startswith("new") else ""
    numbers = [int(n.replace(",", "")) for n in re.findall(r"^ +([\d,]+)  ", part, re.M)]
    trouble = [line for line in log if TROUBLE.search(line)]
    views = {
        "tourniquet": [log[n - 1] for n in numbers if n <= len(log)],
        "the last lines": [line for line in log if line.strip()][-room:],
        "the first lines with an error word": trouble[:room],
        "the last lines with an error word": trouble[-room:],
    }
    shown = {name: [any(w in line for w in why for line in view) for why in reasons] for name, view in views.items()}
    return folder, len(log), shown


if __name__ == "__main__":
    options = argparse.ArgumentParser()
    options.add_argument("--lines", type=int, default=20)
    options.add_argument("--half", default="held-out")
    options.add_argument("--good", type=int, default=3)
    options.add_argument("--misses", action="store_true")
    options = options.parse_args()
    builds = [b.split() for b in open("builds.txt")]
    jobs = [(f"runs/{job}/{run}", options.lines, options.good) for half, job, run in builds if half == options.half]
    with multiprocessing.Pool() as pool:
        judged = [j for j in pool.map(judge, jobs, chunksize=1) if j]
    total = sum(len(shown["tourniquet"]) for _, _, shown in judged)
    print(f"{len(jobs)} failed builds, {len(judged)} with a reason on record, {total} failures")
    print(f"the log of the middle one has {statistics.median(n for _, n, _ in judged):,.0f} lines")
    for view in judged[0][2]:
        builds = sum(all(shown[view]) for _, _, shown in judged)
        print(f"{view}: {builds} of {len(judged)} builds explained, {sum(sum(s[view]) for _, _, s in judged)} of {total} failures")
    if options.misses:
        for folder, size, shown in judged:
            if not all(shown["tourniquet"]):
                print(f"missed {shown['tourniquet'].count(False)} of {len(shown['tourniquet'])} in {folder}, {size:,} lines")
