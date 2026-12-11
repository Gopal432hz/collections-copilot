#!/usr/bin/env bash
# Fail if anything that looks like a credential is in the tree.
set -euo pipefail
cd "$(dirname "$0")/.."
patterns='AIza[0-9A-Za-z_-]{20,}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|xox[baprs]-|-----BEGIN [A-Z ]*PRIVATE KEY|postgres://[^ ]*:[^ ]*@|eyJhbGciOi'
if grep -rInE "$patterns" --exclude-dir=.git --exclude-dir=.venv --exclude=no_secrets_check.sh . ; then
  echo "FAIL: possible secret above"; exit 1
fi
echo "clean: no credential patterns found"
