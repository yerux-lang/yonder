#!/usr/bin/env bash
# Run package and example tests and compare the rendered frames against the checked-in captures.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
want="${YERUX_VERSION:-3.11.0}"
if [[ "$(yerux --version)" != "yerux $want" ]]; then
  printf 'check.sh requires Yerux %s on PATH\n' "$want" >&2
  exit 2
fi

temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
diff -u docs/API.txt <(bash tools/api.sh)
yerux lock --locked
yerux test --native tests
python3 tools/dev_smoke.py
python3 tools/bundle_smoke.py
yerux build --native tools/window_demo.yx -o "$temp/window-demo"
yerux build --native tools/device_demo.yx -o "$temp/device-demo"
yerux build --native tools/clipboard_demo.yx -o "$temp/clipboard-demo"
yerux build --native tools/windows_demo.yx -o "$temp/windows-demo"
yerux build --native tools/menus_demo.yx -o "$temp/menus-demo"
if command -v "${XVFB:-Xvfb}" > /dev/null; then
  timeout --kill-after=2s 90s python3 tools/window_x11_check.py "$temp/window-demo" "$temp/device-demo" "$temp/clipboard-demo" "$temp/windows-demo"
  timeout --kill-after=2s 90s python3 tools/window_menus_check.py "$temp/menus-demo"
else
  printf 'Xvfb not found: live window check skipped\n'
fi
# the Windows window needs a compiler with callbacks on Windows and std.callback
if [[ "$(printf '3.17.0\n%s\n' "$want" | sort -V | head -n 1)" == 3.17.0 ]] &&
  command -v wine > /dev/null && command -v "${XVFB:-Xvfb}" > /dev/null; then
  timeout --kill-after=5s 600s python3 tools/window_win32_check.py
  timeout --kill-after=5s 600s python3 tools/window_menus_check.py --wine
else
  printf 'Windows window check skipped: it needs Yerux 3.17.0, wine and Xvfb\n'
