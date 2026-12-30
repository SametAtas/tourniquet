#!/bin/sh
# A short test of the built program. The release workflow runs it on every system.
set -eu
t="${1:-tourniquet}"
TOURNIQUET_HOME="$(mktemp -d)"; export TOURNIQUET_HOME
cd "$(mktemp -d)"

cat > shop.sh <<'S'
for i in $(seq 1 300); do echo "ok $i adds up in $i ms"; done
[ -f broken ] && echo "TypeError: basket is undefined" && exit 4
echo "all is well"
S

$t sh shop.sh | grep -q "Saved as the first good run"
$t sh shop.sh | grep -q "nothing unusual"
touch broken
code=0; $t sh shop.sh > out || code=$?
[ "$code" = 4 ]
grep -q "301  TypeError: basket is undefined" out
grep -q "1 line is new against 2 good runs" out
[ -z "$(find "$TOURNIQUET_HOME" -type f ! -perm 600)" ]   # only this user can read the saved output
code=0; $t no-such-command 2> err || code=$?
[ "$code" = 127 ]
printf 'a 1\nb 2\nboom\na 3\n' > bad.log; printf 'a 1\nb 2\n' > good.log
$t good.log bad.log | grep -q "boom"
[ "$(printf 'a 1\na 2\nb\n' | $t --counts -)" = "$(printf '      1 b\n      2 a #')" ]
echo '{"tool_name":"Bash","tool_input":{"command":"npm test 2>&1 | tail -20"}}' | $t hook | grep -q '"command":"tourniquet npm test"'
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | $t mcp | grep -q find_incidents
echo "works on $(uname -sm)"
