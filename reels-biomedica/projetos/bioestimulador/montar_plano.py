"""Edição do "Bioestimulador de colágeno" (Dra. Nádia, 21/12).
Escreve compositions/legendas-bio.html, compositions/motion-fim.html, o plano.json e roda o gerar.py.

Uso: python3 montar_video.py; python3 montar_plano.py   (na pasta do projeto)

Chegou com o tema e sem destaque, observação nem música. No padrão do "Menos é mais" (3ª versão), o último que ela
viu: todo texto branco, com o meio na mesma altura (Y_TEXTO), em blocos de linhas que já ocupam o lugar delas e só
aparecem (nada sobe nem desce); a fala em fina pequena (Roboto 300) em volta das palavras que pesam em maiúsculas
(Roboto 300, ou 100 nas palavras "fracas": VISÍVEL, SILENCIOSO, e no que não funciona); **o que não funciona riscado**
(cremes, água, colágeno em pó, treino; receitinhas; creme, treino ou dieta), **a solução sublinhada** (É O ESTÍMULO
palavra por palavra, E SUSTENTAÇÃO); o "25" contando; P&B do problema (frustração até "na mesma intensidade"); zoom in
em corte seco (montar_video.py); um som em cada evento a 0,5; Airport Lounge por baixo; o motion final no fim.

Ela está **em pé** (nos outros, sentada): a 1159 px o texto cairia no iPad e nas mãos. Y_TEXTO 1020 fica logo abaixo
do queixo, no cabelo dela (a parte escura do quadro); a lista do gancho, de 5 linhas, começa logo abaixo do queixo.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).parent
SCRIPTS = AQUI.parent.parent.parent / "reels-imobiliaria" / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(AQUI))
from sincronizar import inicio_corrigido, trechos_de_fala  # noqa: E402
from montar_video import FPS, MOTION_DUR, MOTION_INI, PB, TAKES, TOTAL, ZOOMS  # noqa: E402

DUR = round(TOTAL / FPS, 4)
ws = [w for s in json.loads((AQUI / "transcricao.json").read_text()) for w in s["palavras"]]
trechos = trechos_de_fala(AQUI / "assets" / "video" / "original.mov")
ant = -1.0
for w in ws:
    w["s"] = round(max(inicio_corrigido(w["s"], trechos), ant + 0.06), 3)
    ant = w["s"]
TEXTO = {}
CONTA = {30: (0, 25, 0.5)}           # palavra → (de, até, duração): o "25 anos"

# ── os blocos: cada um, uma lista de linhas (tipo, primeira palavra, última palavra[, opções]) ──────────────────────
#   f: fina (a fala)   m: maiúscula fina   b: maiúscula mais cheia (Roboto 300)   n: número contando; tudo branco
#   opções: "risco": instante em que o traço começa a riscar (o que não funciona); "sublinha": o traço por baixo (a
#   solução), desenhado logo depois de a linha aparecer; "aparece": instante em que a linha aparece (senão, na primeira
#   palavra dela); "palavras": cada palavra aparece na hora em que ela diz
BLOCOS = [
    [("f", 0, 3), ("b", 4, 4)],                                                    # Quando o assunto é / COLÁGENO
    [("f", 5, 7), ("f", 8, 10)],                                                   # eu já sei, / você já tentou
    # a lista, riscada no "nada" (o zoom in cai no "e")
    [("m", 11, 11, {"risco": 7.62}), ("m", 12, 12, {"risco": 7.70}), ("m", 13, 15, {"risco": 7.78}),
     ("m", 16, 16, {"risco": 7.86}), ("f", 17, 19)],
    [("f", 20, 21), ("b", 22, 22)],                                                # Existe um / MOTIVO
    [("f", 23, 25), ("m", 26, 26)],                                                # só não é / VISÍVEL
    [("f", 27, 29), ("n", 30, 30), ("m", 31, 31)],                                 # Por volta dos / 25 / ANOS
    [("f", 32, 36), ("b", 37, 37), ("f", 38, 40)],                                 # ... / COLÁGENO / na mesma intensidade
    [("f", 41, 42), ("m", 43, 43)],                                                # É gradual, / SILENCIOSO
    [("f", 44, 47), ("m", 48, 48, {"risco": 20.80}), ("f", 49, 53)],               # RECEITINHAS riscado no "internet"
    [("f", 54, 57), ("b", 58, 58)],                                                # E por isso a / FRUSTRAÇÃO (o P&B)
    [("f", 59, 60), ("m", 61, 61, {"risco": 25.20}), ("m", 62, 62, {"risco": 25.28}),   # Não existe / CREME / TREINO
     ("m", 63, 64, {"risco": 25.36})],                                             # / OU DIETA, riscados (a lista de novo)
    [("f", 65, 67)], [("f", 68, 71), ("f", 72, 74)], [("f", 75, 77)],
    [("f", 78, 80), ("b", 81, 83, {"palavras": True, "sublinha": True})],          # O que existe / É O ESTÍMULO (a cor volta)
    [("b", 84, 85), ("b", 86, 87)],                                                # O BIOESTIMULADOR / DE COLÁGENO
    [("f", 88, 90), ("b", 91, 92), ("f", 93, 94)],                                 # entra como um / GRANDE ALIADO / ...
    [("f", 95, 98), ("b", 99, 99), ("b", 100, 101, {"sublinha": True})],           # Ele devolve toda a / FIRMEZA / E SUSTENTAÇÃO
    [("f", 102, 105), ("f", 106, 109)],                                            # que você vem perdendo / ao longo dos anos.
]
linhas_todas = [l for b in BLOCOS for l in b]
assert linhas_todas[0][1] == 0 and linhas_todas[-1][2] == len(ws) - 1
assert all(b[1] == a[2] + 1 for a, b in zip(linhas_todas, linhas_todas[1:])), "os blocos têm que cobrir todas as palavras"

Y_TEXTO = 1020                       # a altura de todo texto: em pé, logo abaixo do queixo (no Menos é mais, 1159)


def palavra(i, caixa_alta):
    t = TEXTO.get(i, ws[i]["t"])
    return re.sub(r"[.,:;]+$", "", t).upper() if caixa_alta else t


def junta(a, b, caixa_alta=False):
    return " ".join(p for p in (palavra(i, caixa_alta) for i in range(a, b + 1)) if p)


def n(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def aparece(l):
    return (l[3] if len(l) > 3 else {}).get("aparece", ws[l[1]]["s"])


html_l, js_l, sons_texto = [], [], []
for k, bloco in enumerate(BLOCOS):
    ini = aparece(bloco[0])
    ult = ws[bloco[-1][2]]
    prox = aparece(BLOCOS[k + 1][0]) if k + 1 < len(BLOCOS) else DUR
    fim = prox if prox - ult["e"] < 0.7 else round(ult["e"] + 0.3, 3)
    fim = min(fim, MOTION_INI)
    bid = f"b{k + 1}"
    linhas = []
    js_l += [f'tl.set("#{bid}", {{opacity:1}}, {n(ini)});', f'tl.set("#{bid}", {{opacity:0}}, {n(fim)});']
    for j, l in enumerate(bloco):
        tipo, a, b = l[:3]
        op = l[3] if len(l) > 3 else {}
        lid = f"{bid}l{j}"
        t = aparece(l)
        if tipo == "n":
            conteudo = f'<span id="n{a}">{CONTA[a][0]}</span>'
        elif op.get("palavras"):
            conteudo = " ".join(f'<span class="pal" id="{lid}p{i}">{palavra(i, True)}</span>' for i in range(a, b + 1))
        else:
            conteudo = " ".join(f'<span id="n{i}">{CONTA[i][0]}</span>' if i in CONTA else palavra(i, tipo != "f")
                                for i in range(a, b + 1) if palavra(i, tipo != "f"))
        if "risco" in op:
            conteudo = f'<span class="alvo" id="{lid}a">{conteudo}<i class="risco" id="{lid}r"></i></span>'
        if op.get("sublinha"):
            conteudo = f'<span class="alvo">{conteudo}<i class="sub" id="{lid}s"></i></span>'
        classe = f"r r{tipo}" + (" grande" if op.get("grande") else "")
        # maiúscula com acento logo abaixo de outra maiúscula: um respiro para o acento não encostar
        if tipo in "mb" and j > 0 and bloco[j - 1][0] in "mb" and re.search("[ÁÉÍÓÚÂÊÔÃÕ]", conteudo):
            classe += " acento"
        linhas.append(f'<div class="{classe}" id="{lid}">{conteudo}</div>')
        if tipo == "f":
            js_l.append(f'tl.set("#{lid}", {{opacity:1}}, {n(t)});')
        elif op.get("palavras"):
            js_l.append(f'tl.set("#{lid}", {{opacity:1}}, {n(t)});')
            for i in range(a, b + 1):
                js_l.append(f'tl.fromTo("#{lid}p{i}", {{opacity:0}}, {{opacity:1, duration:0.12, ease:"none", immediateRender:false}}, {n(ws[i]["s"])});')
                if i < b or not op.get("sublinha"):     # a última, no traço (o lápis); as perto de outro som caem
                    sons_texto.append((ws[i]["s"], "click-agudo", 0.6))
        else:
            js_l.append(f'tl.fromTo("#{lid}", {{opacity:0}}, {{opacity:1, duration:0.15, ease:"none", immediateRender:false}}, {n(t)});')
            if not op.get("sublinha"):                       # a linha sublinhada tem o som do traço
                sons_texto.append((t, "click-agudo", 0.7))
        if op.get("sublinha"):
            # palavra por palavra: o traço corre junto com a última palavra (o bloco sai logo depois dela)
            ts, dt = (ws[b]["s"] + 0.06, 0.3) if op.get("palavras") else (t + 0.2, 0.35)
            js_l.append(f'tl.fromTo("#{lid}s", {{scaleX:0}}, {{scaleX:1, duration:{dt}, ease:"power2.inOut", immediateRender:false}}, {n(ts)});')
            sons_texto.append((ts, "lapis", 0.35))
        if "risco" in op:
            r = op["risco"]
            js_l += [f'tl.fromTo("#{lid}r", {{scaleX:0}}, {{scaleX:1, duration:0.3, ease:"power2.inOut", immediateRender:false}}, {n(r)});',
                     f'tl.to("#{lid}a", {{opacity:0.62, duration:0.2, ease:"none"}}, {n(r + 0.3)});']
            sons_texto.append((r, "lapis", 0.4))
    html_l.append(f'<div class="b" id="{bid}" style="top:{Y_TEXTO}px">{"".join(linhas)}</div>')
for i, (de, ate, dur_c) in CONTA.items():
    t = ws[i]["s"]
    js_l += [f'tl.set("#n{i}", {{innerText:{de}}}, 0);',
             f'tl.fromTo("#n{i}", {{innerText:{de}}}, {{innerText:{ate}, snap:{{innerText:1}}, duration:{dur_c}, '
             f'ease:"power2.out", immediateRender:false}}, {n(t)});']
html_l = ['<div id="txt">'] + html_l + ['</div>']

FONTES = "".join(
    f'\n    @font-face {{ font-family: "Roboto Ref"; font-weight: {p}; src: url("assets/fonts/Roboto-{p}.woff2") format("woff2"); }}'
    for p in (100, 300))
SOMBRA = "none"                      # sem sombra nem contorno em texto nenhum (pedido dela, 18/11)


def composicao(cid, css, corpo, js):
    return f"""<template>
  <style>{FONTES}
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920">
{corpo}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: {n(DUR)} }}, 0);
    {(chr(10) + "    ").join(js)}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""