fi
yerux build --native bench/list.yx -o "$temp/list-bench"
timeout 15s "$temp/list-bench"
yerux build --native bench/reconcile.yx -o "$temp/reconcile-bench"
timeout 15s "$temp/reconcile-bench"
# a partial repaint of the window must give the pixels of a whole one; with a display, sending is timed too
yerux build --native bench/window.yx -o "$temp/window-bench"
timeout 90s "$temp/window-bench"
yerux build --native bench/pixels.yx -o "$temp/pixels-bench"
timeout 30s "$temp/pixels-bench"
for manifest in examples/*/yerux.toml; do
  (
    cd "${manifest%/yerux.toml}"
    printf '\n== %s ==\n' "$PWD"
    yerux lock --locked
    yerux test --native tests
    yerux build --native src/main.yx -o "$temp/example"
    if [[ -f golden/demo.ascii ]]; then
      "$temp/example" > "$temp/demo.ascii"
      diff -u golden/demo.ascii "$temp/demo.ascii"
      "$temp/example" --svg > "$temp/demo.svg"
      diff -u golden/demo.svg "$temp/demo.svg"
    fi
    if [[ "${manifest%/yerux.toml}" == "examples/galeria" ]]; then
      "$temp/example" todos png "$temp/todos.png"
      cmp golden/todos.png "$temp/todos.png"
    fi
    if [[ "${manifest%/yerux.toml}" == "examples/ynotes" ]]; then
      "$temp/example" --png "$temp/notes.png"
      cmp golden/demo.png "$temp/notes.png"
    fi
    if [[ -f golden/dark.svg ]]; then
      "$temp/example" --svg --dark > "$temp/dark.svg"
      diff -u golden/dark.svg "$temp/dark.svg"
    fi
    if [[ "${manifest%/yerux.toml}" == "examples/feedreader" ]]; then
      "$temp/example" --open fixtures/dispatch.json --search market > "$temp/filtered.ascii"
      grep -Fq 'Stalls will open at 10 a.m.' "$temp/filtered.ascii"
    fi
    case "${manifest%/yerux.toml}" in
      examples/loan-desk)
        "$temp/example" --interactive --write "$temp/loans.json" < fixtures/checkout.txt > "$temp/checkout.ascii"
        grep -Fq "Loan recorded" "$temp/checkout.ascii"
        "$temp/example" --open "$temp/loans.json" --svg --dark > "$temp/loans.svg"
        grep -Fq "Projector | Équipe média" "$temp/loans.svg"
        ;;
      examples/filecab)
        mkdir "$temp/library"
        printf 'mkdir New folder\nopen New folder\nup\nquit\n' |
          "$temp/example" --open "$temp/library" --browse > "$temp/browse.ascii"
        test -d "$temp/library/New folder"
        grep -Fq 'New folder' "$temp/browse.ascii"
        ;;
      examples/inkpad)
        printf '# Revised\nA **bold** note.\n' > "$temp/inkpad.md"
        "$temp/example" --edit --write "$temp/saved.md" --svg < "$temp/inkpad.md" > "$temp/inkpad.svg"
        diff -u "$temp/inkpad.md" "$temp/saved.md"
        grep -Fq 'font-weight="bold"' "$temp/inkpad.svg"
        ;;
      examples/ycanvas)
        printf 'ink 1\ndown 20 20\nmove 80 20\nup 80 60\nquit\n' |
          "$temp/example" --empty --interactive --write "$temp/drawing.svg" > "$temp/drawing.ascii"
        grep -Fq 'Strokes: 1' "$temp/drawing.ascii"
        grep -Fq 'stroke="rgb(177,68,41)" stroke-width="3" d="M20 20 L80 20 L80 60 ' "$temp/drawing.svg"
        if [[ "${YONDER_GTK_SMOKE:-0}" == 1 ]]; then
          timeout --kill-after=2s 30s /usr/bin/python3 tests/desktop_smoke.py "$temp/example"
        fi
        ;;
      examples/ynotesync)
        yerux build --locked --native src/serve.yx -o "$temp/notes-server"
        python3 tests/sync.py "$temp/example" "$temp/notes-server"
        "$temp/example" --inspect Title > "$temp/inspect.txt"
        grep -Fq 'action="title"' "$temp/inspect.txt"
        ;;
      examples/ytunes)
        python3 tests/playback.py "$temp/example"
        ;;
      examples/yfinance)
        "$temp/example" --page transaction --svg > "$temp/entry.svg"
        diff -u golden/transaction.svg "$temp/entry.svg"
        "$temp/example" --interactive --write "$temp/finance.json" < fixtures/entry.txt > "$temp/finance.ascii"
        grep -Fq 'Weekly market' "$temp/finance.ascii"
        "$temp/example" --open "$temp/finance.json" --page history --svg > "$temp/history.svg"
        diff -u golden/history.svg "$temp/history.svg"
        test "$(stat -c '%a' "$temp/finance.json")" = '600'
        cp "$temp/finance.json" "$temp/finance.before"
        if printf 'press nope\n' | "$temp/example" --empty --interactive --write "$temp/finance.json" > "$temp/invalid.ascii" 2> "$temp/invalid.err"; then
          printf 'invalid action unexpectedly succeeded\n' >&2
          exit 1
        fi
        grep -Fq 'Unknown visible action' "$temp/invalid.err"
        cmp "$temp/finance.before" "$temp/finance.json"
        ;;
      examples/lightbox)
        "$temp/example" --play 3 > "$temp/slideshow.ascii"
        grep -Fq '2 / 2   night.png' "$temp/slideshow.ascii"
        ;;
    esac
    if [[ "${manifest%/yerux.toml}" == "examples/taskdesk" ]]; then
      python3 tests/protocol.py "$temp/example"
      if [[ "${YONDER_GTK_SMOKE:-0}" == 1 ]]; then
        timeout --kill-after=2s 30s /usr/bin/python3 tests/desktop_smoke.py "$temp/example"
      fi
    fi
    if [[ "${manifest%/yerux.toml}" == "examples/ynotes" ]]; then
      "$temp/example" --write "$temp/notes.json"
      "$temp/example" --open "$temp/notes.json" > "$temp/reopened.ascii"
      grep -Fq 'Bring a notebook & charger' "$temp/reopened.ascii"
      printf 'not json' > "$temp/corrupt.json"
      if "$temp/example" --open "$temp/corrupt.json" > /dev/null 2> "$temp/corrupt.err"; then
        printf 'corrupt notes unexpectedly opened\n' >&2
        exit 1
      fi
      grep -Fq 'Invalid notes file' "$temp/corrupt.err"
    fi
  )
done

if [[ "${YONDER_GTK_SMOKE:-0}" == 1 ]]; then
  yerux build --native tools/media_frame.yx -o "$temp/media-frame"
  "$temp/media-frame" > "$temp/media.svg"
  yerux build --native tools/damage_frame.yx -o "$temp/damage-frame"
  "$temp/damage-frame" > "$temp/full.svg"
  "$temp/damage-frame" --patch > "$temp/patch.svg"
  /usr/bin/python3 tools/pixel_smoke.py "$temp/media.svg" "$temp/full.svg" "$temp/patch.svg"
fi
