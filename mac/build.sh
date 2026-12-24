#!/bin/bash
# build.sh [test]: makes out/Wapas.app for Apple and Intel Macs, and Wapas.dmg. "test" makes a self-checking copy instead.
set -e; cd "$(dirname "$0")"; N=${1:-out}; A=$N/Wapas.app/Contents; mkdir -p $A/MacOS $A/Resources/web $N/icon.iconset
[ -f icon.png ] || node icon.mjs "$PWD"
for s in 16 32 128 256 512; do sips -z $s $s icon.png --out $N/icon.iconset/icon_${s}x$s.png >/dev/null; sips -z $((s*2)) $((s*2)) icon.png --out $N/icon.iconset/icon_${s}x$s@2x.png >/dev/null; done; iconutil -c icns $N/icon.iconset -o $A/Resources/AppIcon.icns
rsync -a --exclude sw.js --exclude .DS_Store ../app/ $A/Resources/web/; cp Info.plist $A/
D=; [ "$N" = test ] && D="-D TEST" && plutil -replace CFBundleIdentifier -string app.vercel.wapas.test $A/Info.plist
for a in arm64 x86_64; do swiftc -O -swift-version 5 $D -target $a-apple-macos13.0 main.swift -o $N/$a & done; wait
lipo -create $N/arm64 $N/x86_64 -output $A/MacOS/Wapas; codesign --force --sign - --entitlements Wapas.entitlements --options runtime $N/Wapas.app; codesign --verify --strict $N/Wapas.app
[ "$N" = test ] || { mkdir -p $N/dmg; ditto $N/Wapas.app $N/dmg/Wapas.app; ln -sfn /Applications $N/dmg/Applications; hdiutil create -quiet -ov -volname Wapas -srcfolder $N/dmg -format UDZO $N/Wapas.dmg; }
echo built $N
