#!/bin/bash
# Bilder für den App Store: ios/store/bilder.sh <Zielordner>   (braucht Xcode und python3)
set -euo pipefail
ZIEL=$(mkdir -p "$1" && cd "$1" && pwd)
cd "$(dirname "$0")/.."
TMP=$(mktemp -d)
python3 -m venv "$TMP/venv" && "$TMP/venv/bin/pip" -q install pillow

geraet() {  # Muster für den Simulator, Name des Unterordners
  local id
  id=$(xcrun simctl list devices available -j | python3 -c '
import json, re, sys
d = [x for v in json.load(sys.stdin)["devices"].values() for x in v if re.fullmatch(sys.argv[1], x["name"])]
print(d[-1]["udid"])' "$1")
  xcrun simctl bootstatus "$id" -b > /dev/null
  xcrun simctl status_bar "$id" override --time 9:41 --batteryState charged --batteryLevel 100 \
    --cellularMode active --cellularBars 4 --wifiBars 3
  xcodebuild test -project Finanzplanung.xcodeproj -scheme Finanzplanung -destination "id=$id" \
    -derivedDataPath "$TMP/build" -resultBundlePath "$TMP/$2.xcresult" \
    -only-testing:FinanzplanungUITests/StoreBilder | grep -E "error: |Test Case|TEST"
  xcrun simctl status_bar "$id" clear
  xcrun xcresulttool export attachments --path "$TMP/$2.xcresult" --output-path "$TMP/$2"
  mkdir -p "$ZIEL/roh/$2"
  python3 - "$TMP/$2" "$ZIEL/roh/$2" <<'PY'
import json, shutil, sys
from pathlib import Path
von, nach = map(Path, sys.argv[1:])
for test in json.loads((von / "manifest.json").read_text()):
    for a in test["attachments"]:
        name = a["suggestedHumanReadableName"]
        if name[:2] in ("1-", "2-", "3-", "4-"):
            shutil.copy(von / a["exportedFileName"], nach / (name.split("_")[0] + ".png"))
PY
  "$TMP/venv/bin/python" store/rahmen.py "$ZIEL/roh/$2" "$ZIEL/$2"
}

geraet 'iPhone 1[678] Pro Max' gross
geraet 'iPhone 1[678] Pro' mittel
rm -rf "$TMP"
