#!/usr/bin/env bash
# Drives tools/window_demo.yx, built for Android, on a running emulator with touches and keys, and reads the screen and
# the log. The keys of the on screen keyboard are tapped where the one of a Google APIs image puts them. Build the package with a yerux that has `--target android-arm64` and the scripts of its repository:
#   sed 's/^import window$/import window_android as window/' tools/window_demo.yx > tools/demo_android.yx
#   yerux build tools/demo_android.yx --target android-arm64 -o libyerux.so && rm tools/demo_android.yx
#   YERUX/tools/android_apk.sh libyerux.so demo.apk
#   YERUX/tools/android_emu.sh "$PWD/tools/window_android_check.sh" demo.apk [DIRECTORY_FOR_CAPTURES]
set -euo pipefail
apk=${1:?usage: window_android_check.sh APP.apk [DIRECTORY_FOR_CAPTURES]}
shots=${2:-$(mktemp -d)}
mkdir -p "$shots"
id=dev.yerux.app
raw=$(mktemp)
fails=0
restore() {
  rm -f "$raw"
  adb uninstall "$id" >/dev/null 2>&1 || true
  adb shell 'wm size reset; wm density reset; settings put system user_rotation 0' >/dev/null 2>&1 || true
}
trap restore EXIT
expect() { # what got want
  if [[ $2 == "$3" ]]; then echo "ok   $1"; else echo "FAIL $1: got '$2', expected '$3'"; fails=$((fails+1)); fi
}
# what the program has printed since the last call
said() { sleep "${1:-3}"; adb logcat -d -s 'yerux:*' | sed '/^-/d' | sed 's/.*yerux *: //' | tr '\n' ' ' | sed 's/ $//'; adb logcat -c; }
capture() { adb exec-out screencap >"$raw"; adb exec-out screencap -p >"$shots/$1.png"; }
# the top of the first run of the color of the button in the column 4 of the last capture, and its pixel at x y
button() {
  python3 -I -c 'import struct,sys
d=open(sys.argv[1],"rb").read(); w,h=struct.unpack_from("<II",d)
print(next((y for y in range(h) if tuple(d[16+4*(y*w+4):16+4*(y*w+4)+3])==(0x24,0x54,0x63)), -1))' "$raw"
}
pixel() {
  python3 -I -c 'import struct,sys
d=open(sys.argv[1],"rb").read(); w=struct.unpack_from("<I",d)[0]; at=16+4*(int(sys.argv[3])*w+int(sys.argv[2]))
print("%d,%d,%d" % tuple(d[at:at+3]))' "$raw" "$@"
}
start() { adb shell am start -W -n "$id/android.app.NativeActivity" | grep -E '^Status:' | tr -d '\r'; sleep 6; }
keyboard() { sleep 2; adb shell dumpsys input_method | grep -o 'mInputShown=[a-z]*' | head -1 | cut -d= -f2; }
resumed() { adb shell dumpsys activity activities | grep -cE "ResumedActivity.*$id/" | sed 's/^[1-9].*/yes/; s/^0$/no/'; }

adb shell 'wm size 720x1600; wm density 320; settings put secure show_ime_with_hard_keyboard 1; settings put system accelerometer_rotation 0; settings put system user_rotation 0' >/dev/null
for attempt in 1 2 3; do
  adb install -r "$apk" >/dev/null && break
  [[ $attempt == 3 ]] && exit 1
  sleep 10
