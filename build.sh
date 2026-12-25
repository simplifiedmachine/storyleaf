#!/bin/bash
# Builds a signed APK (for sideloading) and a signed AAB (for Google Play).
# Usage: KEYSTORE=/path/release.p12 KEY_ALIAS=storyleaf KEY_PASS=... ./build.sh
set -e
cd "$(dirname "$0")"
: "${KEYSTORE:?set KEYSTORE to your .p12 keystore}"; : "${KEY_ALIAS:?}"; : "${KEY_PASS:?}"
V=$(python3 -c "import json;print(json.load(open('app.json'))['versionName'])")
mkdir -p out
python3 tools/build.py            # stories + glossaries -> app/data.js and tools/jobs.json
python3 tools/render_audio.py 0 1 # records any missing sentence/word audio into app/audio
APP_CONFIG=app.json python3 android/typecheck.py | tee /dev/stderr | grep -q "typecheck OK"
APP_CONFIG=app.json python3 android/build.py out/app.apk app android/icon.png
android/make_aab.sh out/app.apk.unsigned out/storyleaf-$V.aab "$KEYSTORE" "$KEY_ALIAS" "$KEY_PASS"
# Sideload APK: built from the bundle the same way Google Play does (aligned, APK Signature Scheme v2/v3).
# Apps targeting Android 11+ will not install with v1 (jar) signing alone.
rm -f out/storyleaf-$V.apks
java -jar "${BUNDLETOOL:-/home/claude/tools/bundletool.jar}" build-apks --bundle=out/storyleaf-$V.aab --output=out/storyleaf-$V.apks --mode=universal \
  --aapt2="${AAPT2:-/home/claude/tools/bt/linux/aapt2}" --ks="$KEYSTORE" --ks-pass=pass:"$KEY_PASS" --ks-key-alias="$KEY_ALIAS" --key-pass=pass:"$KEY_PASS"
unzip -p out/storyleaf-$V.apks universal.apk > out/storyleaf-$V.apk && rm out/storyleaf-$V.apks
echo "Built out/storyleaf-$V.apk (sideload) and out/storyleaf-$V.aab (Google Play)"