css_l = f"""    #txt {{ position: absolute; inset: 0; }}
    .b {{ position: absolute; left: 20px; width: 1040px; transform: translateY(-50%); text-align: center; opacity: 0;
         font-family: "Roboto Ref"; color: #FFFFFF; text-shadow: {SOMBRA}; }}
    .r {{ white-space: nowrap; opacity: 0; }}
    .rf {{ font-weight: 300; font-size: 59px; line-height: 1.15; letter-spacing: -0.055em; }}
    .rm {{ font-weight: 100; font-size: 96px; line-height: 0.9; letter-spacing: -0.052em; }}
    .rb {{ font-weight: 300; font-size: 84px; line-height: 0.98; letter-spacing: -0.045em; }}
    .rb.grande {{ font-size: 112px; }}
    .rn {{ font-weight: 300; font-size: 124px; line-height: 1.0; letter-spacing: -0.04em; }}
    .pal {{ opacity: 0; }}
    .acento {{ padding-top: 14px; }}
    .alvo {{ position: relative; display: inline-block; }}
    .risco {{ position: absolute; left: -3%; width: 106%; top: 50%; height: 3px; margin-top: -1px; background: #FFFFFF;
             transform: scaleX(0); transform-origin: 0 50%; }}
    .sub {{ position: absolute; left: 0; width: 100%; bottom: -12px; height: 3px; background: #FFFFFF;
           transform: scaleX(0); transform-origin: 0 50%; }}"""
