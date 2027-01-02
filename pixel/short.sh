#!/usr/bin/env bash
# Build a finished short, title card and loop included, small enough to post: short.sh trauma sound.(wav|mp4) out.mp4
# The sound is the output of sound_card.py, or an earlier finished video whose soundtrack is kept. Set MB for another file size,
# and TAIL to the start of the last shot when its scenery scrolls (trauma: the drive), because the loop shifts that shot in time.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); name=$1; sound=$2; out=$3; tmp=$(mktemp -d); trap 'rm -r "$tmp"' EXIT
dur=$(node --input-type=module -e "process.argv.splice(1, 0, 'x'); console.log((await import('$here/$name.mjs')).DUR)")
card=$(python3 -c "import json, os; f = os.environ.get('RETIME'); print(round(3600 / (json.load(open(f))['bpm'] if f else 128)))")  # frames in the title card: two beats
python3 - "$dur" "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$sound")" "$card" <<'PY' || exit 1
import sys
want, got = float(sys.argv[1]) + int(sys.argv[3]) / 30, float(sys.argv[2])
if abs(want - got) > 0.1: sys.exit(f"the sound is {got:.2f} s but the picture is {want:.2f} s: they were made for different versions")
PY
export THREADS=1; step=${STEP:-6}
jobs=("node $here/loopcard.mjs $name --head 3 $tmp/000.mp4") ; i=1
last=${TAIL:-$(python3 -c "import math; print(math.floor($dur) - 3)")}
while read -r a b; do jobs+=("node $here/$name.mjs --part $a $b $tmp/$(printf %03d $i).mp4"); i=$((i + 1)); done < <(python3 -c "
a, z = 3.0, float($last)
while a < z: print(a, min(a + $step, z)); a += $step")
jobs+=("node $here/loopcard.mjs $name --tail $last $tmp/999.mp4")
printf '%s\n' "${jobs[@]}" | xargs -P "$(nproc)" -I{} bash -c '{}'
for f in "$tmp"/???.mp4; do echo "file $f"; done > "$tmp/list"
secs=$(python3 -c "print($dur + $card / 30)"); rate=$(python3 -c "print(min(12000, int(${MB:-88} * 8000 / $secs - 330)))")
v="-c:v libx264 -preset medium -b:v ${rate}k -maxrate $((rate * 2))k -bufsize $((rate * 3))k -passlogfile $tmp/log -pix_fmt yuv420p -colorspace bt709"
ffmpeg -v error -y -f concat -safe 0 -i "$tmp/list" $v -pass 1 -an -f null /dev/null
if [[ $sound == *.wav ]]; then a="-c:a aac -b:a 320k -aac_tns 0 -aac_pns 0"; else a="-c:a copy"; fi
ffmpeg -v error -y -f concat -safe 0 -i "$tmp/list" -i "$sound" -map 0:v -map 1:a $v -pass 2 $a -movflags +faststart "$out"
want=$(python3 -c "print(int($dur * 30 + 0.5) + $card)"); got=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$out")
[[ $want == "$got" ]] || { echo "expected $want frames, got $got: the loop would jump" >&2; exit 1; }
