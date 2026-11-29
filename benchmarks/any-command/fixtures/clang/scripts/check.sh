#!/bin/sh
# The project's own way to run its tests, as a person or a CI step runs it: Daodan does not read it.
set -e
cd "$(dirname "$0")/.."
cmake -S . -B build
cmake --build build
cd build
ctest --output-on-failure
