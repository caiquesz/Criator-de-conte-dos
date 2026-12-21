# Gera SHOTS da proposta B: tapete parado em camera lenta, queda em tempo real.
FPS = 30; SPEED = 1.1
SEG_NF = [163, 71, 75]          # quadros de cada trecho da narracao (do B_timeline.json)
TOTAL = sum(SEG_NF) / FPS
P = [("IMG_8732", 0.00, 0.40, "S"), ("IMG_8732", 0.40, 1.08, "D"), ("IMG_8732", 1.08, 1.62, "S"), ("IMG_8732", 1.62, 2.30, "D"), ("IMG_8732", 2.30, 2.92, "S"),
     ("IMG_8733", 0.00, 1.30, "S"), ("IMG_8733", 1.30, 1.92, "D"), ("IMG_8733", 1.92, 2.58, "S"), ("IMG_8733", 2.58, 3.22, "D"), ("IMG_8733", 3.22, 3.72, "S"),
     ("IMG_8734", 0.00, 0.40, "S"), ("IMG_8734", 0.40, 1.02, "D"), ("IMG_8734", 1.02, 1.44, "S")]
FD = 1.0
d_src = sum(b - a for _, a, b, k in P if k == "D"); s_src = sum(b - a for _, a, b, k in P if k == "S")
FS = s_src / (TOTAL - d_src / FD)
print("# parado a %.3fx, queda a %.2fx" % (FS, FD))
# tempo no timeline de cada peca
T = 0.0; pieces = []
for take, a, b, k in P:
    f = FS if k == "S" else FD
    pieces.append((T, take, a, f)); T += (b - a) / f
bounds = [0]
for n in SEG_NF: bounds.append(bounds[-1] + n / FPS)
shots = {i: [] for i in range(len(SEG_NF))}
for j, (t0, take, a, f) in enumerate(pieces):
    t1 = pieces[j + 1][0] if j + 1 < len(pieces) else TOTAL
    for i in range(len(SEG_NF)):
        s0, s1 = bounds[i], bounds[i + 1]
        lo, hi = max(t0, s0), min(t1, s1)
        if hi - lo > 1e-6:
            shots[i].append((round(lo - s0, 4), take, round(a + (lo - t0) * f, 4), f))
print("SHOTS = {")
for i, L in shots.items():
    print(f"    {i}: [" + ",\n        ".join(f'({o}, "{tk}", {v}, Z0, {{"speed": {f:.4f} / SPEED}})' for o, tk, v, f in L) + "],")
print("}")
