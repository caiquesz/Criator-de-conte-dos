"""Posiciona os blocos de texto (estilo Dani Fernandes) onde o fundo é mais escuro, para o texto branco aparecer.

Uso: python tools/place_blocks.py edits/<video>.json [--keep]
- mede cada bloco com as fontes de verdade (Cormorant Garamond Italic e Poppins Light, com o espaçamento do
  STYLE.md); a palavra-chave sem "size" ganha o tamanho que a deixa com ~72% da largura (no máximo 270 px);
- testa posições (esquerda, centro, direita × alturas de 180 a 1450 px) em quadros da janela do bloco e fica com
  a de menor brilho médio sob o bloco, evitando rosto (assets/faces) se houver;
- faz o mesmo para a legenda corrida (captions.mode "run"): escolhe a altura de cada frase e grava em captions.yAt;
- grava x, y (e os tamanhos) no plano. Com --keep, só mede e mostra, sem gravar.
Precisa de Pillow e numpy; lê as fontes de assets/fonts (woff2) convertidas na hora pelo fontTools.
"""
import io
import json
import os
import subprocess
import sys

import numpy as np
from fontTools.ttLib import TTFont
from PIL import ImageFont

ROOT = __file__.rsplit("/tools/", 1)[0]
plan_path = sys.argv[1]
keep = "--keep" in sys.argv
plan = json.load(open(plan_path))
W, H = 1080, 1920
words = {w["id"]: w for w in json.load(open(f"{ROOT}/{plan['transcript']}"))}
fix = plan.get("fix", {})
SIZE = {"key": 250, "xl": 140, "l": 95, "m": 72, "s": 50}


def font_file(name, axes=None):
    f = TTFont(f"{ROOT}/assets/fonts/{name}")
    f.flavor = None
    buf = io.BytesIO()
    f.save(buf)
    buf.seek(0)
    return buf.getvalue()


SERIF = font_file("CormorantGaramond-Italic-VF.woff2")
SANS = font_file(f"Poppins-{plan.get('blockSansWeight', 300)}.woff2")
_cache = {}


def fnt(kind, size):
    k = (kind, size)
    if k not in _cache:
        f = ImageFont.truetype(io.BytesIO(SERIF if kind == "key" else SANS), size)
        if kind == "key":
            f.set_variation_by_axes([400])
        _cache[k] = f
    return _cache[k]


def text_w(text, kind, size):
    f = fnt(kind, size)
    track = -0.02 if kind == "key" else -0.06
    w = sum(f.getlength(c) for c in text) + track * size * max(0, len(text) - 1)
    if kind != "key":
        w += text.count(" ") * -0.15 * size
    return w


def token_text(tk):
    return tk.get("t") or fix.get(tk["w"]) or words[tk["w"]]["text"]


def measure(b):
    """Largura e altura do bloco, e a largura de cada linha."""
    widths, height = [], 0
    for li, ln in enumerate(b["lines"]):
        parts = []
        lh = 0
        for tk in ln["tokens"]:
            kind = "key" if tk.get("s") == "key" else "sans"
            if kind == "key" and "size" not in tk:
                at100 = text_w(token_text(tk), "key", 100)
                tk["size"] = int(min(plan.get("keyMax", 280), plan.get("keyWidth", 0.66) * W / at100 * 100))
            size = tk.get("size", SIZE[tk.get("s", "m")])
            parts.append(text_w(token_text(tk), kind, size))
            lh = max(lh, size * (0.82 if kind == "key" else 0.92))
        sp = 0.25 * min(tk.get("size", SIZE[tk.get("s", "m")]) for tk in ln["tokens"])
        gaps = sum(0 if tk.get("join") else sp for tk in ln["tokens"][1:])
        widths.append(sum(parts) + gaps + ln.get("indent", 0))
        height += lh + (ln.get("gap", 0) if li else 0)
    return max(widths), height, widths


def frames(t0, t1, n=6):
    out = []
    for k in range(n):
        t = t0 + (t1 - t0) * (k + 0.5) / n
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", f"{ROOT}/{plan['video']['src']}", "-frames:v", "1",
                              "-vf", "scale=270:480,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        if len(raw) == 270 * 480:
            out.append(np.frombuffer(raw, dtype=np.uint8).reshape(480, 270).astype(np.float32))
    return np.stack(out)


