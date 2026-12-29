#!/bin/bash
# Render rooms to near-lossless clips, resuming where a previous run stopped. Usage: render.sh pins chess ...
cd "$(dirname "$0")"; export FB_WORK=${FB_WORK:-$HOME/.cache/framebreak}; mkdir -p "$FB_WORK/clips"
for r in "$@"; do
  "$FB_WORK/venv/bin/python" "$([ -f clips/$r.py ] && echo clips || echo rooms)/$r.py" film 2>&1 | grep -E 'Error|frames,' | grep -v HIP
  [ "$(ls "$FB_WORK/frames/$r" | wc -l)" = 240 ] || { echo "$r is incomplete"; continue; }
  "$FB_WORK/ffmpeg" -v error -y -framerate 30 -i "$FB_WORK/frames/$r/%04d.png" -c:v libx264 -crf 8 -preset fast -pix_fmt yuv444p "$FB_WORK/clips/$r.mp4" && rm -r "$FB_WORK/frames/$r" && echo "$r done $(date +%T)"
done
