"""Limpa o recorte da pessoa (saída do `hyperframes remove-background`) para o texto poder passar por trás da cabeça.

Uso: python tools/refine_matte.py edits/<video>.json recorte.webm INICIO FIM
Escreve assets/cutout/<nome>-gancho.webm (VP9 com transparência, do segundo 0 até FIM; antes de INICIO, transparente).

O que corrige (o "bug do recorte" que o cliente viu):
- pedaço do fundo grudado na cabeça (pompom de almofada, estampa): acima do pescoço, só fica o que está dentro de
  uma elipse em volta do rosto (cabeça + cabelo), medida a cada quadro pelo detector de rosto (assets/faces, de
  tools/faces.py);
- fundo de cor forte grudado no cabelo (pompom vermelho): fora do rosto e acima do pescoço, sai;
- borda dura: o alfa é suavizado (desfoque de ~1,2 px);
- cor: a imagem do recorte é a do vídeo original, pixel a pixel, para não aparecer emenda.
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

ROOT = __file__.rsplit("/tools/", 1)[0]
plan = json.load(open(sys.argv[1]))
cut_src, t0, t1 = sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
src = f"{ROOT}/{plan['video']['src']}"
name = os.path.splitext(os.path.basename(plan["video"]["src"]))[0]
W, H, FPS = 1080, 1920, 30
faces = json.load(open(f"{ROOT}/assets/faces/{name}.json"))


def read(cmd, ch):
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W, ch) if ch > 1 else np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W)


alpha = read(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", cut_src, "-t", f"{t1:.3f}", "-vf", f"fps={FPS},alphaextract,format=gray",
              "-f", "rawvideo", "-"], 1)
rgb = read(["ffmpeg", "-v", "error", "-i", src, "-t", f"{t1:.3f}", "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], 3)
n = min(len(alpha), len(rgb))


def face_at(t):
    """Caixa do rosto (x, y, w, h) no instante t, interpolada entre as amostras de 0,1 s."""
    near = sorted(faces, key=lambda f: abs(f["t"] - t))[:2]
    if not near or abs(near[0]["t"] - t) > 0.35:
        return None
    if len(near) == 2 and near[0]["t"] != near[1]["t"] and min(near[0]["t"], near[1]["t"]) <= t <= max(near[0]["t"], near[1]["t"]):
        a, b = sorted(near, key=lambda f: f["t"])
        k = (t - a["t"]) / (b["t"] - a["t"])
        f = {key: a[key] + (b[key] - a[key]) * k for key in ("top", "chin", "x0", "x1")}
    else:
        f = near[0]
    fh = (f["chin"] - f["top"]) / 1.57  # faces.py: top = y - 0.55h, chin = y + 1.02h
    return f["x0"], f["top"] + 0.55 * fh, f["x1"] - f["x0"], fh


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
out = np.zeros((n, H, W), dtype=np.float32)
for i in range(n):
    t = i / FPS
    a = alpha[i].astype(np.float32) / 255
    box = face_at(t)
    if box:
        fx, fy, fw, fh = box
        cx, cy = fx + fw / 2, fy + 0.45 * fh
        ax, ay = 0.9 * fw, 1.05 * fh  # cabeça + cabelo, com folga
        inside = ((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2 <= 1
        neck = fy + 0.95 * fh  # do pescoço para baixo vale o corpo inteiro
        prior = np.where(yy >= neck, 1.0, inside.astype(np.float32))
        # fundo de cor forte grudado no cabelo (pompom vermelho, por exemplo): fora do rosto e acima do pescoço,
        # pixel bem saturado não é cabelo nem pele; o rosto em si (boca, bochecha) fica de fora da regra
        # (medido: pompom vermelho tem matiz 170–180 do OpenCV e saturação > 200; cabelo castanho, matiz 5–25 e
        # saturação ~150, com reflexo avermelhado: por isso a regra é pela matiz, não por "vermelho")
        hsv = cv2.cvtColor(rgb[i], cv2.COLOR_RGB2HSV)
        hue, sat = hsv[..., 0], hsv[..., 1]
        loud = (((hue >= 160) | (hue <= 2)) & (sat > 170)) | (((hue >= 35) & (hue < 160)) & (sat > 110))
        face = (xx > fx - 0.1 * fw) & (xx < fx + 1.1 * fw) & (yy > fy - 0.05 * fh) & (yy < fy + 1.05 * fh)
        bad = loud & ~face & (yy < fy + 0.1 * fh)  # só em cima da cabeça, onde o texto passa por trás
        bad = cv2.dilate(bad.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
        prior = np.where(bad, 0.0, prior)
        prior = cv2.GaussianBlur(prior, (0, 0), 3)
        a *= prior
    out[i] = cv2.GaussianBlur(a, (0, 0), 1.2)


os.makedirs(f"{ROOT}/assets/cutout", exist_ok=True)
dst = f"{ROOT}/assets/cutout/{name}-gancho.webm"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "16", "-row-mt", "1", "-auto-alt-ref", "0", dst],
                       stdin=subprocess.PIPE)
for i in range(n):
    a = out[i]
    if i / FPS < t0 - 1e-6:
        a = np.zeros_like(a)
    a8 = np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
    a8[a8 < 6] = 0
    enc.stdin.write(np.dstack([rgb[i], a8]).tobytes())
enc.stdin.close()
enc.wait()
print(f"{n} quadros -> {dst}")
