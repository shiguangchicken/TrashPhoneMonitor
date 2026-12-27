#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
t=$(mktemp -d)
g++ -std=c++11 -Wall -Wextra -Werror -O2 firmware/test/check.cpp -o "$t/run"
"$t/run"
javac -d "$t" android/app/src/camera/java/cn/tpm/Gesture.java qa/GestureTest.java
java -ea -cp "$t" cn.tpm.GestureTest
