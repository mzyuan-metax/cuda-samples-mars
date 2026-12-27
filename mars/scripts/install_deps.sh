#!/bin/bash
# 离线感知的依赖安装（真卡机无外网时走本地 wheelhouse/deb 目录）
set -euo pipefail
WHL=${1:-$HOME/cs-mars/wheels}
if [ -d "$WHL" ]; then
  python3 -m pip install --no-index --find-links "$WHL" cmake ninja 2>/dev/null || true
fi
echo "SDK/toolchain: expect /opt/hpcc present (htcc + cu-bridge)."
command -v htcc >/dev/null 2>&1 || echo "WARN: htcc not on PATH (source env first)"
