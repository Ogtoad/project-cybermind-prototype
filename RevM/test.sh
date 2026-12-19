#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
mkdir -p build
python3 firmware/update.py
bash build/K/tests/run.sh
if [[ -n ${T4:-} ]];then
 for r in 2000 4000 8000;do RATE=$r bash build/K/firmware/build.sh;done
fi
