"""Edição do "Preenchimento glúteo" (Dra. Nádia, 07/12), no estilo do "Verão" (6ª versão), que o Caique escolheu.
Escreve compositions/legendas-preench.html, o plano.json e roda o gerar.py.

Uso: python3 montar_video.py; python3 montar_plano.py   (na pasta do projeto)

O vídeo chegou montado por ela, com música e closes da seringa e da bandeja (montar_video.py). Do "Verão":
  - legendas finas (Roboto 300) e as palavras de impacto em maiúsculas ultrafinas entrando como na referência do
    "pesar", letra branca sem sombra;
  - planos aberto e fechado alternando por frase nos takes de frente (montar_video.py), transições de movimento sem
    luz nenhuma (zoom com desfoque, chicote, o empurrão discreto nos cortes) e um som em cada uma;
  - P&B só em "100 ml é muito", fechado no rosto, entrando seco com o grave (o mito em P&B, a explicação em cor);
  - só sons de edição (nada de som de cena: ela tirou o mar e o mergulho do "Verão"), a 0,5;
  - a assinatura em pincel sobre o close final da bandeja.
A música já vem no vídeo dela: a mixagem só soma os efeitos ao som original (ganho 1).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).parent
SCRIPTS = AQUI.parent.parent.parent / "reels-imobiliaria" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from sincronizar import inicio_corrigido, trechos_de_fala  # noqa: E402

FPS = 30
QUADROS = 2362
DUR = round(QUADROS / FPS, 4)
ws = [w for s in json.loads((AQUI / "transcricao.json").read_text()) for w in s["palavras"]]
trechos = trechos_de_fala(AQUI / "assets" / "video" / "original.mov")
ant = -1.0
for w in ws:
    w["s"] = round(max(inicio_corrigido(w["s"], trechos), ant + 0.06), 3)
    ant = w["s"]
# o Whisper separa "lembre -se" e escreve "240 -300"
TEXTO = {92: "lembre-se", 93: "", 117: "240", 118: "a 300"}


def palavra(i, caixa_alta=False):
    t = TEXTO.get(i, ws[i]["t"])
    if caixa_alta:
        return re.sub(r"[.,:;?]+$", "", t).upper()
    return t


def junta(a, b, caixa_alta=False):
    return " ".join(p for p in (palavra(i, caixa_alta) for i in range(a, b + 1)) if p)


def n(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


# ── legendas: (primeira palavra, última palavra) ou ("M", [(a, b), ...]) para as maiúsculas (uma tupla por linha) ──
L = [
    (0, 3), ("M", [(4, 4), (5, 5)]), (6, 9), ("M", [(10, 12), (13, 14)]), ("M", [(15, 17), (18, 19)]),
    (20, 21), (22, 23), (24, 24), (25, 27), (28, 30), (31, 32), ("M", [(33, 33), (34, 34)]),
    (35, 36), (37, 39), (40, 42), (43, 45), (46, 49),
    (50, 52), (53, 55), (56, 58), ("M", [(59, 59), (60, 60)]),
    (61, 61), (62, 66), (67, 68), (69, 70), (71, 73), (74, 76), (77, 79), (80, 82),
    (83, 83), (84, 87), ("M", [(88, 89), (90, 91)]), (92, 95), (96, 98), ("M", [(99, 100), (101, 103)]),
    (104, 107), (108, 109), (110, 113), (114, 116), ("M", [(117, 119)]), (120, 123),
    (124, 127), (128, 130), ("M", [(131, 132)]), (133, 134), (135, 138),
    (139, 140), (141, 143), ("M", [(144, 144), (145, 145)]), (146, 149),
    (150, 151), (152, 154), (155, 158), (159, 163), ("M", [(164, 164), (165, 166)]),
    (167, 171), ("M", [(172, 173), (174, 174)]),
]
primeira = lambda e: e[0] if e[0] != "M" else e[1][0][0]
ultima = lambda e: e[1] if e[0] != "M" else e[1][-1][1]
assert primeira(L[0]) == 0 and ultima(L[-1]) == len(ws) - 1
assert all(primeira(b) == ultima(a) + 1 for a, b in zip(L, L[1:])), "as legendas têm que cobrir todas as palavras"

Y_LEGENDA = 1159                 # meio da linha da legenda (a altura que ela aprovou no "pesar")
Y_MAIUSC = 1107                  # meio do bloco de maiúsculas
FIM_FALA = round(ws[-1]["e"] + 0.15, 3)
ENTRADAS_REF = {
    "agachamento": (-360, 0.47, 0.30),   # "SÓ FAZENDO AGACHAMENTO": desce de 360 px em 0,47 s
    "nao_e_isso": (-170, 0.38, 0.30),    # "NÃO É ISSO!": desce de 170 px em 0,38 s
    "projecao": (-235, 0.12, 0.12),      # "A PROJEÇÃO": desce rápido, 0,12 s
    "harmonizacao": (200, 0.22, 0.13),   # "HARMONIZAÇÃO GLÚTEA": sobe de baixo, 0,22 s
    "sobe": (110, 0.28, 0.2),            # sem imagens: chega de baixo enquanto a fina sobe para cima dele
}
# o gancho "PREENCHIMENTO / GLÚTEO" entra devagar de cima, como o "ESPERANDO / PELO VERÃO"
ENTRADA = {4: "agachamento", 117: "projecao", 131: "projecao"}
# "UM TERÇO" cai no close da seringa (55,70–56,60 s), claro embaixo: ali o bloco sobe para cima da blusa escura dela e
# sai no corte para o take seguinte
NO_CLOSE = {131: (700, 1698 / FPS)}
html_l, js_l, entradas_maiusc = [], [], []
for k, e in enumerate(L):
    ini = ws[primeira(e)]["s"]
    ult = ws[ultima(e)]
    prox = ws[primeira(L[k + 1])]["s"] if k + 1 < len(L) else DUR
    fim = prox if prox - ult["e"] < 0.7 else round(ult["e"] + 0.3, 3)
    fim = min(fim, DUR) if k + 1 < len(L) else FIM_FALA
    gid = f"g{k + 1}"
    if e[0] == "M":
        linhas = "".join(f'<div class="ml">{junta(a, b, True)}</div>' for a, b in e[1])
        # com acento em maiúscula da 2ª linha em diante (GLÚTEO, HISTÓRIA, AVALIAÇÃO), as linhas coladas da referência
        # (0,84) encostam o acento na linha de cima: ali a entrelinha abre para 0,92
        acento = any(c in "ÁÉÍÓÚÂÊÔÃÕ" for a_, b_ in e[1][1:] for c in junta(a_, b_, True))
        extra = "; line-height:0.92" if acento else ""
        y_m = Y_MAIUSC
        if primeira(e) in NO_CLOSE:
            y_m, corte = NO_CLOSE[primeira(e)]
            fim = min(fim, corte)
        html_l.append(f'<div class="m" id="{gid}" style="top:{y_m}px{extra}">{linhas}</div>')
        seguida = k > 0 and L[k - 1][0] == "M"
        if seguida:
            js_l.append(f'tl.set("#{gid}", {{opacity:1, yPercent:-50}}, {n(ini)});')
        else:
            dy, dur_m, dur_o = ENTRADAS_REF[ENTRADA.get(primeira(e), "nao_e_isso")]
            js_l += [f'tl.fromTo("#{gid}", {{y:{dy}, yPercent:-50}}, {{y:0, yPercent:-50, duration:{dur_m}, ease:"power1.out"}}, '
                     f'{n(ini)});',
                     f'tl.fromTo("#{gid}", {{opacity:0}}, {{opacity:1, duration:{dur_o}, ease:"none"}}, {n(ini)});']
        js_l.append(f'tl.set("#{gid}", {{opacity:0}}, {n(fim)});')
        entradas_maiusc.append((ini, seguida))
    else:
        html_l.append(f'<div class="c" id="{gid}" style="top:{Y_LEGENDA}px">{junta(e[0], e[1])}</div>')
        js_l += [f'tl.set("#{gid}", {{opacity:1}}, {n(ini)});', f'tl.set("#{gid}", {{opacity:0}}, {n(fim)});']
html_l = ['<div id="txt">'] + html_l + ['</div>']

# ── assinatura no fim (referência: "Dra Enyla / Cerqueira" em pincel, aparecendo da esquerda depois da fala) ──
ASSIN_T = FIM_FALA               # quando a última legenda sai (o vídeo-base tem o último quadro parado até o fim)
# como entra (medido na referência, 71,5–72,0 s): aparece em 0,45 s (opacidade linear), subindo 16 px e passando de
# 105% para 100%, com uma cortina suave da esquerda para a direita ao longo da inclinação (o fim do sobrenome por último)
html_l.append('''<div id="assin"><div id="assin-in"><div id="assin-an" data-layout-allow-overlap>
      <span class="w dra">Dra</span><span class="w nome1">Nádia</span><span class="w nome2">Resende</span>
    </div></div></div>''')
js_l += [f'tl.set("#assin", {{opacity:1}}, {n(ASSIN_T)});',
         f'tl.fromTo("#assin-an", {{opacity:0}}, {{opacity:1, duration:0.45, ease:"none"}}, {n(ASSIN_T)});',
         f'tl.fromTo("#assin-an", {{y:16, scale:1.05}}, {{y:0, scale:1, duration:0.45, ease:"power1.out"}}, {n(ASSIN_T)});',
         f'tl.fromTo("#assin-in", {{"--w":"0%"}}, {{"--w":"135%", duration:0.4, ease:"power1.out"}}, {n(ASSIN_T)});']

# Assinatura (3ª versão): a letra de pincel da referência tem traço de peso médio e quase uniforme (~9 px), o E de
# dois laços, o y com laço e bem inclinada. Comparadas na mesma escala (scratchpad, fontes-assin): a Mr Dafoe das
# outras versões tem traço de ~14 px e contraste forte; a Satisfy (Apache 2.0) tem o peso e os laços da referência,
# e com mais 10° de inclinação fica com a mesma inclinação.
# Legendas: Roboto 300. Na 4ª versão troquei pela FreeSans afinada (o desenho da Helvetica) e a cliente achou
# "horrível": preferiu a Roboto da 3ª, que voltou (5ª versão), só com a legenda mais baixa.
# 2ª versão (18/11: "as fontes não estão nada iguais"): a referência é Helvetica Neue (o R de perna reta, o G com
# esporão, o "a" com rabinho, letras coladas): UltraLight nas maiúsculas e nas duas linhas finas do título, Light
# nas legendas, Bold no "O CLIMA?". A Inter da 1ª versão é mais larga e tem outro "a" e outro G. Entre as livres,
# comparadas na mesma escala da referência (scratchpad, comparar2/3): Roboto Thin e Light, com as letras coladas,
# ficaram as mais parecidas; o negrito é a FreeSans Bold (o clone da Helvetica Bold do GNU FreeFont).
FONTES = "".join(
    f'\n    @font-face {{ font-family: "Roboto Ref"; font-weight: {p}; src: url("assets/fonts/Roboto-{p}.woff2") format("woff2"); }}'
    for p in (100, 300)) + \
    '\n    @font-face { font-family: "Helvetica Ref"; font-weight: 700; src: url("assets/fonts/FreeSansBold.ttf"); }' + \
    '\n    @font-face { font-family: "Assinatura"; src: url("assets/fonts/Satisfy-400.woff2") format("woff2"); }'
# 3ª versão (18/11: "não quero nenhum contorno nas fontes, nenhuma sombra, nenhum contorno preto; igualzinho tá no
# vídeo"): como na referência, letra branca pura, sem sombra nenhuma
SOMBRA = "none"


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


# a assinatura da referência ocupa x 280–837 e y 1067–1350 (1080×1920), inclinada uns 9°: "Dra" pequeno à esquerda,
# o nome grande e o sobrenome embaixo começando logo depois do "Dra"
# na referência: "Dra" x 280–405 / y 1165–1235, "Enyla" x 435–765 / y 1075–1215, "Cerqueira" x 315–840 / y 1195–1350
ASSIN_X, ASSIN_Y = 220, 1089
DRA, NOME1, NOME2 = (30, 95, 80), (196, 31, 140), (74, 161, 140)   # (x, y dentro do bloco inclinado, tamanho)
# DEPURAR_ASSINATURA=1 pinta cada palavra de uma cor para medir onde caiu
COR_DEP = ("#FF0000", "#00FF00", "#0000FF") if os.environ.get("DEPURAR_ASSINATURA") else ("#FFFFFF",) * 3
css_l = f"""    .c {{ position: absolute; left: 60px; width: 960px; transform: translateY(-50%); text-align: center; opacity: 0;
         font-family: "Roboto Ref"; font-weight: 300; font-size: 59px; line-height: 1.1; letter-spacing: -0.055em;
         color: #FFFFFF; text-shadow: {SOMBRA}; white-space: nowrap; }}
    .m {{ position: absolute; left: 20px; width: 1040px; transform: translateY(-50%); text-align: center; opacity: 0;
         font-family: "Roboto Ref"; font-weight: 100; font-size: 98px; line-height: 0.84; letter-spacing: -0.052em;
         color: #FFFFFF; text-shadow: {SOMBRA}; }}
    .ml {{ white-space: nowrap; }}
    #txt {{ position: absolute; inset: 0; }}
    #assin {{ position: absolute; inset: 0; opacity: 0; }}
    #assin-in {{ position: absolute; left: {ASSIN_X}px; top: {ASSIN_Y}px; width: 760px; height: 380px;
                transform: rotate(-9deg); transform-origin: 0 0; --w: 0%;
                -webkit-mask-image: linear-gradient(90deg, #000 calc(var(--w) - 35%), transparent var(--w));
                mask-image: linear-gradient(90deg, #000 calc(var(--w) - 35%), transparent var(--w)); }}
    #assin-an {{ position: absolute; inset: 0; transform-origin: 50% 50%; opacity: 0; }}
    .w {{ position: absolute; font-family: "Assinatura"; color: #FFFFFF; line-height: 1; text-shadow: {SOMBRA};
          white-space: nowrap; transform: skewX(-10deg); transform-origin: 0 100%; }}
    .dra {{ left: {DRA[0]}px; top: {DRA[1]}px; font-size: {DRA[2]}px; color: {COR_DEP[0]}; }}
    .nome1 {{ left: {NOME1[0]}px; top: {NOME1[1]}px; font-size: {NOME1[2]}px; color: {COR_DEP[1]}; }}
    .nome2 {{ left: {NOME2[0]}px; top: {NOME2[1]}px; font-size: {NOME2[2]}px; color: {COR_DEP[2]}; }}"""
(AQUI / "compositions").mkdir(exist_ok=True)
(AQUI / "compositions" / "legendas-preench.html").write_text(composicao("legendas-preench", css_l, "    " + "\n    ".join(html_l), js_l))

# ── transições e sons ───────────────────────────────────────────────────────────────────────────────────────
# em cada corte do vídeo-base (montar_video.py) uma transição de movimento, sem luz:
#   zoom     o quadro que sai cresce e borra em 0,14 s; o que entra chega borrado e maior e assenta em 0,34 s
#   chicote  o quadro corre de lado, borrado, em 0,12 s; o seguinte chega do outro lado em 0,3 s (trocas de ângulo)
#   corte    corte seco com o empurrão discreto de câmera (1,045 → 1)
#   seco     corte seco (os closes da seringa, os itens da lista, o P&B)
TRANSICOES = {157: "zoom", 230: "chicote", 287: "seco", 304: "seco", 352: "zoom", 482: "corte", 592: "chicote",
              667: "chicote", 767: "zoom", 817: "seco", 850: "seco", 937: "seco", 997: "seco", 1048: "chicote",
              1115: "corte", 1178: "seco", 1232: "zoom", 1304: "chicote", 1351: "chicote", 1425: "zoom", 1605: "corte",
              1671: "seco", 1698: "seco", 1731: "corte", 1770: "zoom", 1917: "corte", 2026: "zoom", 2160: "corte",
              2245: "chicote"}
PB_INI = 1178 / FPS
ANTES = {"zoom": 0.14, "chicote": 0.12}


def sai(sel, tipo, t):
    """O quadro que sai, nos instantes antes do corte."""
    if tipo == "zoom":
        return [f'tl.fromTo("{sel}", {{scale:1, filter:"blur(0px)"}}, {{scale:1.15, filter:"blur(10px)", duration:0.14, '
                f'ease:"power2.in", immediateRender:false}}, {n(t - 0.14)});']
    if tipo == "chicote":
        return [f'tl.fromTo("{sel}", {{x:0, scale:1, filter:"blur(0px)"}}, {{x:-90, scale:1.18, filter:"blur(16px)", '
                f'duration:0.12, ease:"power2.in", immediateRender:false}}, {n(t - 0.12)});']
    return []


def entra(sel, tipo, t):
    """O quadro que entra, a partir do corte."""
    if tipo == "zoom":
        return [f'tl.fromTo("{sel}", {{scale:1.15, filter:"blur(10px)"}}, {{scale:1, filter:"blur(0px)", duration:0.34, '
                f'ease:"expo.out", immediateRender:false}}, {n(t)});']
    if tipo == "chicote":
        return [f'tl.fromTo("{sel}", {{x:90, scale:1.18, filter:"blur(16px)"}}, {{x:0, scale:1, filter:"blur(0px)", '
                f'duration:0.3, ease:"power3.out", immediateRender:false}}, {n(t)});']
    if tipo == "corte":
        return [f'tl.fromTo("{sel}", {{scale:1.045}}, {{scale:1, duration:0.45, ease:"expo.out", immediateRender:false}}, {n(t)});']
    return []


js_raiz = []
for q, tipo in sorted(TRANSICOES.items()):
    js_raiz += sai(".cam", tipo, q / FPS) + entra(".cam", tipo, q / FPS)

# sons: um em cada corte e em cada palavra de impacto, nunca dois a menos de 0,4 s; só sons de edição
SOM_CORTE = {"zoom": ("whoosh-rapido", 0.55), "chicote": ("whoosh", 0.5), "corte": ("whoosh", 0.4)}
sons = [{"t": PB_INI + 0.01, "som": "impacto", "vol": 0.6},                              # o grave da entrada do P&B
        {"t": FIM_FALA, "som": "brilho", "vol": 0.6}, {"t": FIM_FALA + 0.02, "som": "impacto", "vol": 0.35}]
sons += [{"t": q / FPS, "som": "click-tecla", "vol": 0.55} for q in (937, 997)]          # a lista, item a item
sons += [{"t": q / FPS, "som": "whoosh-rapido", "vol": 0.4} for q in (287, 817, 1671)]   # os closes da seringa
for q, tipo in sorted(TRANSICOES.items()):
    if tipo in SOM_CORTE and all(abs(q / FPS - s_["t"]) > 0.4 for s_ in sons):
        som, vol = SOM_CORTE[tipo]
        sons.append({"t": q / FPS - (0.06 if tipo in ANTES else 0), "som": som, "vol": vol})
for t, seguida in entradas_maiusc:                                                     # as palavras de impacto
    if not seguida and all(abs(t - s_["t"]) > 0.4 for s_ in sons):
        sons.append({"t": t, "som": "whoosh-rapido", "vol": 0.5})
sons.sort(key=lambda s: s["t"])

plano = {
    "video": "assets/video/base.mp4",
    "video_original": "assets/video/original.mov",      # a voz e a música dela, sem mudar nada
    "video_tem_audio": True,
    "duracao": DUR,
    "cores": {"texto": "#FFFFFF", "destaque": "#FFFFFF", "destaque_escuro": "#FFFFFF", "brilho": False, "vazamento": "#FF7A2E"},
    "legendas": [],
    "fotos": [],
    "transicoes": [],
    "extras": [{"id": "legendas-preench", "src": "compositions/legendas-preench.html", "z": 7}],
    "js_raiz": js_raiz,
    "sfx_extra": sons,
    "volume_efeitos": 0.5,
}
(AQUI / "plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1))
subprocess.run(["python3", str(SCRIPTS / "gerar.py"), str(AQUI)], check=True)
print(f"ok: {len(L)} legendas ({sum(1 for e in L if e[0] == 'M')} em maiúsculas), {len(sons)} sons extras")