done
adb logcat -c
expect start "$(start)" 'Status: ok'
capture 1-start
# a cell is 16 pixels wide at this density and a row 32; the button is on the third row of the content
top=$(button)
expect 'the content starts below the status bar' "$((top - 64 >= 40))" 1
tap() { adb shell input tap "$1" "$2"; }
tap 60 $((top + 16))
expect tap "$(said)" 'add='
tap 100 $((top + 80))
sleep 1
adb shell input text Ab
expect typing "$(said)" 'name=A name=Ab'
expect 'a tap on a field brings the keyboard' "$(keyboard)" true
tap 400 1207 # h
sleep 1
tap 682 1078 # backspace
expect 'the keys of the on screen keyboard' "$(said)" 'name=Abh name=Ab'
capture 2-keyboard
# an accent of a plugged keyboard: Alt+E and then E
adb shell input keycombination 57 33
adb shell input keyevent 33
sleep 1
adb shell input keyevent 67
expect 'an accent and its letter' "$(said)" 'name=Abé name=Ab'
# select all and copy
adb shell input keycombination 113 29
adb shell input keycombination 113 31
adb shell input keyevent KEYCODE_BACK
expect 'back puts the keyboard away' "$(keyboard) $(resumed)" 'false yes'
said 0 >/dev/null
adb shell input swipe 100 $((top + 298)) 100 $((top + 198)) 600
# the row it ends at: a busy machine reads several moves at once, and the rows between are never reported
expect 'a finger drags the list' "$(said | tr ' ' '\n' | tail -1)" 'list=3'
capture 2-used
# `input swipe` spreads its moves over real time and waits for the program to take each one, so on a busy machine a
# quick swipe comes out slow, or as a press and a release with no move at all, and neither may fling. The drag alone
# moves three or four rows from the top: only a list that coasts reaches five, so trying again cannot hide a fault.
at=3
see() { local heard; heard=$(said "$1" | tr ' ' '\n' | grep '^list=' | tail -1 || true); [[ -z $heard ]] || at=${heard#list=}; }
coasted=no
for attempt in 1 2 3 4 5 6 7 8; do
  # back to the top: a long drag down
  adb shell input swipe 100 $((top + 250)) 100 $((top + 900)) 900
  see 5
  [[ $at == 0 ]] || continue
  adb shell input swipe 100 $((top + 298)) 100 $((top + 198)) 120
  see 5
  if ((at >= 5)); then coasted=yes; break; fi
done
expect 'a list let go while moving coasts on' "$coasted" yes
adb shell input keyevent KEYCODE_HOME
sleep 3
expect 'back from the home screen' "$(start)" 'Status: ok'
capture 3-returned
expect 'the same picture' "$(button) $(pixel 100 $((top + 80)))" "$top 74,104,116"
said 0 >/dev/null
adb shell input keyevent KEYCODE_BACK
expect 'back ends the program' "$(said 5)" 'closed count=1 name=Ab level=0'
expect 'back leaves the activity' "$(resumed)" no
pid=$(adb shell pidof "$id" | tr -d '\r')
expect 'started again' "$(start)" 'Status: ok'
capture 4-again
expect 'main runs again in the same process' "$(button) $(adb shell pidof "$id" | tr -d '\r')" "$top $pid"
# what the run before copied is on the clipboard of the system
said 0 >/dev/null
tap 100 $((top + 80))
sleep 1
adb shell input keycombination 113 50
expect 'paste from the clipboard of the system' "$(said)" 'name=Ab'
# a finger held on the word opens the menu of the field, a row above it: `Cut` is its first entry
hold() { adb shell input swipe "$1" "$2" "$1" "$2" 900; sleep 2; }
hold 20 $((top + 80))
capture 4-menu
tap 40 $((top + 16))
expect 'cut from the menu' "$(said)" 'name='
# with the field empty the menu begins with `Paste`
hold 20 $((top + 80))
tap 56 $((top + 16))
expect 'paste from the menu' "$(said)" 'name=Ab'
expect 'the keyboard again' "$(keyboard)" true
adb shell input keyevent KEYCODE_BACK
sleep 2
adb shell settings put system user_rotation 1
sleep 6
capture 5-landscape
expect 'turned on its side' "$(adb shell wm size | grep -c 720x1600) $(( $(button) > 64 )) $(adb shell pidof "$id" | tr -d '\r')" "1 1 $pid"
tap 60 $(($(button) + 16))
expect 'a tap when turned' "$(said)" 'add='
adb shell settings put system user_rotation 0
sleep 4
said 0 >/dev/null
for _ in $(seq 20); do
  adb shell input keyevent KEYCODE_HOME
  sleep 1
  adb shell am start -W -n "$id/android.app.NativeActivity" >/dev/null
done
for _ in $(seq 5); do
  adb shell input keyevent KEYCODE_BACK
  sleep 2
  adb shell am start -W -n "$id/android.app.NativeActivity" >/dev/null
  sleep 3
done
capture 6-cycles
expect 'alive after 25 cycles' "$(button) $(adb shell pidof "$id" | tr -d '\r')" "$top $pid"
expect 'no crash and no unanswered input' "$(adb logcat -d -s DEBUG:* AndroidRuntime:E ActivityManager:E | grep -cE "FATAL|Fatal signal|ANR in $id")" 0
echo "window_android_check: captures in $shots"
[[ $fails == 0 ]] || { echo "window_android_check: $fails failure(s)"; exit 1; }
echo "window_android_check: ok"
