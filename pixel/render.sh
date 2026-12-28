#!/usr/bin/env bash
# Render an episode in parallel parts and join it with its soundtrack: render.sh cocaine out.mp4
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); name=$1; out=$2; tmp=$(mktemp -d)
python3 "$here/sound_$name.py" "$tmp/s.wav" & pids=($!)
cuts=(${CUTS:-0 3.8 13 22.2 31.8 38.4 46.6 52 99})
for ((i = 0; i < ${#cuts[@]} - 1; i++)); do
  node "$here/$name.mjs" --part "${cuts[i]}" "${cuts[i + 1]}" "$tmp/$i.mp4" & pids+=($!); echo "file $tmp/$i.mp4" >> "$tmp/list"
done
for p in "${pids[@]}"; do wait "$p"; done
ffmpeg -v error -y -f concat -safe 0 -i "$tmp/list" -i "$tmp/s.wav" -c:v copy -c:a aac -b:a 256k -aac_tns 0 -aac_pns 0 -shortest -movflags +faststart "$out"
rm -r "$tmp"
