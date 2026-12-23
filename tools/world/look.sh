#!/bin/zsh
# look.sh <pack> <model> <out.png> [distance=25] [angle=30] [hour=13] [extra flags]: a picture of one model in the game's own renderer, on an empty plain. build/try wins over assets/packs when TRY=1.
cd "${0:A:h}/../.."; d=assets/packs; [[ -n $TRY ]] && d=build/try
NS_PACKS="$PWD/$d/$1.nsm" NS_SHOW=$2 python3 -I tools/world/slot.py gpu 2 "build/viewer/Neon Shuto.app/Contents/MacOS/Neon Shuto" --shot $3 --near $2 0 ${4:-25} ${5:-30} --hour ${6:-13} --size 1280 800 --t 1.6 --roam 0 --set traffic 0 ${@:7} 2>&1 | grep -i "error\|no model\|missing\|damaged"; [[ -s $3 ]]
