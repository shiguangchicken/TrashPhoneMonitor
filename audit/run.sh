#!/usr/bin/env bash
# Run from repo root after rebuilding Android and PlatformIO as in audit/README.md.
set -euo pipefail
export XDG_CACHE_HOME="$PWD/.cache"
mkdir -p .cache/audit audit/results
if [[ -x .cache/audit/spice/usr/bin/ngspice ]]; then
    export NGSPICE="${NGSPICE:-$PWD/.cache/audit/spice/usr/bin/ngspice}"
fi
sha256sum -c --quiet output/SHA256SUMS
python3 audit/artifacts.py | tee audit/results/artifacts.txt
.venv/bin/python audit/mechanics.py
python3 audit/power.py
python3 audit/loads.py
g++ -std=c++11 -Wall -Wextra -Werror firmware/test/check.cpp -o .cache/audit/motion
.cache/audit/motion
g++ -std=c++11 -O2 -Wall -Wextra -Werror -Iaudit/stubs audit/controller.cpp -o .cache/audit/controller
.cache/audit/controller | tee audit/results/controller.txt
