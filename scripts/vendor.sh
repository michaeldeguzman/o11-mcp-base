#!/usr/bin/env bash
# Fills vendor/ with read-only copies of the references O11 SDD Base points at,
# and records where each came from in vendor/SOURCES.txt.
#
#   bash scripts/vendor.sh                       clone each source from GitHub
#   bash scripts/vendor.sh --sdd-base <path>     take OutSystems UI and spec-first-tdd
#                                                from an existing SDD Base checkout
#
# Never copies anything else from a local checkout, such as a docs/ folder.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENDOR="$ROOT/vendor"
SDD_BASE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --sdd-base) SDD_BASE="$2"; shift 2 ;;
    *) echo "Usage: $0 [--sdd-base <path>]" >&2; exit 1 ;;
  esac
done

command -v git >/dev/null 2>&1 || { echo "git is required" >&2; exit 1; }
TMP="$(mktemp -d)"
cleanup() { if [ -n "$TMP" ]; then rm -rf "$TMP"; fi; }
trap cleanup EXIT

clone() { git clone --quiet --depth 1 "https://github.com/$1.git" "$TMP/$2"; git -C "$TMP/$2" rev-parse --short HEAD; }

mkdir -p "$VENDOR"
: > "$VENDOR/SOURCES.txt.new"

# 1. The official OutSystems 11 MCP skill, always from upstream main.
sha="$(clone OutSystems/outsystems11-mcp o11)"
rm -rf "$VENDOR/outsystems11-mcp"
mkdir -p "$VENDOR/outsystems11-mcp"
cp -R "$TMP/o11/servicestudio-mcp-oml" "$VENDOR/outsystems11-mcp/"
cp "$TMP/o11/LICENSE" "$VENDOR/outsystems11-mcp/"
echo "outsystems11-mcp  OutSystems/outsystems11-mcp@$sha  (servicestudio-mcp-oml/, LICENSE)  MIT" >> "$VENDOR/SOURCES.txt.new"

# 2. OutSystems UI docs-ai and 3. spec-first-tdd.
if [ -n "$SDD_BASE" ]; then
  for d in outsystems-ui spec-first-tdd; do
    [ -d "$SDD_BASE/vendor/$d" ] || { echo "Not found: $SDD_BASE/vendor/$d" >&2; exit 1; }
    rm -rf "$VENDOR/$d"; cp -R "$SDD_BASE/vendor/$d" "$VENDOR/$d"
  done
  echo "outsystems-ui     copied from SDD Base vendor/ (see its README for the commit)  BSD-3-Clause" >> "$VENDOR/SOURCES.txt.new"
  echo "spec-first-tdd    copied from SDD Base vendor/ (see its README for the commit)  MIT" >> "$VENDOR/SOURCES.txt.new"
else
  sha="$(clone OutSystems/outsystems-ui osui)"
  rm -rf "$VENDOR/outsystems-ui"; mkdir -p "$VENDOR/outsystems-ui"
  cp -R "$TMP/osui/docs-ai" "$TMP/osui/LICENSE" "$VENDOR/outsystems-ui/"
  echo "outsystems-ui     OutSystems/outsystems-ui@$sha  (docs-ai/, LICENSE)  BSD-3-Clause" >> "$VENDOR/SOURCES.txt.new"
  sha="$(clone donnieprakoso/spec-first-tdd sftdd)"
  rm -rf "$VENDOR/spec-first-tdd"; mkdir -p "$VENDOR/spec-first-tdd"
  cp "$TMP/sftdd"/00-*.md "$TMP/sftdd/LICENSE" "$VENDOR/spec-first-tdd/"
  echo "spec-first-tdd    donnieprakoso/spec-first-tdd@$sha  (00-*.md, LICENSE)  MIT" >> "$VENDOR/SOURCES.txt.new"
fi

mv "$VENDOR/SOURCES.txt.new" "$VENDOR/SOURCES.txt"
find "$VENDOR" -name .DS_Store -delete
echo "Vendored:"; cat "$VENDOR/SOURCES.txt"
echo
echo "Install the O11 skill for Kiro (global):"
echo "  mkdir -p ~/.kiro/skills && rm -rf ~/.kiro/skills/servicestudio-mcp-oml ~/.kiro/skills/o11-model-diff"
echo "  cp -R \"$VENDOR/outsystems11-mcp/servicestudio-mcp-oml\" ~/.kiro/skills/"
echo "  cp -R \"$ROOT/kiro/skills/o11-model-diff\" ~/.kiro/skills/"
