#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
t=$(mktemp -d)
g++ -std=c++11 -Wall -Wextra -Werror -O2 firmware/test/check.cpp -o "$t/run"
"$t/run"
