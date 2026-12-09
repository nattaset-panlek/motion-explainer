#!/usr/bin/env bash
# Study a reference video (how this skill was built): contact sheets + transcript.
# Usage: tools/study-video.sh <video> <outdir> [model=small]   (model: tiny|base|small|medium; add .en for English-only)
# Needs: ffmpeg, uv (Python 3.12 is pulled automatically). Transcript is "[sec] text" lines — read it, not the audio.
set -euo pipefail
v="$1"; o="$2"; model="${3:-small}"
mkdir -p "$o"
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$v")
step=$(awk -v d="$dur" 'BEGIN{s=int(d/36); if(s<1)s=1; print s}')   # ~3 sheets of 12 frames total
ffmpeg -v error -y -i "$v" -vf "fps=1/$step,scale=480:-1,tile=4x3" "$o/sheet_%02d.jpg"
ffmpeg -v error -y -i "$v" -ac 1 -ar 16000 "$o/audio.wav"
here="$(cd "$(dirname "$0")" && pwd)"
uv run --no-project -p 3.12 --with faster-whisper python -I "$here/transcribe.py" "$model" "$o/audio.wav" > "$o/transcript.txt"
rm -f "$o/audio.wav"
echo "frames every ${step}s → $o/sheet_*.jpg ; transcript → $o/transcript.txt ($(wc -l < "$o/transcript.txt") lines)"
