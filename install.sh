#!/bin/sh
# Installs tourniquet: one file in ~/.local/bin (or $TOURNIQUET_BIN).
set -eu

repo="SametAtas/tourniquet"
dir="${TOURNIQUET_BIN:-$HOME/.local/bin}"

case "$(uname -s)" in
  Darwin) os=macos ;;
  Linux) os=linux ;;
  *) echo "tourniquet has no build for $(uname -s) yet. On Windows, try it in WSL." >&2; exit 1 ;;
esac
case "$(uname -m)" in
  arm64 | aarch64) cpu=arm64 ;;
  x86_64 | amd64) cpu=x64 ;;
  *) echo "tourniquet has no build for $(uname -m) yet" >&2; exit 1 ;;
esac

# other tools have the same name, so never overwrite one of them
if [ -e "$dir/tourniquet" ] && ! grep -aq "tourniquet memory 1" "$dir/tourniquet"; then
  echo "$dir/tourniquet is another tool, so nothing was installed" >&2
  echo "set TOURNIQUET_BIN=/another/folder to install it elsewhere" >&2
  exit 1
fi

name="tourniquet-$os-$cpu"
from="${TOURNIQUET_FROM:-https://github.com/$repo/releases/latest/download}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo "getting $name"
curl -fsSL "$from/$name" -o "$tmp/$name"
curl -fsSL "$from/SHA256SUMS" -o "$tmp/SHA256SUMS"
want="$(grep " $name\$" "$tmp/SHA256SUMS" | cut -d ' ' -f 1)"
if command -v sha256sum >/dev/null 2>&1; then
  got="$(sha256sum "$tmp/$name" | cut -d ' ' -f 1)"
else
  got="$(shasum -a 256 "$tmp/$name" | cut -d ' ' -f 1)"
fi
if [ -z "$want" ] || [ "$want" != "$got" ]; then
  echo "the download doesn't match its checksum, so nothing was installed" >&2
  exit 1
fi

mkdir -p "$dir"
chmod 755 "$tmp/$name"
mv "$tmp/$name" "$dir/tourniquet"
echo "installed $dir/tourniquet"
first="$(command -v tourniquet || true)"
if [ -n "$first" ] && [ "$first" != "$dir/tourniquet" ]; then
  echo "note: \`tourniquet\` still runs $first, because that folder is earlier in your PATH"
  exit 0
fi
case ":$PATH:" in
  *":$dir:"*) echo "try it: tourniquet npm test" ;;
  *) echo "add $dir to your PATH, then try: tourniquet npm test" ;;
esac
