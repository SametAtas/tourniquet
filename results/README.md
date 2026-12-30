# Results

| folder | test |
|---|---|
| [`kubernetes/`](kubernetes) | failed builds from the public Kubernetes build logs |
| [`changes/`](changes) | 40 random one-line changes to git, Redis, Django and the Go standard library |
| [`git/`](git) | the full test suite of git with one `!` removed |
| [`servers/`](servers) | nginx and PostgreSQL servers that were made to fail |
| [`speed/`](speed) | a log of 31 million lines |

## Kubernetes

The test uses 202 failed builds and the three good runs before each. They were split into two halves by the name of the job. The ranking was developed on one half and measured on the other. A build is counted if its result files contain a reason that is also in its log. The measured half has 93 such builds.

Builds explained, by the number of lines shown:

| lines shown | `tourniquet` | last lines | first lines with an error word | last lines with an error word |
|---|---|---|---|---|
| 10 | 87 of 93 | 2 | 5 | 48 |
| 20 | 90 of 93 | 25 | 29 | 74 |
| 30 | 90 of 93 | 29 | 56 | 83 |

With one good run it also explains 90 of 93, and without a good run 86.

These three builds were not explained with 20 lines:

- `ci-containerd-node-arm64-e2e-serial-ec2`, 68,134 lines: 4 of its 9 failures were shown.
- `ci-kubernetes-e2e-capz-master-windows-1-35`, 11,217 lines: 2 of its 5 failures were shown.
- `ci-kubernetes-cmd-1-36`, 17,035 lines: its only failure was not shown.

On the half that was used for development it explains 76 of 84 builds. The last 20 lines explain 16, and the last 20 lines with an error word 58.

[`kubernetes/results.md`](kubernetes/results.md) lists every build. `fetch.py` downloads the logs and `judge.py` repeats the count.

## Changes

[`changes/results.md`](changes/results.md) lists all 40 changes. `run.py` repeats the test.

## git

[`git/report.txt`](git/report.txt) is the report in the main README as text, and [`git/run.sh`](git/run.sh) repeats the test. git 2.43.0 has 999 test files with 28,726 tests. It was built without curl, OpenSSL, Perl and Python, so the tests that need them were skipped.

Nine tests failed, and the report names six of them. The other three failed for the same reason. Their lines are similar to the ones shown, so they were ranked lower.

## Servers

[`servers/results.md`](servers/results.md) lists 87 failures and 18 healthy runs. 85 failures were reported, each at the top of the report. The two that were missed are killed nginx workers. There was no false alarm in the healthy runs.

This part of the program was developed on earlier recordings of the same two servers with the same kinds of failure. The results on other systems are probably lower.

## Speed

The log is 2,277,205,372 bytes of nginx debug output with 31,218,175 lines. The machine has 4 cores, and the file was in memory.

| | seconds |
|---|---|
| `tourniquet debug.log`, median of 10 runs | 0.73 |
| `tourniquet --counts debug.log`, median of 5 runs | 0.73 |
| `sed \| sort \| uniq -c \| sort -n`, median of 3 runs | 76.4 |
| `sed` and `awk` on four cores | 17.9 |

All of them give the same counts. The times vary between runs: in a second test on the same machine, the median of 10 runs of `tourniquet debug.log` was 0.88 seconds. [`speed/race.sh`](speed/race.sh) repeats the test.
