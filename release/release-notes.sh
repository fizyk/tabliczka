#!/usr/bin/env bash
# Prints the CHANGES.rst section of a version, given as its tag (v1.2.3), as the
# Markdown notes of its GitHub Release. Fails when there is no such section.
set -euo pipefail

version=${1:?usage: release-notes.sh <tag>}

notes=$(
  awk -v header="tabliczka ${version#v} " '
    index($0, header) == 1 { found = 1; next }
    found && /^tabliczka [0-9]/ { exit }
    found && !/^=+$/ { print }
  ' CHANGES.rst \
    | sed -E 's/`(#[0-9]+) <([^>]+)>`__/[\1](\2)/g'
)

if [[ -z $notes ]]; then
  echo "CHANGES.rst has no notes for $version." >&2
  exit 1
fi
printf '%s\n' "$notes"
