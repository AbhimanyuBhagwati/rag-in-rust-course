#!/bin/bash
# Render every 3D clip. Finished frames are kept, so this can be stopped and started again.
cd "$(dirname "$0")/../.."; B=~/Applications/Blender.app/Contents/MacOS/Blender; mkdir -p video/build/clips
go() { while [ $# -gt 0 ]; do $B -b --factory-startup -P video/course/clips.py -- $1 $2 $3 > video/build/clips/$1_$2.log 2>&1 || echo "FAIL $1"; echo "done $1 $2 $(date +%T)"; shift 3; done; }
go robot 0 50 valley 0 240 hnsw 0 460 attn 0 260 memory 0 420 & go sphere 0 360 acl 0 480 kv 0 360 border 0 400 & wait; ls video/build/clips/*/ | wc -l