TEXTURE = plan.get("texturePenalty", 0)


def best_spot(stack, bw, bh, xs, ys):
    """Posição (x, y em px de 1080×1920) de menor brilho médio sob a caixa; devolve também o brilho."""
    best = None
    for x in xs:
        for y in ys:
            x0, y0 = int(x / 4), int(y / 4)
            x1, y1 = int(min(W, x + bw) / 4), int(min(H, y + bh) / 4)
            if x1 <= x0 or y1 <= y0:
                continue
            box = stack[:, y0:y1, x0:x1]
            v = float(box.mean())
            if TEXTURE:  # estampa miúda (tapete) apaga a letra fina mesmo sendo escura: pesa a textura também
                v += TEXTURE * float(box.std(axis=(1, 2)).mean())
            if best is None or v < best[0]:
                best = (v, x, y)
    return best


# Área segura do Reels (o Instagram põe por cima: topo, nome/legenda/áudio embaixo, botões à direita). Em px de
# 1080×1920; "btn" é o canto dos botões (curtir, comentar, compartilhar): nada à direita de btn_x abaixo de btn_y.
SAFE = {"left": 70, "right": 1010, "top": 220, "bottom": 1440, "btn_x": 900, "btn_y": 1000, **plan.get("safe", {})}
BUF = 24  # folga para a itálica (o "f" e o "ç" passam da caixa da letra)


def fits(x, y, bw, bh):
    return (x - BUF >= SAFE["left"] and x + bw + BUF <= SAFE["right"] and y - BUF >= SAFE["top"]
            and y + bh + BUF <= SAFE["bottom"] and not (x + bw + BUF > SAFE["btn_x"] and y + bh + BUF > SAFE["btn_y"]))


def shrink(b, k):
    for ln in b["lines"]:
        ln["gap"] = int(ln.get("gap", 0) * k)
        ln["indent"] = int(ln.get("indent", 0) * k)
        for tk in ln["tokens"]:
            tk["size"] = int(tk.get("size", SIZE[tk.get("s", "m")]) * k)


# rostos (tools/faces.py): bloco nenhum encosta num rosto enquanto está na tela
_fp = f"{ROOT}/assets/faces/{os.path.splitext(os.path.basename(plan['video']['src']))[0]}.json"
FACES = json.load(open(_fp)) if os.path.exists(_fp) else []


def on_face(x, y, bw, bh, t0, t1, pad=50):
    return any(t0 - 0.1 <= f["t"] <= t1 + 0.1 and x < f["x1"] + pad and x + bw > f["x0"] - pad
               and y < f["chin"] + pad and y + bh > f["top"] - pad for f in FACES)


