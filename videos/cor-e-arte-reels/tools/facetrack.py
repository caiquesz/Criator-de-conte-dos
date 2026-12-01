"""Mede a posição da cabeça da pessoa ao longo do vídeo, a partir do recorte (cutout.src).

Uso: python tools/facetrack.py edits/<video>.json
Escreve assets/faces/<nome>.json: [{"t": s, "top": y, "chin": y, "x0": x, "x1": x}, ...] a cada 0,2 s, em px de
1080×1920, só dentro das janelas do recorte. O build.mjs usa isso para descer a legenda abaixo do queixo.
"""
import json
import os
import subprocess
import sys

import numpy as np

ROOT = __file__.rsplit("/tools/", 1)[0]
plan = json.load(open(sys.argv[1]))
cut = plan["cutout"]
name = os.path.splitext(os.path.basename(plan["video"]["src"]))[0]
dur = cut.get("dur") or cut.get("end")
wins = cut.get("windows") or [[0, dur]]
STEP = 0.2

# decodifica só a máscara, 4 fps a 270×480, de uma vez
raw = subprocess.run(
    ["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", f"{ROOT}/{cut['src']}",
     "-vf", f"fps={1 / STEP},scale=270:480,format=yuva420p,alphaextract,format=gray", "-f", "rawvideo", "-"],
    capture_output=True, check=True).stdout
frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 480, 270)

out = []
for i, f in enumerate(frames):
    t = round(i * STEP, 2)
    if not any(a <= t < b for a, b in wins):
        continue
    a = f > 128
    if a.sum() < 400:  # sem pessoa (ou só ruído)
        continue
    # a maior mancha por linha a partir do topo: cabeça = 22% de cima da silhueta
    rows = np.where(a.sum(1) > 6)[0]
    top, bot = rows.min(), rows.max()
    h = max(12, int((bot - top) * 0.22))
    head = a[top: top + h]
    hy, hx = np.where(head)
    # queixo: onde a silhueta alarga (ombros) abaixo da cabeça; usa o fim da faixa da cabeça como estimativa segura
    out.append({"t": t, "top": int(top * 4), "chin": int((top + h) * 4), "x0": int(hx.min() * 4), "x1": int(hx.max() * 4)})

os.makedirs(f"{ROOT}/assets/faces", exist_ok=True)
dst = f"{ROOT}/assets/faces/{name}.json"
json.dump(out, open(dst, "w"))
print(f"{len(out)} amostras -> {dst}")
