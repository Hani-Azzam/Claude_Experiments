#!/bin/sh
# frames -> mp4, gif
cd "$(dirname "$0")/.."
ffmpeg -y -loglevel error -framerate 30 -i work/frames/%04d.png -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "scale=out_color_matrix=bt709:out_range=tv" -movflags +faststart ice-dragon.mp4
W=${1:-440}
ffmpeg -y -loglevel error -i ice-dragon.mp4 -vf "select='not(mod(n,2))',setpts=N/15/TB,scale=$W:$W:flags=lanczos,split[a][b];[a]palettegen=max_colors=256:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" -r 15 -loop 0 ice-dragon.gif
ls -la ice-dragon.mp4 ice-dragon.gif
