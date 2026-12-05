#!/usr/bin/env bash
# The Cart move test beside the reference, frame for frame: top row = the reference, the row under it = ours.
# The number on a tile is the REFERENCE frame; ours is that number minus 52.
#   bash compare.sh        -> out/REF_CART_vs_a..d.jpg (ref frames 52-66, 68-82, 84-98, 100-114), out/ref_cart_side.mp4 (both playing)
cd "$(dirname "$0")"; REF="../../../cartoon-short/Reference videos (2 channels)/How One Cart Stopped an Entire Army.mp4"; F="C\:/Windows/Fonts/arialbd.ttf"
row() { # $1 input, $2 first frame in that file, $3 number to add for the label, $4 out
  ffmpeg -v error -y -i "$1" -vf "drawtext=fontfile='$F':text='%{eif\:n+$3\:d}':x=20:y=20:fontsize=90:fontcolor=white:box=1:boxcolor=black@0.6,select='between(n\,$2\,$2+14)*not(mod(n-$2\,2))',scale=320:569,tile=8x1" -frames:v 1 "$4"; }
for part in "a 52" "b 68" "c 84" "d 100"; do set -- $part
  row "$REF" $2 0 out/_r.jpg; row out/ref_cart.mp4 $(($2-52)) 52 out/_m.jpg
  ffmpeg -v error -y -i out/_r.jpg -i out/_m.jpg -filter_complex vstack out/REF_CART_vs_$1.jpg; done
ffmpeg -v error -y -ss 1.7333 -t 2.3667 -i "$REF" -i out/ref_cart.mp4 -filter_complex "[0:v]scale=540:960[a];[a][1:v]hstack" -an -c:v libx264 -pix_fmt yuv420p -crf 18 out/ref_cart_side.mp4
rm -f out/_r.jpg out/_m.jpg; ls out/REF_CART_vs_*.jpg out/ref_cart_side.mp4
