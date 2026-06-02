#!/usr/bin/env sh
# Build and run the host unit tests for the animation core.
# Requires clang++ on PATH (LLVM). From the repo root: sh firmware/test/run-tests.sh
set -e
mkdir -p build
clang++ -std=c++17 firmware/test/test_main.cpp firmware/medal/animations.cpp -o build/fwtest
./build/fwtest
