"""A música do "Bioestimulador": desde a 4ª versão a "Bossa Antigua" (Kevin MacLeod, CC BY 4.0; na 2ª e na 3ª, a
"Airport Lounge", a do Verão), **abafada no
P&B** (um passa-baixas de 2 polos duas vezes em 450 Hz, entrando em 0,15 s no corte do P&B e saindo em 0,08 s quando a
cor volta). O problema soa por trás de uma parede; a solução ("O que existe é o estímulo") volta limpa.
Só a música muda; a voz e os efeitos não passam por aqui.

Uso: python3 preparar_musica.py   (escreve assets/musica/bossa-bio.mp3, que o plano usa como trilha)
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI))
from montar_video import FPS, PB, TOTAL  # noqa: E402

TAXA = 48000
M = AQUI / "assets" / "musica"


def pcm(arq, filtro="anull"):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-af", filtro, "-ac", "2", "-ar", str(TAXA),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


ORIGEM, SAIDA = M / "Bossa_Antigua.mp3", M / "bossa-bio.mp3"   # incompetech.com/music/royalty-free
limpa = pcm(ORIGEM)
abafada = pcm(ORIGEM, "lowpass=f=450,lowpass=f=450")
n = min(len(limpa), len(abafada), int((TOTAL / FPS + 1) * TAXA))
limpa, abafada = limpa[:n], abafada[:n]
mistura = np.zeros(n, np.float32)
a, b = int(PB[0] / FPS * TAXA), int(PB[1] / FPS * TAXA)
ra, rb = int(0.15 * TAXA), int(0.08 * TAXA)
mistura[a:b] = 1
mistura[a:a + ra] = np.linspace(0, 1, ra)
mistura[b - rb:b] = np.linspace(1, 0, rb)
saida = limpa * (1 - mistura[:, None]) + abafada * mistura[:, None]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(TAXA), "-ac", "2", "-i", "-",
                "-c:a", "libmp3lame", "-b:a", "320k", str(SAIDA)], input=saida.astype(np.float32).tobytes(),
               check=True)
print(f"ok: {SAIDA} (abafada de {PB[0] / FPS:.2f} a {PB[1] / FPS:.2f} s)")
