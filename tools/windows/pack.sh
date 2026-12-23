#!/bin/zsh
# pack.sh art.bin: puts the Windows version together in build/. Build it first (docs/state.md, "Windows"); art.bin comes from the Mac game: "Neon Shuto" --export art.bin
set -e; cd "${0:A:h}/../.."; N="Neon Shuto Windows"; O="build/$N"; rm -rf "$O" "build/$N.zip"; mkdir -p "$O/data/map"
cp "build/windows/Neon Shuto.exe" "$O/"; sed $'s/$/\r/' "tools/windows/READ ME.txt" > "$O/READ ME.txt"; cp shaders/basic.hlsl assets/models.nsm "$O/data/"; cp assets/map/map.bin "$O/data/map/"; cp -R assets/packs "$O/data/packs"; cp "$1" "$O/data/art.bin"
find "$O" \( -name '.DS_Store' -o -name '._*' \) -delete; cd build; COPYFILE_DISABLE=1 zip -q -r -X "$N.zip" "$N"; ls -la "$N.zip"
