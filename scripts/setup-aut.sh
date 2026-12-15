#!/usr/bin/env bash
# Downloads the Application Under Test (AUT): the TodoMVC "javascript-es6" example,
# pinned to the exact commit the test cycle was run against.
set -euo pipefail
AUT_COMMIT="ff43b02e59dfa604386bb382034b2cd07c2bcd8a"
AUT_DIR=".aut"
if [ -f "$AUT_DIR/examples/javascript-es6/dist/index.html" ]; then
  echo "AUT already present in $AUT_DIR"; exit 0
fi
rm -rf "$AUT_DIR"
git init -q "$AUT_DIR"
git -C "$AUT_DIR" remote add origin https://github.com/tastejs/todomvc.git
git -C "$AUT_DIR" sparse-checkout set examples/javascript-es6/dist
git -C "$AUT_DIR" fetch -q --depth 1 --filter=blob:none origin "$AUT_COMMIT"
git -C "$AUT_DIR" checkout -q FETCH_HEAD
echo "AUT ready at $AUT_DIR/examples/javascript-es6/dist (commit $AUT_COMMIT)"
