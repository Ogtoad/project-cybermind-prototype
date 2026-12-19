#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
mkdir -p build results
python3 firmware/update.py
for hz in 2000 4000 8000;do
 g++ -O2 -Wall -Wextra -Werror -std=c++17 -Ibuild/mock -Ibuild/K/firmware -DMODE=2 -DRATE=$hz firmware/inject.cpp -o build/inject-$hz
done
python3 bench.py
bash build/K/tests/run.sh
if [[ -n ${T4:-} ]]; then
 for hz in 2000 4000 8000;do RATE=$hz bash build/K/firmware/build.sh;done
fi
