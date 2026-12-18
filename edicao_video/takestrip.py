"""Tira de frames de um take (para escolher trechos). uso: python3 -I takestrip.py <take> <saida.jpg> [passo_s] [t0] [t1]"""
import sys, subprocess
import numpy as np, cv2
p, out = sys.argv[1], sys.argv[2]
step = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0; t1 = float(sys.argv[5]) if len(sys.argv) > 5 else d - 0.05
ims = []
t = t0
while t <= t1 + 1e-6:
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", p, "-frames:v", "1", "-vf", "scale=216:384", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    if len(r) == 216 * 384 * 3:
        im = np.frombuffer(r, np.uint8).reshape(384, 216, 3).copy()
        for y in (57, 327):  # 285/1635 em 1920 -> area segura 4:5
            cv2.line(im, (0, y), (216, y), (0, 0, 255), 1)
        cv2.putText(im, f"{t:.1f}", (4, 18), 0, 0.6, (0, 255, 255), 2); ims.append(im)
    t += step
cols = min(10, len(ims))
while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]))