(AQUI / "compositions").mkdir(exist_ok=True)
(AQUI / "compositions" / "legendas-bio.html").write_text(
    composicao("legendas-bio", css_l, "    " + "\n    ".join(html_l), js_l))

# ── o cartão de fim: o motion final por cima do último take, entrando em 0,4 s (o vídeo dele, sem som; o som vai na
# mixagem como efeito) ──
css_m = """    #fim { position: absolute; inset: 0; opacity: 0; }
    #fim video { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }"""
corpo_m = (f'    <div id="fim"><video id="v-fim" class="clip" src="assets/video/motion-final.mp4" '
           f'data-start="{n(MOTION_INI)}" data-duration="{n(MOTION_DUR)}" data-media-start="0" muted playsinline></video></div>')
js_m = [f'tl.fromTo("#fim", {{opacity:0}}, {{opacity:1, duration:0.4, ease:"power1.inOut"}}, {n(MOTION_INI)});']
(AQUI / "compositions" / "motion-fim.html").write_text(composicao("motion-fim", css_m, corpo_m, js_m))

# ── sons (como na referência de blazer marrom: um em cada evento) ───────────────────────────────────────────────
PB_INI = PB[0] / FPS
sons = [{"t": PB_INI + 0.01, "som": "impacto", "vol": 0.9},                              # o grave do P&B
        # o zoom in (corte seco): o pico do whoosh-rapido (0,144 s) no corte
        # (o zoom do "frustração" cai no P&B: fica só o grave)
        *[{"t": round(z[0] / FPS - 0.144, 3), "som": "whoosh-rapido", "vol": 0.55} for z in ZOOMS if z[0] != PB[0]],
        # o som do cartão (whoosh, brilho, caneta, clique) no mesmo instante do vídeo dele; o volume_efeitos (0,5) e o
        # ajuste à voz dela entram como nos outros efeitos, então 2,0 deixa o cartão na mesma proporção que os outros
        {"t": MOTION_INI + 0.08 - 1 / FPS, "som": "motion-final", "vol": 2.0}]
