#!/bin/bash
# usage: make_aab.sh unsigned.apk out.aab keystore alias pass
set -e
APK=$(readlink -f $1); OUT=$(readlink -f $2); KS=$(readlink -f $3); AL=$4; PW=$5
T=$(mktemp -d)
${AAPT2:-/home/claude/tools/bt/linux/aapt2} convert --output-format proto -o $T/proto.apk $APK
mkdir -p $T/base/manifest $T/base/dex && cd $T/base
unzip -q $T/proto.apk; rm -f classes.dex; rm -rf META-INF
mv AndroidManifest.xml manifest/
unzip -q -j $APK classes.dex -d dex/
zip -q -r -0 $T/base.zip . -i 'assets/*.ogg' 'assets/*.mp3' 'assets/*.woff2'
zip -q -r $T/base.zip . -x 'assets/*.ogg' 'assets/*.mp3' 'assets/*.woff2'
cd - >/dev/null
cat > $T/config.json <<J
{"compression":{"uncompressedGlob":["assets/**/*.ogg","assets/**/*.mp3","assets/**/*.woff2"]}}
J
rm -f $OUT
java -jar ${BUNDLETOOL:-/home/claude/tools/bundletool.jar} build-bundle --modules=$T/base.zip --config=$T/config.json --output=$OUT 2>&1 | grep -v "Picked up" || true
jarsigner -keystore $KS -storepass $PW -sigalg SHA256withRSA -digestalg SHA-256 $OUT $AL >/dev/null 2>&1 || true
jarsigner -verify $OUT 2>&1 | grep -v "Picked up" | head -1 || true
java -jar ${BUNDLETOOL:-/home/claude/tools/bundletool.jar} validate --bundle=$OUT 2>&1 | grep -v "Picked up" | head -3 || true
rm -rf $T
