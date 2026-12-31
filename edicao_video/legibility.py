"""Legibilidade das legendas brancas (sem sombra): fracao de pixels claros (luma>165) atras de cada legenda.
Para cada legenda: nota na posicao atual, faixas de y boas (<=0.03) e as 3 melhores posicoes.
uso: python3 -I legibility.py <clean.mp4> <caps.json> [limiar=0.03]
Criterio: <=0.03 bom; ate ~0.10 so depois de conferir no frame."""
import sys, json, subprocess
import numpy as np
clean, cj = sys.argv[1], sys.argv[2]; lim = float(sys.argv[3]) if len(sys.argv) > 3 else 0.03
caps = json.load(open(cj))
r = subprocess.run(["ffmpeg", "-v", "error", "-i", clean, "-vf", "fps=15,scale=270:480", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
V = np.frombuffer(r.stdout, np.uint8).reshape(-1, 480, 270) > 165


def boxes(c):
    if c["kind"] == "base":
        w = c["w"] + 40; return [(-35, 35, w)]
    if c["kind"] == "stack":
        out = []
        if c.get("small"):
            sd = c.get("small_dy", -75); out.append((sd - 25, sd + 25, c["small_w"] + 40))
        out.append(((-20, 110) if c.get("small") else (-75, 45)) + (c["big_w"] + 40,))
        return out
    return []


def score(c, C, f0, f1):
    s = 0
    for a, b, w in boxes(c):
        cx = c.get("x", 540)
        x0, x1 = max(0, cx - w // 2) // 4, min(1080, cx + w // 2) // 4
        y0, y1 = max(0, C + a) // 4, min(1920, C + b) // 4
        s = max(s, float(np.percentile(V[f0:f1, y0:y1, x0:x1].mean(axis=(1, 2)), 90)))
    return s


for c in caps:
    if c["kind"] == "typebox":
        f0 = int(round(c["st"] * 15)) + 1; f1 = len(V)
        for ln in c["lines"]:
            w = ln["w"] + 40; x0, x1 = (540 - w // 2) // 4, (540 + w // 2) // 4
            s = float(np.percentile(V[f0:f1, (ln["y"] - 35) // 4:(ln["y"] + 35) // 4, x0:x1].mean(axis=(1, 2)), 90))
            print(c["i"], "type", ln["txt"][:24], "y", ln["y"], "nota", round(s, 3))
        continue
    f0 = int(round(c["st"] * 15)) + 1; f1 = max(f0 + 2, int(c["en"] * 15) - 1)
    cur = c.get("y", c.get("C"))
    sc = {C: score(c, C, f0, f1) for C in range(320, 1600, 20)}
    good = [C for C in sc if sc[C] <= lim]; rng = []
    for C in good:
        if rng and C == rng[-1][1] + 20: rng[-1][1] = C
        else: rng.append([C, C])
    best = sorted(sc, key=lambda C: sc[C])[:3]
    flag = "OK " if score(c, cur, f0, f1) <= lim else ("~  " if score(c, cur, f0, f1) <= 0.1 else "XX ")
    print(flag + str(c["i"]), c["kind"][:4], f'{c["st"]:.2f}', (c.get("txt") or c.get("big"))[:24].ljust(24), "| atual", cur,
          round(score(c, cur, f0, f1), 3), "| ok:", ",".join(f"{a}-{b}" for a, b in rng) or "-", "| melhores:",
          [(C, round(sc[C], 3)) for C in best])
