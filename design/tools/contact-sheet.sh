#!/usr/bin/env bash
# Render a contact sheet of a video so continuity/morphs can be reviewed in ONE image read
# (far cheaper in tokens than many single frames).
# Usage: tools/contact-sheet.sh <video> [every_n_seconds=1] [cols=5] [rows=3] [outdir=./sheets]
set -euo pipefail
v="$1"; n="${2:-1}"; c="${3:-5}"; r="${4:-3}"; o="${5:-./sheets}"
mkdir -p "$o"
ffmpeg -v error -y -i "$v" -vf "fps=1/$n,scale=480:-1,tile=${c}x${r}" "$o/sheet_%02d.jpg"
ls "$o"/sheet_*.jpg
