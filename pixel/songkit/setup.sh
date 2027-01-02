#!/usr/bin/env bash
# One-time setup of the soundtrack maker (about 3 minutes): bash pixel/songkit/setup.sh [folder]   then run things with FOLDER/bin/python
# Needs python 3.10 or newer, node and ffmpeg. The models come with the packages from PyPI and npm.
set -euo pipefail
home=${1:-${SONGKIT_HOME:-$HOME/.songkit}}; mkdir -p "$home"
[[ -x $home/bin/python ]] || python3 -m venv "$home"
"$home/bin/python" -c "import torch" 2>/dev/null || "$home/bin/pip" -q install torch || exit 1
"$home/bin/pip" -q install numpy scipy soundfile "librosa>=0.10" pyloudnorm mido torchcrepe onnxruntime pretty_midi mir_eval resampy scikit-learn typing_extensions
"$home/bin/pip" -q install --no-deps basic-pitch
[[ -f $home/node_modules/demucs/dist/cli.js ]] || npm --silent --prefix "$home" install demucs
"$home/bin/python" -c "import librosa, torchcrepe, pyloudnorm, mido, basic_pitch" && echo "ready: $home/bin/python"
