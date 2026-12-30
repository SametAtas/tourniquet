#!/bin/bash
# Times tourniquet and two shell pipelines on the same file and compares their counts. The file is read into memory first.
# usage: race.sh LOG RUNS_SHELL RUNS_TOURNIQUET
LOG=$1; export LC_ALL=C TIMEFORMAT='%R'
cat "$LOG" > /dev/null
one_liner() { sed -E 's/[A-Za-z0-9_]*[0-9][A-Za-z0-9_]*/#/g; s|#([.:/,-]#)+|#|g' "$LOG" | sort | uniq -c | sort -n; }
four_cores() {  # the same rule on four cores, counting with awk instead of sorting
  for c in 1 2 3 4; do split -n l/$c/4 "$LOG" | sed -E 's/[A-Za-z0-9_]*[0-9][A-Za-z0-9_]*/#/g; s|#([.:/,-]#)+|#|g' |
    awk '{c[$0]++} END{for(k in c) print c[k], k}' > /tmp/four.$c & done; wait
  cat /tmp/four.[1-4] | awk '{n=$1; sub(/^[0-9]+ /,""); c[$0]+=n} END{for(k in c) printf "%7d %s\n", c[k], k}' | sort -n; rm -f /tmp/four.[1-4]; }
for i in $(seq $3); do echo "tourniquet $( { time tourniquet --counts "$LOG" > /tmp/r.tq; } 2>&1 )"; done
for i in $(seq $3); do echo "tourniquet_report $( { time tourniquet "$LOG" > /tmp/r.rep; } 2>&1 )"; done
for i in $(seq $3); do echo "tourniquet_one_thread $( { time BLOOD_THREADS=1 tourniquet --counts "$LOG" > /tmp/r.tq1; } 2>&1 )"; done
echo "shell_four_cores $( { time four_cores > /tmp/r.four; } 2>&1 )"
for i in $(seq $2); do echo "shell_one_liner $( { time one_liner > /tmp/r.sh; } 2>&1 )"; done
cmp /tmp/r.tq /tmp/r.sh && cmp /tmp/r.tq /tmp/r.tq1 && cmp /tmp/r.tq /tmp/r.four && echo "all outputs identical, $(wc -l < /tmp/r.sh) kinds, sha256 $(sha256sum < /tmp/r.sh | cut -c1-16)"
