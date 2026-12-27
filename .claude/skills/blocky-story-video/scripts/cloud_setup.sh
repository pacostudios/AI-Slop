#!/bin/bash
# Tools for a Claude cloud session (Ubuntu, no graphics card). Run from the maker's folder:
#   bash .claude/skills/blocky-story-video/scripts/cloud_setup.sh             fonts and Python packages, about 150 MB
#   bash .claude/skills/blocky-story-video/scripts/cloud_setup.sh --voices    also the light Malayalam voices, 77 MB
set -u
SUDO=; [ "$(id -u)" = 0 ] || SUDO=sudo
fc-list :lang=ml | grep -q . || { $SUDO apt-get update -qq; $SUDO apt-get install -y -qq fontconfig fonts-noto-core >/dev/null; }
python3 -c "import numpy, scipy, av" 2>/dev/null || python3 -m pip install -q --break-system-packages numpy==2.5.5 scipy av==19.1.0 || python3 -m pip install -q numpy==2.5.5 scipy av==19.1.0
fc-list :lang=ml | grep -q . && echo "Malayalam font: ok" || echo "Malayalam font: MISSING, captions would be empty boxes"
python3 -c "import numpy, scipy, av; print('Python packages: ok')" || echo "Python packages: MISSING"
B=${BROWSER_PATH:-$(command -v google-chrome || command -v chromium || true)}; [ -n "$B" ] && echo "Browser: $B" || echo "Browser: MISSING, set BROWSER_PATH"
if [ "${1:-}" = --voices ]; then
  python3 -c "import piper_tts" 2>/dev/null || python3 -m pip install -q --break-system-packages "piper-tts>=1.9" || python3 -m pip install -q "piper-tts>=1.9"
  D=models/light; N=ml_IN-google-medium.onnx; U=https://huggingface.co/rhasspy/piper-voices/resolve/main/ml/ml_IN/google/medium; mkdir -p $D
  good() { echo "90df3ca12e95b2365ea656621682164859a75899b3cecf3ed5daea0875959f90  $D/$N" | sha256sum -c --status 2>/dev/null; }
  good || curl -fL --retry 3 -o $D/$N $U/$N; [ -s $D/$N.json ] || curl -fL --retry 3 -o $D/$N.json $U/$N.json
  good && echo "Light voices: ok ($D/$N)" || echo "Light voices: MISSING. Allow huggingface.co, *.huggingface.co and *.hf.co in the environment's network settings and start a new session, or attach the two files."
fi
