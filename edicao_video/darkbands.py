"""Mapa de faixas escuras de um take: fracao de pixels claros (luma>165) por faixa horizontal centralizada.
uso: python3 -I darkbands.py <take> [t0 t1 passo] [largura_px]   (coordenadas no quadro 1080x1920)"""
import sys, subprocess
import numpy as np
p = sys.argv[1]
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else d; st = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
wpx = int(sys.argv[5]) if len(sys.argv) > 5 else 560
x0, x1 = (540 - wpx // 2) // 4, (540 + wpx // 2) // 4
ys = list(range(300, 1620, 40))
print("y     " + " ".join(f"{y:5d}" for y in ys))
t = t0
while t < t1 - 0.02:
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", p, "-frames:v", "1", "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    V = np.frombuffer(r, np.uint8).reshape(480, 270) > 165
    print(f"{t:5.1f} " + " ".join(f"{V[(y - 35) // 4:(y + 35) // 4, x0:x1].mean():5.2f}" for y in ys))
    t += st
