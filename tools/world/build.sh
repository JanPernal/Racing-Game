#!/bin/zsh
# build.sh <pack> [names]: builds a model pack. With names (comma separated prefixes) only those are built, into build/try, for a quick look.
cd "${0:A:h}/../.."; B=${BLENDER:-/Volumes/Disk/SteamLibrary/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender}
python3 -I tools/world/slot.py blender 4 $B -b --factory-startup --python-exit-code 1 --python tools/world/$1.py ${2:+-- $2} 2>&1 | grep -v "^Blender \|^$\|Quit"; exit $pipestatus[1]
