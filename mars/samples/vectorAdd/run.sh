#!/bin/bash
# 构建并运行 vectorAdd demo；用法: run.sh <tree-root>
set -euo pipefail
TREE="${1:?usage: run.sh <tree-root>}"
HERE="$(cd "$(dirname "$0")" && pwd)"
source "$HERE/../../scripts/env.sh.example" 2>/dev/null || true
SDIR="$TREE/Samples/0_Introduction/vectorAdd"; [ -d "$SDIR" ] || SDIR="$TREE/Samples/1_Utilities/vectorAdd"
[ -d "$SDIR" ] || SDIR="$TREE/Samples/2_Concepts_and_Techniques/vectorAdd"
cd "$SDIR"
if [ -f Makefile ]; then make CUDA_PATH="$CUDA_PATH" >/dev/null; else
  cmake -S "$SDIR" -B /tmp/vectorAdd-build -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null
  cmake --build /tmp/vectorAdd-build >/dev/null; cp /tmp/vectorAdd-build/vectorAdd . 2>/dev/null || true; fi
./vectorAdd | tee "$HERE/result.txt"
