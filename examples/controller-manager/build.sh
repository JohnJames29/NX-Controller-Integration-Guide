#!/bin/sh
# Builds nxci-test.nro with devkitPro (devkitA64 + libnx). Run from a devkitPro MSYS2 / Linux shell.
set -e
cd "$(dirname "$0")"
export DEVKITPRO="${DEVKITPRO:-/opt/devkitpro}"
make -j8 "$@"
