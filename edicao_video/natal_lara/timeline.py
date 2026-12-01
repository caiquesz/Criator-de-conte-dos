"""Timeline do vídeo "Promoção de Natal — Auto Escola Lara".
A base (base.mov) já é a junção dos 5 takes cortados (prep.py); aqui só entram legenda, cenas, zoom e SFX.
uso: python3 timeline.py dados/palavras.json timeline.json"""
import json, re, sys

FPS = 30
NFRAMES = 820                     # base.mov: 27,33 s
CLIPS = [0.0, 4.45, 10.75, 14.90, 22.65, NFRAMES / FPS]   # início de cada take na base

words = json.load(open(sys.argv[1]))
W = lambda i: words[i]["s"]
E = lambda i: words[i]["e"]

# ---- legenda constante: (pequenas, destaques, posição) ----
#  pos: "normal" (peito), "alto" (acima do calendário) | hidden: escondida (cena cobre)
PH = [
    (range(0, 4), [4, 5, 6], "gancho"),        # e se o seu PRESENTE DE NATAL
    (range(7, 9), [9, 10], "gancho"),          # fosse mais UM PASSO
    (range(11, 15), [15], "gancho"),           # para a tão sonhada CNH?
    (range(16, 19), [], "hidden"),             # não é sorteio (vira carimbo)
    # 19..52 -> cena verde (5+1 e 10+3)
    (range(53, 53), [53, 54, 55], "normal"),   # E VOCÊ AÍ
    (range(56, 60), [60], "alto"),             # que vai repetir o EXAME
    (range(61, 62), [62, 63], "alto"),         # nesse DIA 15
    (range(64, 67), [67, 68, 69, 70], "alto"), # você já tem UMA AULA DE BRINDE
    (range(71, 73), [], "alto"),               # da autoescola
    (range(73, 77), [77], "alto"),             # e lembrando que a MARCAÇÃO
    (range(78, 81), [81, 82], "alto"),         # vai até o DIA 7
    (range(83, 88), [88, 89], "normal"),       # entre em contato com a AUTOESCOLA LARA
    (range(90, 94), [94, 95, 96], "normal"),   # e aproveite o nosso PRESENTE DE NATAL
    (range(97, 99), [], "normal"),             # para você
]
def small_txt(t):
    return t.lower().rstrip(".")
def hl_txt(t):
    return re.sub(r"[.,]+$", "", t).upper()

phrases = []
for sm, hl, pos in PH:
    ws = [{"t": small_txt(words[i]["w"]), "s": W(i), "hl": False} for i in sm]
    ws += [{"t": hl_txt(words[i]["w"]), "s": W(i), "hl": True} for i in hl]
    idx = list(sm) + hl
    phrases.append({"start": round(ws[0]["s"] - 0.06, 3), "lastEnd": E(idx[-1]), "words": ws, "pos": pos,
                    "hidden": pos == "hidden"})
for k, p in enumerate(phrases):
    nxt = phrases[k + 1]["start"] if k + 1 < len(phrases) else 999
    p["end"] = round(min(nxt - 0.08, p["lastEnd"] + 0.6), 3)
phrases[2]["end"] = round(CLIPS[1] + 0.05, 3)      # "CNH?" sai no corte
phrases[-1]["end"] = NFRAMES / FPS + 1

# ---- cenas ----
SC = {
    "badge": -0.12,                       # selo PROMOÇÃO DE NATAL já entrando no 1º quadro
    "giftDrop": W(4) - 0.45,              # presente cai e aterrissa no "presente"
    "cnh": W(15),                         # CNH sai da caixa
    "stamp": W(16),                       # carimbo NÃO É SORTEIO
    "irisIn": [W(19) - 0.25, W(19) + 0.12],   # círculo verde abre a cena informativa
    "irisOut": [W(55) - 0.25, W(55) + 0.10],  # e fecha em "aí" (ele volta pra câmera)
    "calIn": W(56) - 0.05,                # calendário entra em "que vai repetir..."
    "circ15": W(63), "brinde": W(70),
    "circ7": W(77), "grampo": W(82),
    "calOut": CLIPS[4] + 0.38,            # segura o calendário pra faixa MARCAÇÃO ATÉ 07/12 ser lida
    "logo": W(89), "giftEnd": W(94), "confete": W(96),
}

