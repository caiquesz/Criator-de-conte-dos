#!/usr/bin/env bash
# Prepara o kit de edicao num ambiente novo: dependencias python, fontes (Google Fonts, licenca OFL) e SFX.
set -e
cd "$(dirname "$0")"
pip install -q faster-whisper fonttools numpy opencv-python-headless matplotlib
mkdir -p fonts
curl -sSL --retry 3 -o "fonts/Manrope[wght].ttf" "https://raw.githubusercontent.com/google/fonts/main/ofl/manrope/Manrope%5Bwght%5D.ttf"
curl -sSL --retry 3 -o "fonts/Lora[wght].ttf" "https://raw.githubusercontent.com/google/fonts/main/ofl/lora/Lora%5Bwght%5D.ttf"
curl -sSL --retry 3 -o fonts/InstrumentSerif-Regular.ttf "https://raw.githubusercontent.com/google/fonts/main/ofl/instrumentserif/InstrumentSerif-Regular.ttf"
python3 -I make_fonts.py && rm -f "fonts/Manrope[wght].ttf" "fonts/Lora[wght].ttf"
python3 -I make_sfx.py
mkdir -p ~/.fonts && cp fonts/*.ttf ~/.fonts/ && fc-cache -f >/dev/null
echo "kit pronto"
