#!/bin/bash
# Run world.py in Blender without opening a window.
R="$(cd "$(dirname "$0")/../.." && pwd)"; exec ~/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P "$R/video/lesson/world.py" -- "$@"
