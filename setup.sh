#!/bin/bash
# What you need to render the films again: the voice model (337 MB) and a Python environment. Needs uv and ffmpeg.
set -eo pipefail
cd "$(dirname "$0")"; mkdir -p video/voice video/build video/out/course
[ -d envs/tts ] || { uv venv --python 3.12 envs/tts; uv pip install --python envs/tts/bin/python kokoro-onnx soundfile skia-python numpy scipy matplotlib faster-whisper; }
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s video/voice/$f ] || curl -fL --retry 5 --progress-bar -o video/voice/$f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done
echo "ready: envs/tts/bin/python video/lib/film.py make video/course/L30.py"
