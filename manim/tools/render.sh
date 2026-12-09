#!/usr/bin/env bash
# Render every Scene class in a script (in file order), concat to video.mp4, and make ONE contact sheet.
# Usage: tools/render.sh <script.py> [outdir] [--final] [--xfade SEC] [Scene ...]
#   --xfade  crossfade SEC between scenes (re-encodes); default 0 = hard cut
#   --final  → 1080p (fps from setup) (default is 480p15 preview, set by setup(preview=True) unless MM_FINAL=1)
# Needs: uv, ffmpeg. Manim is pulled by uv (Python 3.12) — nothing to install globally.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
script="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; shift
out="$(dirname "$script")"
if [[ "${1:-}" != "" && "${1:-}" != --* && "${1:-}" != S* ]]; then mkdir -p "$1"; out="$(cd "$1" && pwd)"; shift; fi
final=0; xf=0; scenes=(); next_xf=0
for a in "$@"; do
  if [[ $next_xf == 1 ]]; then xf="$a"; next_xf=0
  elif [[ "$a" == "--final" ]]; then final=1
  elif [[ "$a" == "--xfade" ]]; then next_xf=1
  else scenes+=("$a"); fi
done
mkdir -p "$out"; cd "$out"

# scene order = class order in the file
mapfile -t all < <(grep -oE '^class +[A-Za-z0-9_]+\((Scene|MovingCameraScene|ThreeDScene)\)' "$script" | sed -E 's/class +([A-Za-z0-9_]+).*/\1/')
[[ ${#scenes[@]} -eq 0 ]] && scenes=("${all[@]}")

uv run --no-project -p 3.12 python -I "$here/tools/style_lint.py" "$script" || { echo "style-lint FAILED — fix before rendering"; exit 1; }

export PYTHONPATH="$here/style" MM_FINAL=$final
uv run --no-project -p 3.12 --with manim --with pygments manim -v WARNING --progress_bar none --media_dir "$out/media" "$script" "${scenes[@]}"

: > concat.txt
for s in "${all[@]}"; do
  res=$([[ $final == 1 ]] && echo "*1080p*" || echo "*480p*")
  f=$(find media/videos -name "$s.mp4" -path "$res" -not -path "*partial*" -printf "%T@ %p\n" 2>/dev/null | sort -nr | head -1 | cut -d' ' -f2-)
  [[ -n "$f" ]] && echo "file '$f'" >> concat.txt
done
if awk -v x="$xf" 'BEGIN{exit !(x>0)}'; then
  # crossfade chain: [0][1]xfade -> v1, [v1][2]xfade -> v2 ... (re-encodes)
  mapfile -t files < <(sed -E "s/^file '(.*)'$/\1/" concat.txt)
  args=(); fc=""; off=0; prev="0:v"
  for f in "${files[@]}"; do args+=(-i "$f"); done
  for i in "${!files[@]}"; do
    d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "${files[$i]}")
    if (( i > 0 )); then fc+="[$prev][$i:v]xfade=transition=fade:duration=$xf:offset=$off[v$i];"; prev="v$i"; fi
    off=$(awk -v o="$off" -v d="$d" -v x="$xf" 'BEGIN{printf "%.4f", o + d - x}')
  done
  if (( ${#files[@]} > 1 )); then
    ffmpeg -v error -y "${args[@]}" -filter_complex "${fc%;}" -map "[$prev]" -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart video.mp4
  else
    ffmpeg -v error -y -i "${files[0]}" -c copy video.mp4
  fi
else
  ffmpeg -v error -y -f concat -safe 0 -i concat.txt -c copy -movflags +faststart video.mp4
fi
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
step=$(awk -v d="$dur" 'BEGIN{s=d/15; if(s<0.5)s=0.5; printf "%.2f", s}')
ffmpeg -v error -y -i video.mp4 -vf "fps=1/$step,scale=480:-1,tile=5x3" -frames:v 1 sheet.jpg
echo "OK video.mp4 (${dur}s) · sheet.jpg = 15 frames, one every ${step}s · $(wc -l < concat.txt) scenes"
