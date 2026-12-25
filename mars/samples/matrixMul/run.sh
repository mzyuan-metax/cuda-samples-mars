#!/bin/bash
# 构建并运行 matrixMul demo；用法: run.sh <tree-root>
set -euo pipefail
TREE="${1:?usage: run.sh <tree-root>}"
HERE="$(cd "$(dirname "$0")" && pwd)"
source "$HERE/../../scripts/env.sh.example" 2>/dev/null || true
SDIR="$TREE/Samples/0_Introduction/matrixMul"; [ -d "$SDIR" ] || SDIR="$TREE/Samples/1_Utilities/matrixMul"
[ -d "$SDIR" ] || SDIR="$TREE/Samples/2_Concepts_and_Techniques/matrixMul"
cd "$SDIR"
if [ -f Makefile ]; then make CUDA_PATH="$CUDA_PATH" >/dev/null; else
  cmake -S "$SDIR" -B /tmp/matrixMul-build -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null
  cmake --build /tmp/matrixMul-build >/dev/null; cp /tmp/matrixMul-build/matrixMul . 2>/dev/null || true; fi
./matrixMul | tee "$HERE/result.txt"
