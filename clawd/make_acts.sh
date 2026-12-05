#!/usr/bin/env bash
# Render the Clawd act library (clawd/kit/src/scenes/acts.js) to transparent webm clips in clawd/acts/.
# Each act is 8 s; acts.js plays them back to back in this order. Needs node, Chrome and ffmpeg.
# Usage: clawd/make_acts.sh [--soft-gl]      (--soft-gl on machines without a GPU; slow)
set -euo pipefail
cd "$(dirname "$0")/kit"
ACTS=(wave droop think read sleepy cheer)
LEN=8; FPS=24
[ -d node_modules ] || npm ci --silent
rm -rf out/acts && mkdir -p ../acts
node render.mjs --alpha --png --workers=4 --fps=$FPS --out=out/acts "$@"
for i in "${!ACTS[@]}"; do
  name=${ACTS[$i]}; start=$((i * LEN * FPS))
  # crop the 1920x1080 canvas to the character (x 400..1600, y 250..1080) and scale to 720 wide, keeping alpha
  ffmpeg -loglevel error -y -framerate $FPS -start_number $start -t $LEN -i out/acts/f%04d.png \
    -vf "crop=1200:830:400:250,scale=720:-2,fps=30" -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 32 -an \
    "../acts/clawd-$name.webm"
  echo "clawd/acts/clawd-$name.webm"
done
