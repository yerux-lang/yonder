#!/usr/bin/env bash
# Builds a Yonder program that opens a window as a web page: a directory to serve with web/serve.py.
#   tools/web_build.sh PROGRAM.yx OUT_DIRECTORY
# The program is built as it is, with `window_web` where it imports `window`. Environment: YERUX (the compiler, with
# `--target wasm32-web`), YERUX_LOADER (tools/wasm/yerux.mjs of its repository).
set -euo pipefail
[[ $# == 2 ]] || { echo "usage: $0 PROGRAM.yx OUT_DIRECTORY" >&2; exit 2; }
program=$(realpath "$1")
out=$(realpath -m "$2")
cd "$(dirname "$0")/.."
yerux=${YERUX:-yerux}
loader=${YERUX_LOADER:?web_build: set YERUX_LOADER to tools/wasm/yerux.mjs of the yerux repository}
mkdir -p "$out"
copy=tools/zz_web_$$.yx
trap 'rm -f "$copy"' EXIT
sed 's/^import window$/import window_web as window/' "$program" >"$copy"
"$yerux" build "$copy" --target wasm32-web -o "$out/program.wasm"
cp web/index.html web/window_web.mjs web/worker.mjs "$loader" "$out/"
echo "web_build: $out (serve it with: python3 web/serve.py $out)"
