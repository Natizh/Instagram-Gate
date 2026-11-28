#!/bin/zsh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD_DIR="$ROOT/build"
SIGNED_DIR="$ROOT/signed"
if [[ "$(uname -s)" != Darwin ]]; then echo 'Run on macOS.'; exit 1; fi
if ! command -v python3 >/dev/null 2>&1; then echo 'Python 3 required (standard library only).'; exit 1; fi
if ! command -v shortcuts >/dev/null 2>&1; then echo 'Open Shortcuts on Mac once and retry.'; exit 1; fi
mkdir -p "$BUILD_DIR" "$SIGNED_DIR"
echo 'Instagram Gate — 3.4.0 recovery rebuild'
echo 'Reading ONLY the existing IG shortcuts, locally and read-only.'
echo 'No shortcut or automation will be deleted or modified by this program.'
# Optional unsigned sample provided in the root folder.
if [[ -f "$ROOT/IG Scriptable Sample.plist" ]]; then
  python3 "$ROOT/tools/prepare.py" --sample "$ROOT/IG Scriptable Sample.plist" --output "$BUILD_DIR"
else
  python3 "$ROOT/tools/prepare.py" --output "$BUILD_DIR"
fi
names=("IG · Launch" "IG · Open" "IG · Close" "IG · Expire")
# Never import partially signed builds.
for name in "${names[@]}"; do
  unsigned="$BUILD_DIR/$name.shortcut"
  signed="$SIGNED_DIR/$name.shortcut"
  /usr/bin/plutil -lint "$unsigned" >/dev/null
  echo "Signing: $name"
  /bin/rm -f "$signed"
  /usr/bin/shortcuts sign --mode anyone --input "$unsigned" --output "$signed"
  [[ -s "$signed" ]]
done
echo ''
echo 'All 4 shortcuts signed successfully.'
echo 'If Shortcuts offers Replace, select it. If it does not, remove the old IG shortcuts only now and import these signed files.'
echo 'The signed files will remain available in the signed folder.'
echo 'Press Enter to open them for import (Ctrl-C to stop after signing).'
read -r reply
for name in "IG · Open" "IG · Launch" "IG · Close" "IG · Expire"; do
  /usr/bin/open "$SIGNED_DIR/$name.shortcut"
  /bin/sleep 2
done
echo 'Done. Finish the Focus import questions and check the automation targets on iPhone.'
