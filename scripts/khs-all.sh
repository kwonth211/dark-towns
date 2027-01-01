#!/bin/bash
set -uo pipefail
cd "$(dirname "$0")/.."
for r in 1 2 3 4; do for p in 0 1 2 3; do python3 scripts/khs.py $p 4 & done; wait; done