# os cortes dela e as voltas ao plano aberto
for q in sorted((set(TAKES[1:-1]) | {z[1] for z in ZOOMS if z[1] < TAKES[-1]}) - {z[0] for z in ZOOMS}):
    if all(abs(q / FPS - s_["t"]) > 0.3 for s_ in sons):
        sons.append({"t": q / FPS, "som": "whoosh", "vol": 0.45})
for i, (_, _, d) in CONTA.items():                                                     # o número contando
    t = ws[i]["s"]
    sons += [{"t": round(t + k * 0.07, 3), "som": "tique", "vol": 0.7} for k in range(int(d / 0.07))]
    sons.append({"t": t + d, "som": "click-agudo", "vol": 0.7})
for t, som, vol in sorted(sons_texto):                                                 # riscos e maiúsculas
    if som == "lapis" or all(abs(t - s_["t"]) > 0.25 for s_ in sons if s_["som"] != "tique"):
        sons.append({"t": t, "som": som, "vol": vol})
sons.sort(key=lambda s: s["t"])

TRILHA = {"src": "assets/musica/Airport_Lounge.mp3", "inicio_trilha": 0.0, "fade_in": 0.5, "fade_out": 2.0}
plano = {
    "video": "assets/video/base.mp4",
    "video_original": "assets/video/voz.wav",          # o som do original, amostra por amostra, mais silêncio no fim
    "video_tem_audio": True,
    "duracao": DUR,
    "cores": {"texto": "#FFFFFF", "destaque": "#FFFFFF", "destaque_escuro": "#FFFFFF", "brilho": False, "vazamento": "#FF7A2E"},
    "legendas": [],
    "fotos": [],
    "transicoes": [],
    "extras": [{"id": "legendas-bio", "src": "compositions/legendas-bio.html", "z": 7},
               {"id": "motion-fim", "src": "compositions/motion-fim.html", "z": 9}],
    "js_raiz": [],
    "sfx_extra": sons,
    "volume_efeitos": 0.5,
    "trilha": TRILHA,
}
(AQUI / "plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1))
subprocess.run(["python3", str(SCRIPTS / "gerar.py"), str(AQUI)], check=True)
print(f"ok: {len(BLOCOS)} blocos, {sum(1 for l in linhas_todas if l[0] != 'f')} linhas em maiúsculas, "
      f"{sum(1 for l in linhas_todas if len(l) > 3 and 'risco' in l[3])} riscos, {len(sons)} sons extras")