# ---- zoom do vídeo por take (centro no rosto/tronco) ----
zoom, cy = [], []
for f in range(NFRAMES):
    t = f / FPS
    if t < CLIPS[1]:                       # take 1: ele vem andando; soco de zoom na abertura
        p = t / CLIPS[1]
        z = 1.30 - 0.08 * p
        if t < 0.35:
            z += 0.25 * (1 - t / 0.35) ** 2
        c = 860
    elif t < CLIPS[2]:                     # take 2: sentado
        z = 1.14 if t < SC["irisIn"][0] else 1.0
        c = 900
    elif t < CLIPS[3]:
        z, c = 1.0, 900
    elif t < CLIPS[4]:                     # take 4: "e você aí" mais fechado, depois abre pro calendário
        z = 1.14 if t < SC["calIn"] else 1.0 + 0.03 * min(1, (t - SC["calIn"]) / 6)
        c = 880
    else:                                  # take 5: ele vem andando até a câmera
        p = (t - CLIPS[4]) / (CLIPS[5] - CLIPS[4])
        z = 1.34 - 0.24 * p
        c = 820
    zoom.append(round(z, 4)); cy.append(c)

# tremidinha no carimbo
videoX, videoY = [0.0] * NFRAMES, [0.0] * NFRAMES
import math
for f in range(NFRAMES):
    t = f / FPS
    d = t - SC["stamp"]
    if 0 <= d < 0.3:
        a = 14 * (1 - d / 0.3)
        videoX[f] = round(a * math.sin(d * 95), 2); videoY[f] = round(a * math.cos(d * 80), 2)

# ---- SFX ----
sfx = []
def add(name, t, vol, align=0.0):
    sfx.append({"name": name, "t": round(t - align, 3), "vol": vol})

add("natal_revela", 0.0, 0.45)
add("pop", 0.02, 0.7)                                # selo PROMOÇÃO DE NATAL
add("whoosh", 0.12, 0.35, align=1.07)
add("swish", SC["giftDrop"] + 0.05, 0.25, align=0.41)
add("pop", SC["giftDrop"] + 0.30, 0.8)               # presente aterrissa
for k in range(4):
    add("tick", W(9) + k * 0.28, 0.35)              # caixa tremendo (ansiedade)
add("sino_natal", SC["cnh"] - 0.02, 0.7)            # CNH sai do presente
add("pop", SC["cnh"] + 0.05, 0.6)
add("swish", CLIPS[1] - 0.05, 0.25, align=0.41)
add("carimbo", SC["stamp"] - 0.01, 1.0)             # NÃO É SORTEIO
add("click", SC["stamp"] + 0.02, 0.6)
add("brilho", SC["irisIn"][0] + 0.15, 0.5, align=0.45)
add("pop_soft", W(24) - 0.02, 0.5)                  # DEZEMBRO
add("click", W(28) - 0.02, 0.5)                     # PACOTE DE 5
for k in range(5):
    add("tick", W(30) + k * 0.1, 0.45)              # 5 aulas
add("pop", W(36) + 0.05, 0.75); add("brilho_curto", W(36) + 0.1, 0.6)   # +1
add("pop", W(37) + 0.1, 0.6)                        # pílula +1 AULA GRÁTIS
add("swish", CLIPS[2] + 0.05, 0.22, align=0.41)
add("click", W(43) - 0.02, 0.5)                     # PACOTE DE 10
for k in range(10):
    add("tick", W(45) + k * 0.06, 0.35)             # 10 aulas
for k in range(3):
    add("pop", W(51) + 0.08 + k * 0.1, 0.7)         # +3
add("brilho_curto", W(52), 0.6)
add("brilho", SC["irisOut"][0] + 0.1, 0.4, align=0.45)
add("whoosh", SC["calIn"] + 0.2, 0.4, align=1.07)   # calendário entra
add("click", SC["circ15"] + 0.02, 0.6)              # círculo no 15
add("pop", SC["brinde"] - 0.02, 0.7); add("brilho_curto", SC["brinde"] + 0.05, 0.5)
add("click", SC["circ7"] + 0.02, 0.6)               # círculo no 7
add("grampeador", SC["grampo"] - 0.05, 1.0)         # grampo fixa o 7
add("pop_soft", SC["grampo"] + 0.15, 0.5)
add("swish", SC["calOut"], 0.3, align=0.41)
add("sino_natal", SC["logo"] - 0.05, 0.45)          # logo
add("pop", SC["logo"], 0.6)
add("swish", SC["giftEnd"], 0.25, align=0.41)
add("poof", SC["confete"] - 0.02, 0.8)              # confete
add("pop", SC["confete"], 0.6)

out = {"fps": FPS, "nframes": NFRAMES, "segs": [[0, NFRAMES]], "clips": CLIPS, "words": words, "phrases": phrases,
       "sc": SC, "zoom": zoom, "cy": cy, "videoX": videoX, "videoY": videoY, "speed": [0] * NFRAMES, "sfx": sfx}
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False)
for p in phrases:
    print(round(p["start"], 2), p["end"], p["pos"], " ".join(("*" + w["t"] if w["hl"] else w["t"]) for w in p["words"]))
print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in SC.items()})
print("sfx", len(sfx))
