#!/usr/bin/env bash
# Vendor a pinned revision of Yolk (the drawing engine) under vendor/yolk and verify it.
#
# Yerux 3.2.7 resolves a git dependency only from a published tag. Yolk has no tag for the revision Yonder
# needs, so the package depends on it by path (`yolk = { path = "vendor/yolk" }`) and this script is the single
# way to change the copy: it takes one fixed revision, copies the sources and licences, and records a hash of
# every file in vendor/yolk/MANIFEST.sha256. `--check` (run by check.sh) fails if the copy differs from it.
#
#   bash tools/sync_yolk.sh --check            verify the vendored copy against its manifest
#   bash tools/sync_yolk.sh [SOURCE]           refresh from SOURCE (a checkout, default: clone of the upstream URL)
set -euo pipefail
cd "$(dirname "$0")/.."
export LC_ALL=C
url=https://github.com/yerux-lang/yolk.git
rev=ad88a4afb8f7d5082ef7901c8954e4da8f3c43df
dest=vendor/yolk
files=(yerux.toml yerux.lock LICENSE LICENSE-APACHE LICENSE-MIT)

manifest() {
  (cd "$dest" && find . -type f ! -name MANIFEST.sha256 | sort | xargs sha256sum)
}

if [[ "${1:-}" == "--check" ]]; then
  [[ -f "$dest/REVISION" && "$(cat "$dest/REVISION")" == "$rev" ]] || { echo "vendor/yolk is not at revision $rev" >&2; exit 1; }
  diff -u "$dest/MANIFEST.sha256" <(manifest) || { echo "vendor/yolk differs from its manifest" >&2; exit 1; }
  echo "vendor/yolk matches $rev"
  exit 0
fi

source_dir="${1:-}"
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
if [[ -z "$source_dir" ]]; then
  git clone --quiet "$url" "$temp/yolk"
  source_dir="$temp/yolk"
fi
[[ "$(git -C "$source_dir" rev-parse HEAD)" == "$rev" ]] || git -C "$source_dir" checkout --quiet "$rev"
[[ "$(git -C "$source_dir" rev-parse HEAD)" == "$rev" ]] || { echo "SOURCE is not at revision $rev" >&2; exit 1; }
[[ -z "$(git -C "$source_dir" status --porcelain --untracked-files=no)" ]] || { echo "SOURCE has local changes" >&2; exit 1; }
rm -rf -- "$dest"
mkdir -p "$dest/src" "$dest/fonts"
cp "$source_dir"/src/*.yx "$dest/src/"
for file in "${files[@]}"; do cp "$source_dir/$file" "$dest/$file"; done
# The free font (SIL Open Font License) that Yonder draws text with, with its licence text.
cp "$source_dir/tests/fonts/sans-subset.ttf" "$source_dir/tests/fonts/OFL.txt" "$dest/fonts/"
printf '%s\n' "$rev" > "$dest/REVISION"
manifest > "$dest/MANIFEST.sha256"
echo "vendored yolk $rev"
