#!/bin/bash
# 构建并运行 deviceQuery demo；用法: run.sh <tree-root>
set -euo pipefail
TREE="${1:?usage: run.sh <tree-root>}"
HERE="$(cd "$(dirname "$0")" && pwd)"
source "$HERE/../../scripts/env.sh.example" 2>/dev/null || true
SDIR="$TREE/Samples/0_Introduction/deviceQuery"; [ -d "$SDIR" ] || SDIR="$TREE/Samples/1_Utilities/deviceQuery"
[ -d "$SDIR" ] || SDIR="$TREE/Samples/2_Concepts_and_Techniques/deviceQuery"
cd "$SDIR"
if [ -f Makefile ]; then make CUDA_PATH="$CUDA_PATH" >/dev/null; else
  cmake -S "$SDIR" -B /tmp/deviceQuery-build -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null
  cmake --build /tmp/deviceQuery-build >/dev/null; cp /tmp/deviceQuery-build/deviceQuery . 2>/dev/null || true; fi
./deviceQuery | tee "$HERE/result.txt"
