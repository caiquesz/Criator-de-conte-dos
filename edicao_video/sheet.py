"""Folha de contato com linhas da area segura (vermelho 285/1635, laranja 1500).
uso: python3 -I sheet.py <prefixo> <t1,t2,...> <saida.jpg> [colunas]   (le <prefixo><t>.png)"""
import sys, cv2, numpy as np
pre = sys.argv[1]; ts = sys.argv[2].split(","); out = sys.argv[3]; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 6
ims = []
for t in ts:
    im = cv2.imread(f"{pre}{t}.png")
    for y, c in [(285, (0, 0, 255)), (1635, (0, 0, 255)), (1500, (0, 200, 255))]:
        cv2.line(im, (0, y), (1080, y), c, 4)
    cv2.putText(im, t, (20, 120), 0, 3, (0, 255, 255), 8)
    ims.append(cv2.resize(im, (324, 576)))
while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]))
