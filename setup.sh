#!/bin/bash
# Fresh-session setup for the factory (run from repo root)
set -e
pip install --break-system-packages -q kokoro-onnx soundfile numpy pillow playwright 2>&1 | tail -1
mkdir -p /home/claude/tts && cp -n tts/* /home/claude/tts/
mkdir -p /home/claude/pn3d && cp -r factory/* /home/claude/pn3d/ && cd /home/claude/pn3d && npm install three@0.160.0 --silent
echo "setup done; serve with: cd /home/claude/pn3d && python3 -m http.server 8123 &"
