#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PLATFORMIO_CORE_DIR="${PLATFORMIO_CORE_DIR:-$PWD/../.cache/platformio}"
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/Sdk}"
p="$PLATFORMIO_CORE_DIR/packages"
py="${PIO_PYTHON:-$PWD/../.cache/pio/bin/python}"
mkdir -p release/images
for role in base head; do
  b="firmware/.pio/build/$role"
  "$py" "$p/tool-esptoolpy/esptool.py" --chip esp32 merge_bin -o "release/images/$role-factory-0x0.bin" 0x1000 "$b/bootloader.bin" 0x8000 "$b/partitions.bin" 0xe000 "$p/framework-arduinoespressif32/tools/partitions/boot_app0.bin" 0x10000 "$b/firmware.bin"
  "$py" "$p/tool-esptoolpy/esptool.py" --chip esp32 image_info "$b/firmware.bin" | tail -3
  cmp -i 65536:0 "release/images/$role-factory-0x0.bin" "$b/firmware.bin"
done
for role in camera viewer; do
 cp "android/app/build/outputs/apk/$role/debug/app-$role-debug.apk" "release/images/A2-$role-debug.apk"
 "$ANDROID_HOME/build-tools/35.0.1/apksigner" verify -v "release/images/A2-$role-debug.apk"
done