blocks = plan.get("blocks", [])
placed = []  # (início, fim, x0, y0, x1, y1) dos blocos já posicionados
PAD = 26
for b in blocks:
    t0 = min(words[tk["w"]]["start"] for ln in b["lines"] for tk in ln["tokens"] if "w" in tk) - 0.05
    t1 = b.get("end") or words[b["to"]]["end"] + 0.4
    bw, bh, _ = measure(b)
    maxw = SAFE["right"] - SAFE["left"] - 2 * BUF
    if bw > maxw:  # bloco mais largo que a área segura: diminui tudo na mesma proporção
        shrink(b, maxw / bw * 0.98)
        bw, bh, _ = measure(b)
        print(f"{b['id']}: diminuído para caber na área segura")
    if b.get("fixed") and not fits(b["x"], b["y"], bw, bh):
        print(f"{b['id']}: posição fixa fora da área segura; reposicionando")
        b.pop("fixed")
    if b.get("fixed") and not plan.get("center"):
        placed.append((t0, t1, b["x"], b["y"], b["x"] + bw, b["y"] + bh))
        print(f"{b['id']:5s} {t0:5.2f}-{t1:5.2f}  {bw:4.0f}×{bh:3.0f}px  fixo em x {b['x']} y {b['y']}")
        continue
    if plan.get("center"):
        # "center": true no plano (pedido do cliente no beira cama): bloco no meio da largura e no meio da área
        # visível do Reels (entre o topo e a legenda do post). Se encostar nos botões, sobe; se ainda assim não
        # couber, diminui o bloco inteiro na mesma proporção.
        # todos no mesmo centro: quem não cabe diminui (até ~80%) em vez de subir; só depois sobe
        cy = plan.get("centerY", (SAFE["top"] + SAFE["bottom"]) / 2)  # 960 = meio da tela
        for k in range(12):
            x, y = int((W - bw) / 2), int(cy - bh / 2)
            if fits(x, y, bw, bh) and not on_face(x, y, bw, bh, t0, t1):
                break
            # encosta só no canto dos botões: subir até ~100 px não se nota e mantém o tamanho
            up = int(SAFE["btn_y"] - BUF - bh)
            if y - up <= plan.get("centerLift", 100) and fits(x, up, bw, bh) and not on_face(x, up, bw, bh, t0, t1):
                y = up
                break
            if k >= 4:
                up = int(SAFE["btn_y"] - BUF - bh)  # base do bloco acima dos botões
                if up >= SAFE["top"] + BUF and fits(x, up, bw, bh) and not on_face(x, up, bw, bh, t0, t1):
                    y = up
                    break
            shrink(b, 0.95)
            bw, bh, _ = measure(b)
        placed.append((t0, t1, x, y, x + bw, y + bh))
        print(f"{b['id']:5s} {t0:5.2f}-{t1:5.2f}  {bw:4.0f}×{bh:3.0f}px  -> centralizado x {x:4d} y {y:4d}")
        if not keep:
            b["x"], b["y"], b["anchor"] = x, y, "left"
            b.pop("fixed", None)
        continue
    # zona (faixa de altura) e lado: o bloco fica onde o fundo é mais escuro dentro dela, sem encostar nos blocos
    # que estão na tela ao mesmo tempo (vários blocos se somam numa tela, como na referência)
    z0, z1 = b.get("zone", [170, 1480])
    side = b.get("side")
    left, right, center = SAFE["left"] + BUF, int(SAFE["right"] - BUF - bw), int((W - bw) / 2)
    xs = {"left": [left], "right": [right], "center": [center]}.get(side, [left, center, right])
    xs = [x for x in xs if x >= 20] or [max(20, center)]
    ys = list(range(int(z0), int(max(z0, z1 - bh)) + 1, 20))
    busy = [p for p in placed if p[0] < t1 - 0.02 and p[1] > t0 + 0.02]
    ok = [(x, y) for x in xs for y in ys if fits(x, y, bw, bh) and not on_face(x, y, bw, bh, t0, t1)
          and not any(x < p[4] + PAD and x + bw > p[2] - PAD and y < p[5] + PAD and y + bh > p[3] - PAD for p in busy)]
    if not ok:
        print(f"{b['id']}: sem lugar livre na zona {z0}-{z1}; usando a zona toda")
        ok = [(x, y) for x in range(SAFE["left"], SAFE["right"], 10) for y in range(SAFE["top"], SAFE["bottom"], 10)
              if fits(x, y, bw, bh)] or [(xs[0], ys[0])]
    stack = frames(t0, t1)
    lum, x, y = min((best_spot(stack, bw, bh, [x], [y])[0], x, y) for x, y in ok)
    placed.append((t0, t1, x, y, x + bw, y + bh))
    print(f"{b['id']:5s} {t0:5.2f}-{t1:5.2f}  {bw:4.0f}×{bh:3.0f}px  -> x {x:4d} y {y:4d}  brilho {lum:5.1f}")
    if not keep:
        b["x"], b["y"], b["anchor"] = x, y, "left"

C = plan.get("captions", {})
if C.get("mode") == "run" and C.get("autoY"):
    # alturas candidatas da legenda corrida: escolhe por trecho entre cortes
    cuts = [0] + plan.get("cuts", []) + [999]
    yat = []
    for a, b in zip(cuts, cuts[1:]):
        stack = frames(a, min(b, a + 15), 4)
        cand = [best_spot(stack, 760, int(C.get("size", 52) * 2.1), [160], [y])[0] for y in range(1150, 1410, 20)]
        y = 1150 + 20 * int(np.argmin(cand))
        yat.append({"from": a, "to": b, "y": y})
    print("legenda corrida:", yat)
    if not keep:
        C["yAt"] = yat
if not keep:
    json.dump(plan, open(plan_path, "w"), ensure_ascii=False, indent=2)
    print("plano atualizado")
