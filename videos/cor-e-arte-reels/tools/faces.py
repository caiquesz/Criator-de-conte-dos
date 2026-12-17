"""Acha o rosto da pessoa em cada quadro do vídeo (detector YuNet do OpenCV), para a legenda nunca ficar no rosto.

Uso: python tools/faces.py edits/<video>.json
Escreve assets/faces/<nome>.json: [{"t": s, "top": y, "chin": y, "x0": x, "x1": x, "n": rostos}, ...] a cada 0,1 s,
em px de 1080×1920. "top" é o topo da cabeça (topo do rosto menos o cabelo, ~55% da altura do rosto) e "chin" o
queixo; com mais de um rosto no quadro (ex.: transição com o vídeo em miniatura), vale a união de todos.
Funciona no vídeo como ele é, inclusive nas transições de celular que já vêm prontas, sem depender do recorte.

Precisa de opencv-python-headless (>= 4.8). O modelo (face_detection_yunet_2023mar.onnx, licença MIT, do
opencv_zoo) é baixado para ~/.cache/cor-e-arte na primeira vez.
"""
import json
import os
import subprocess
import sys
import urllib.request

import cv2
import numpy as np

ROOT = __file__.rsplit("/tools/", 1)[0]
plan = json.load(open(sys.argv[1]))
src = f"{ROOT}/{plan['video']['src']}"
name = os.path.splitext(os.path.basename(plan["video"]["src"]))[0]
FPS, W, H, SCALE = 10, 540, 960, 2  # analisa em 540×960 e devolve em 1080×1920

model = os.path.expanduser("~/.cache/cor-e-arte/face_detection_yunet_2023mar.onnx")
if not os.path.exists(model):
    os.makedirs(os.path.dirname(model), exist_ok=True)
    urllib.request.urlretrieve(
        "https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx",
        model)
det = cv2.FaceDetectorYN.create(model, "", (W, H), score_threshold=0.6, nms_threshold=0.3, top_k=10)

proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo",
                         "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
frames = []
i = 0
while True:
    buf = proc.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    frame = np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3)
    _, faces = det.detect(frame)
    # ignora rosto minúsculo (pessoa ao fundo) e "rosto" grande colado no topo do quadro (luminária, trilho do teto):
    # nesse caso o topo da cabeça estimado cairia fora do quadro
    boxes = [tuple(map(float, f[:4])) for f in faces
             if f[2] >= 18 and f[1] - 0.55 * f[3] >= 0] if faces is not None else []
    frames.append((round(i / FPS, 2), boxes))
    i += 1


# rosto de verdade aparece em quadros seguidos; detecção solta (estampa de almofada, por exemplo) é descartada
out = []
for k, (t, boxes) in enumerate(frames):
    near = [b for j in (k - 2, k - 1, k + 1, k + 2) if 0 <= j < len(frames) for b in frames[j][1]]
    # (pela distância entre os centros, para aguentar o rosto andando rápido nas transições)
    keep = [b for b in boxes if any(abs(b[0] + b[2] / 2 - n[0] - n[2] / 2) + abs(b[1] + b[3] / 2 - n[1] - n[3] / 2)
                                    < 1.6 * max(b[2], n[2]) for n in near)]
    if not keep:
        continue
    out.append({"t": t, "top": int(min(y - 0.55 * h for x, y, w, h in keep) * SCALE),
                "chin": int(max(y + h * 1.02 for x, y, w, h in keep) * SCALE),
                "x0": int(min(x for x, y, w, h in keep) * SCALE), "x1": int(max(x + w for x, y, w, h in keep) * SCALE),
                "n": len(keep)})

os.makedirs(f"{ROOT}/assets/faces", exist_ok=True)
dst = f"{ROOT}/assets/faces/{name}.json"
json.dump(out, open(dst, "w"))
print(f"{i} quadros, rosto em {len(out)} -> {dst}")
