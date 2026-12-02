#!/usr/bin/env bash
# Baixa os assets que NÃO ficam no repositório por causa da licença:
#  - fonte Oblisk (Maikohatta) — grátis só para uso pessoal; uso comercial exige licença
#  - efeitos sonoros Mixkit (licença livre, mas não pode redistribuir os arquivos soltos)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p assets sfx _tmp

# fonte Oblisk (1001fonts)
curl -sSL -o _tmp/oblisk.zip https://www.1001fonts.com/download/oblisk.zip
unzip -o -q _tmp/oblisk.zip -d _tmp/oblisk
cp _tmp/oblisk/OBLISK.otf assets/OBLISK.otf

# SFX Mixkit: pops, cliques e whoosh
mk() { curl -sSL -o "_tmp/$1.mp3" "https://assets.mixkit.co/active_storage/sfx/$1/$1-preview.mp3"; }
for id in 3005 2925 1119 2858 1492 1489; do mk $id; done
ff() { ffmpeg -v error -y "$@"; }
ff -i _tmp/3005.mp3 -af "atrim=0:0.18,afade=t=out:st=0.14:d=0.04,aresample=48000" -ac 2 sfx/pop.wav
ff -i _tmp/2925.mp3 -af "atrim=0:0.15,afade=t=out:st=0.11:d=0.04,aresample=48000" -ac 2 sfx/pop_soft.wav
ff -i _tmp/1119.mp3 -af "atrim=0.125:0.33,afade=t=in:d=0.003,afade=t=out:st=0.16:d=0.04,aresample=48000" -ac 2 sfx/click.wav
ff -i _tmp/2858.mp3 -af "atrim=0.025:0.16,afade=t=in:d=0.003,afade=t=out:st=0.1:d=0.035,aresample=48000" -ac 2 sfx/tick.wav
ff -i _tmp/1492.mp3 -af "aresample=48000" -ac 2 sfx/whoosh.wav
ff -i _tmp/1489.mp3 -af "atrim=0.3:1.3,afade=t=in:d=0.1,afade=t=out:st=0.7:d=0.3,aresample=48000" -ac 2 sfx/swish.wav

# SFX do vídeo "prova do Detran": papel, lápis, marcador, relógio
mkdir -p prova_detran/sfx
for id in 2380 2376 2996 2382 166 2998 1059; do mk $id; done
P=prova_detran/sfx
ff -i _tmp/2380.mp3 -af "atrim=0.10:0.90,afade=t=out:st=0.6:d=0.2,aresample=48000" -ac 2 $P/papel_desliza.wav
ff -i _tmp/2376.mp3 -af "atrim=0:0.85,afade=t=in:d=0.03,afade=t=out:st=0.7:d=0.15,volume=4.5,aresample=48000" -ac 2 $P/lapis.wav
ff -i _tmp/2996.mp3 -af "atrim=0:0.9,afade=t=out:st=0.6:d=0.3,aresample=48000" -ac 2 $P/amassar.wav
ff -i _tmp/2382.mp3 -af "atrim=0:1.2,afade=t=out:st=0.9:d=0.3,volume=2.2,aresample=48000" -ac 2 $P/amassar2.wav
ff -i _tmp/166.mp3 -af "aresample=48000" -ac 2 $P/whoosh_curto.wav
ff -i _tmp/2998.mp3 -af "atrim=0:0.45,afade=t=out:st=0.3:d=0.15,aresample=48000" -ac 2 $P/marcador.wav
ff -i _tmp/1059.mp3 -af "atrim=0.05:1.45,afade=t=out:st=1.15:d=0.25,aresample=48000" -ac 2 $P/relogio.wav

# SFX + trilha do vídeo "Promoção de Natal — Lara"
mkdir -p natal_lara/sfx; N=natal_lara/sfx
for id in 939 2988 2350 3082 871 265; do mk $id; done
curl -sSL -o _tmp/m862.mp3 https://assets.mixkit.co/music/862/862.mp3   # "Christmas Gifts"
ff -i _tmp/939.mp3 -af "atrim=0:1.9,afade=t=out:st=1.4:d=0.5,aresample=48000" -ac 2 $N/sino_natal.wav
ff -i _tmp/2988.mp3 -af "atrim=0:1.4,afade=t=out:st=1.0:d=0.4,aresample=48000" -ac 2 $N/natal_revela.wav
ff -i _tmp/2350.mp3 -af "atrim=0:1.3,afade=t=out:st=0.9:d=0.4,aresample=48000" -ac 2 $N/brilho.wav
ff -i _tmp/3082.mp3 -af "atrim=0:1.0,afade=t=out:st=0.6:d=0.4,aresample=48000" -ac 2 $N/poof.wav
ff -i _tmp/871.mp3 -af "atrim=0.1:0.9,afade=t=out:st=0.6:d=0.2,aresample=48000" -ac 2 $N/brilho_curto.wav
ff -i _tmp/265.mp3 -af "atrim=0.12:0.7,afade=t=out:st=0.45:d=0.13,aresample=48000" -ac 2 $N/grampeador.wav
ff -i _tmp/m862.mp3 -af "atrim=6.0:36.0,afade=t=in:d=0.08,aresample=48000" -ac 2 $N/musica.wav
cp sfx/{pop,pop_soft,click,tick,swish,whoosh}.wav $N/
python3 - "$N/carimbo.wav" <<'PY'
import sys, wave, numpy as np   # batida grave sintetizada (carimbo)
sr = 48000; t = np.arange(int(0.35 * sr)) / sr
f = 95 * np.exp(-t * 9) + 45
x = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 14) * 0.9 + np.random.default_rng(1).normal(0, 1, len(t)) * np.exp(-t * 60) * 0.35
x = x / np.abs(x).max() * 0.9; st = np.stack([x, x], 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st * 32767).astype(np.int16).tobytes())
PY
rm -rf _tmp
echo "assets ok"
