#!/bin/sh
# Build the gauge UI to WebAssembly with zig's clang (wasm32-wasi + wasi-libc).
set -e
# Usage: DISPLAY_DIR=/path/to/gauge-display/display ./build.sh  (needs the lvgl submodule)
# Toolchain: pip install ziglang. Output goes to the site as public/gauge/gauge.wasm.
D=${DISPLAY_DIR:?set DISPLAY_DIR to gauge-display/display}
HERE=$(cd "$(dirname "$0")" && pwd)
cd "$HERE"
OUT=${OUT:-../../public/gauge/gauge.wasm}
mkdir -p obj
SRCS="$(find $D/lvgl/src -name '*.c') $(find $D/src/ui -name '*.c') wasm_main.c"
PIDS=""; OBJS=""
i=0
for f in $SRCS; do
  o="obj/$(echo $f | md5sum | cut -c1-12).o"; OBJS="$OBJS $o"
  if [ ! -f "$o" ] || [ "$f" -nt "$o" ]; then
    python3 -m ziglang cc -target wasm32-wasi -O2 -c "$f" -o "$o" \
      -DLV_CONF_INCLUDE_SIMPLE "-DLV_DISPLAY_CONF=\"$D/lv_conf.h\"" -I. -I$D -I$D/src -I$D/src/ui -I$D/lvgl \
      -Wno-everything &
    i=$((i+1)); if [ $((i % 16)) -eq 0 ]; then wait; fi
  fi
done
wait
python3 -m ziglang cc -target wasm32-wasi -O2 -mexec-model=reactor $OBJS -o $OUT \
  -Wl,--export=gauge_init -Wl,--strip-all -Wl,-z,stack-size=1048576 -Wl,--initial-memory=16777216
ls -la $OUT
