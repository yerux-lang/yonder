#!/usr/bin/env bash
# Snapshot the Yerux package's public declarations. Keep executable bodies out of the diff.
set -euo pipefail
cd "$(dirname "$0")/.."
export LC_ALL=C
for file in src/*.yx; do
  awk -v module="$(basename "$file" .yx)" '
    function emit(line) {
      gsub(/[ \t\r\n]+/, " ", line)
      sub(/ $/, "", line)
      print module ": " line
    }
    function signature(line) {
      sub(/^[ \t]+/, "", line)
      sub(/[ \t]+\{.*/, "", line)
      return line
    }
    function public_type(line) {
      sub(/^pub (struct|enum|trait) /, "", line)
      sub(/[^[:alnum:]_].*$/, "", line)
      return line
    }
    FNR == NR {
      if (/^pub (struct|enum|trait) /) exported[public_type($0)] = 1
      next
    }
    declaration != "" {
      if (/^[ \t]*\/\// || /^[ \t]*$/) next
      if (/^}/) { emit(declaration " " $0); declaration = ""; next }
      line = $0
      if (declaration ~ /^trait / && line ~ /^[ \t]+fn /) {
        default_body = (line ~ /[ \t]+\{/) ? " [default]" : ""
        line = signature(line) default_body
      }
      declaration = declaration " " line
      next
    }
    impl != "" {
      if (/^}/) { impl = ""; next }
      if (/^  fn /) emit(impl "." signature($0))
      next
    }
    /^pub (struct|enum|trait) / {
      line = $0
      sub(/^pub /, "", line)
      if (line ~ /\{[ \t]*$/) declaration = line
      else emit(line)
      next
    }
    /^pub (shared )?fn / { emit(signature(substr($0, 5))); next }
    /^pub (const|type) / { emit(substr($0, 5)); next }
    /^derive / {
      type = $NF
      if (type in exported) emit($0)
      next
    }
    /^impl / {
      header = signature($0)
      type = header
      sub(/^impl[ \t]+(<[^>]*>[ \t]+)?/, "", type)
      if (type ~ / for /) {
        sub(/^.* for /, "", type)
        sub(/[^[:alnum:]_].*$/, "", type)
        if (type in exported) emit(header)
        next
      }
      sub(/[^[:alnum:]_].*$/, "", type)
      if (type in exported) impl = header
    }
  ' "$file" "$file"
done | sort
