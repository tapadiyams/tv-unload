#!/usr/bin/env bash
# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
# Builds the launcher APK with the Android SDK tools alone. No Gradle, no downloads.
set -euo pipefail
cd "$(dirname "$0")"

SDK="${ANDROID_HOME:?Set ANDROID_HOME to your Android SDK folder}"
JAR="$SDK/platforms/android-34/android.jar"
TOOLS="$SDK/build-tools/34.0.0"
KEYSTORE="${TV_UNLOAD_KEYSTORE:-$HOME/.tv-unload/debug.keystore}"
export TV_UNLOAD_KEY_PASS="${TV_UNLOAD_KEY_PASS:-android}"
[ -f "$JAR" ] || { echo "Missing SDK platform 34: $JAR" >&2; exit 1; }
[ -d "$TOOLS" ] || { echo "Missing build-tools 34.0.0: $TOOLS" >&2; exit 1; }

rm -rf build
mkdir -p build/gen build/classes build/dex "$(dirname "$KEYSTORE")"
"$TOOLS/aapt2" compile --dir res -o build/res.zip
"$TOOLS/aapt2" link -I "$JAR" --manifest AndroidManifest.xml --java build/gen \
    --min-sdk-version 26 --target-sdk-version 34 \
    --version-code 1 --version-name 0.1.0 -o build/base.apk build/res.zip
find src build/gen -name '*.java' > build/sources.txt
javac -Xlint:-options -source 11 -target 11 -encoding UTF-8 -classpath "$JAR" \
    -d build/classes @build/sources.txt
find build/classes -name '*.class' -print0 | \
    xargs -0 "$TOOLS/d8" --release --min-api 26 --lib "$JAR" --output build/dex
(cd build/dex && zip -q ../base.apk classes.dex)
"$TOOLS/zipalign" -f 4 build/base.apk build/aligned.apk

# The default key is for your own TV only. Use your own keystore to publish.
if [ ! -f "$KEYSTORE" ]; then
    keytool -genkeypair -keystore "$KEYSTORE" -alias tv-unload -keyalg RSA \
        -keysize 2048 -validity 10000 -dname "CN=TV Unload local build" \
        -storepass:env TV_UNLOAD_KEY_PASS -keypass:env TV_UNLOAD_KEY_PASS
fi
"$TOOLS/apksigner" sign --ks "$KEYSTORE" --ks-pass env:TV_UNLOAD_KEY_PASS \
    --out build/tv-unload.apk build/aligned.apk
echo "Built launcher/build/tv-unload.apk"
