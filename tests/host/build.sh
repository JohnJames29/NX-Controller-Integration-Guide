#!/bin/sh
# SPDX-License-Identifier: BSD-3-Clause
# Builds and runs the host tests and the host-runnable examples with any C++17 compiler (Linux, macOS, MSYS2/WSL):
# the POSIX twin of build_msvc.bat. Usage: tests/host/build.sh   (CXX=clang++ or CXXFLAGS="-Werror" to override)
set -eu
cd "$(dirname "$0")"
CXX="${CXX:-c++}"
FLAGS="-std=c++17 -Wall -Wextra ${CXXFLAGS:-} -I../../include -I../../examples"
mkdir -p out
$CXX $FLAGS test_main.cpp -o out/nxci_tests
$CXX $FLAGS ../../examples/input-mapping/export_manifest.cpp -o out/export_manifest
$CXX $FLAGS ../../examples/controller-settings/controls_screen.cpp -o out/controls_screen
$CXX $FLAGS ../../examples/prompt-selection/first_launch.cpp -o out/first_launch
(cd out && ./nxci_tests)  # writes its scratch settings file inside out/
out/export_manifest > out/generated_manifest.json
out/controls_screen > out/controls_screen.txt
out/first_launch > out/first_launch.txt
echo "examples built and run: see tests/host/out"
