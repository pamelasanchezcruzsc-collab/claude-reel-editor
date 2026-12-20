#!/usr/bin/env bash
# Rebuilds Pamela's reel-editor setup in a fresh container from this repo. Safe to re-run.
set -uo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p ~/.claude/skills ~/reels/assets/stickers ~/reels/fonts ~/.cache/reels
cp -r "$R/skills/reel-editor" ~/.claude/skills/
E=~/.claude/skills/reel-editor/engine; mkdir -p "$E"
if [ ! -s "$E/gsap.min.js" ]; then (cd /tmp && npm pack gsap@3.13.0 -q >/dev/null 2>&1 && tar xzf gsap-3.13.0.tgz && cp package/dist/gsap.min.js "$E/gsap.min.js"); fi
bash ~/.claude/skills/reel-editor/scripts/setup_engine.sh 2>&1 | grep -v "^note:" || true
B="$R/brand/pamela-accion-ugc"; cp "$B/brand.json" "$B/brand.md" ~/reels/; cp "$B"/fonts/*.ttf ~/reels/fonts/; cp "$B"/stickers/*.png ~/reels/assets/stickers/
cp "$R"/tools/estudio/estudio_seed.py "$R"/tools/estudio/estudio_ids.json ~/reels/ 2>/dev/null || true
python3 -c "import sherpa_onnx" 2>/dev/null || pip install -q sherpa-onnx soundfile 2>&1 | grep -v WARNING
A=https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models
cd ~/.cache/reels
[ -s parakeet-v3/tokens.txt ] || { curl -sSfL $A/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2 | tar xj && mv sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8 parakeet-v3; }
[ -s sherpa-onnx-whisper-turbo/turbo-tokens.txt ] || curl -sSfL $A/sherpa-onnx-whisper-turbo.tar.bz2 | tar xj
CH=$(ls -d /opt/pw-browsers/chromium-*/chrome-linux*/chrome 2>/dev/null | head -1); echo "export PUPPETEER_EXECUTABLE_PATH=$CH" > ~/reels/env.sh
echo "restore done (chrome: $CH)"
