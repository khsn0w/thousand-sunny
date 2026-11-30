#!/bin/sh
# Fails when an old World of Codecraft identifier is left in a tracked text file.
# Display text ("World of Codecraft" with spaces) and the credit in LICENSE are allowed.
set -eu
cd "$(dirname "$0")/.."
OLD='world-of-codecraft|World-of-Codecraft|wocc|WOCC'
if git ls-files | grep -E "$OLD"; then
  echo "old names in file paths (above)" >&2
  exit 1
fi
if git grep -nI -E "$OLD" -- . ':!.claude' ':!tools/check_names.sh' | grep -v 'github.com/kevinpardo/world-of-codecraft'; then
  echo "old names in file contents (above)" >&2
  exit 1
fi
echo "names ok"
