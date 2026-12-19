#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -B tests/pins.py
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for rate in 2000 4000 8000;do
 for mode in 0 1 2;do
  g++ -std=c++17 -Wall -Wextra -Werror -O2 -Itests/mock -DMODE=$mode -DRATE=$rate tests/mock.cpp -o "$tmp/mock"
  "$tmp/mock" 0 > "$tmp/data"
  for i in {1..9};do "$tmp/mock" $i >/dev/null;done
  python3 -B tests/test.py "$tmp/data" $rate $mode
 done
done
python3 -B tests/transport.py
