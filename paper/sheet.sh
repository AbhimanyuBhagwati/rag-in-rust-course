#!/bin/bash
# Contact sheet of a PDF: sheet.sh file.pdf out.png [dpi] [cols]
T=$(mktemp -d); pdftoppm -r ${3:-80} -png "$1" $T/p; N=$(ls $T | wc -l); C=${4:-4}; R=$(( (N + C - 1) / C )); ffmpeg -y -loglevel error -pattern_type glob -i "$T/p-*.png" -vf "tile=${C}x${R}:padding=8:color=gray" -frames:v 1 "$2"
