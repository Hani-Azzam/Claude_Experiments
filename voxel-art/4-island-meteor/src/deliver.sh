#!/bin/sh
# sh deliver.sh <framesDir> [crf]   Joins 1800 frames with ../audio/mix.wav: ../island-meteor.mp4 and the smaller ../island-meteor-phone.mp4
set -e
F="$(cd "$1" && pwd)"; cd "$(dirname "$0")/.."; CRF="${2:-19}"; T="${TMPDIR:-/tmp}/passlog-$$"
V="-pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
A="-c:a aac -b:a 256k -ar 48000 -ac 2 -t 60 -movflags +faststart"
IN="-framerate 30 -i $F/%05d.png"
ffmpeg -v error -y $IN -i audio/mix.wav -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -profile:v high -preset slow -crf "$CRF" -maxrate 14M -bufsize 24M $V $A island-meteor.mp4
S="scale=720:1280:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p"   # the phone copy: two passes at a fixed size, about 21 MB
ffmpeg -v error -y $IN -vf "$S" -c:v libx264 -profile:v high -preset slow -b:v 2450k -maxrate 6M -bufsize 8M -pass 1 -passlogfile "$T" $V -an -f null /dev/null
ffmpeg -v error -y $IN -i audio/mix.wav -map 0:v -map 1:a -vf "$S" -c:v libx264 -profile:v high -preset slow -b:v 2450k -maxrate 6M -bufsize 8M -pass 2 -passlogfile "$T" $V $A island-meteor-phone.mp4
rm -f "$T"*; ls -l island-meteor.mp4 island-meteor-phone.mp4
