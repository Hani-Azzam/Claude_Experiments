#!/bin/sh
# frames -> island.mp4, island.gif
set -e; F="$1"; O="$(cd "$(dirname "$0")/.." && pwd)"
ffmpeg -v error -y -threads 2 -framerate 30 -i "$F/%04d.png" -vf "scale=720:720:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 17 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart "$O/island.mp4"
ffmpeg -v error -y -threads 2 -framerate 30 -i "$F/%04d.png" -vf "fps=12,scale=360:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160:stats_mode=single[p];[b][p]paletteuse=dither=none:new=1" -loop 0 "$O/island.gif"
ls -la "$O"/island.*
