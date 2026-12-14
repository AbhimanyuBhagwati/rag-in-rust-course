#!/bin/bash
set -eo pipefail
# Render all course lessons, four at a time.
cd "$(dirname "$0")/../.."
ls video/course/L*.py | xargs -P 4 -n 1 envs/tts/bin/python video/lib/film.py make
