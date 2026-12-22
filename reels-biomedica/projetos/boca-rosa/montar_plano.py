"""Edição do "Caso Boca Rosa" (Dra. Nádia, 22/12; quadro de famosas).
Escreve compositions/legendas-br.html, compositions/clipes-br.html, compositions/motion-fim.html, o plano.json e roda o
gerar.py.

Uso: python3 montar_video.py; python3 preparar_clipes.py; python3 montar_plano.py   (na pasta do projeto)

O pedido (22/12): "quero ele tipo da Virgínia, seguindo também essa estética que a gente está usando agora; a ideia
dele é fundo esfumado, é para usar igual o da Virgínia"; os três vídeos da Boca Rosa "em qualquer momento do vídeo,
desde que seja mostrando o glúteo"; "usando as referências de antes e depois que eu te mostrei"; "as mesmas fontes, a
mesma estética que a gente vem usando". Então:
  - **do Caso Virgínia**: o gancho em tela dividida esfumada (a Boca Rosa no alto, dissolvendo no vídeo dela) e a
    abertura do quadro em tela cheia numa pausa logo depois do gancho, agora sem luz nem véu (regra do Verão): o vídeo
    dela entra saindo do desfoque, "CASO" pequeno espaçado e BOCA ROSA gigante, letra por letra;
    **2ª versão** ("achei a entrada do caso um pouco sem graça, dá uma mais animada"): a abertura vira uma montagem no
    tempo da música (seis tempos a 115 batidas por minuto, 3,13 s): entra empurrando o vídeo dela para o lado (chicote,
    com desfoque de movimento), três planos do glúteo trocando a cada dois tempos com um tranco de zoom, "CASO" e
    BOCA / ROSA subindo de uma máscara no tempo, um traço sublinhando o nome, e sai empurrada pelo 2º take;
  - **da referência do antes e depois (a dentista)**, com os vídeos no lugar das fotos: o par lado a lado com o fio
    branco no meio, crescendo de leve, no "o ácido hialurônico, que projeta, e o bioestimulador, que sustenta" (cada
    lado entra quando ela diz o produto); a única de cantos arredondados saindo do desfoque no "volume e sustentação,
    quando trabalhados juntos"; a tela cheia esmaecendo no "E o que o caso da Boca Rosa traz pra gente?";
  - **da estética de sempre** (o "Menos é mais" v3; 2ª versão: "a letra maiúscula ficou muito grande"; "mantenha o
    minimalismo de sempre, a do bioestimulador eu não gostei"): Roboto, tudo branco e sem sombra, o texto sempre com o
    meio na mesma altura (1200), maiúsculas de 84 px (nada das palavras gigantes do Bioestimulador v4), zoom leve em corte
    seco, P&B numa frase só (o "1 litro até assusta"), o único risco do vídeo ("1 LITRO EM UMA ÚNICA SESSÃO": não foi
    assim) e um sublinhado só (CONSTRUÇÃO: é assim), música por baixo e o motion final;
  - **música animada** (2ª versão): "Disco con Tutti" (Kevin MacLeod, CC BY 4.0), com um tempo forte caindo no começo da
    abertura.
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
from montar_video import (FPS, MOTION_DUR, MOTION_INI, PAUSA_DUR, PAUSA_EM, PB, Q, T, TAKES, TOTAL,  # noqa: E402
                          ZOOMS)
from preparar_clipes import CLIPES, PRE  # noqa: E402

DUR = round(TOTAL / FPS, 4)
ws = [w for s in json.loads((AQUI / "transcricao.json").read_text()) for w in s["palavras"]]
trechos = trechos_de_fala(AQUI / "assets" / "video" / "original.mov")
ant = -1.0
for w in ws:
    w["s"] = round(max(inicio_corrigido(w["s"], trechos), ant + 0.06), 3)
    ant = w["s"]
# os tempos do vídeo final (depois da pausa da abertura, tudo anda PAUSA_DUR)
for w in ws:
    w["s"], w["e"] = round(T(w["s"]), 3), round(T(w["e"]), 3)
TEXTO = {4: "Boca", 5: "Rosa", 146: "Boca", 147: "Rosa", 39: "hialurônico.", 85: "hialurônico,", 79: "Associou"}

# ── os blocos: cada um, uma lista de linhas (tipo, primeira palavra, última palavra[, opções]) ──────────────────────
#   f: fina (a fala, Roboto 300 59 px)   b: maiúscula (Roboto 300 84 px, como no "Menos é mais")
#   opções: "risco": instante (do original) em que o traço começa; "sublinha": o traço por baixo; "palavras": cada palavra
#   aparece na hora em que ela diz; "desfoca": aparece saindo do desfoque
BLOCOS = [
    [("f", 0, 2), ("b", 3, 5), ("f", 6, 9)],                                        # A harmonização glútea / DA BOCA ROSA
    [("f", 10, 15)],                                                                # E não foi só pelo retoque,
    [("f", 16, 19), ("f", 20, 22)],                                                 # foi também pela quantidade / ...
    # (a pausa: a abertura do quadro, CASO / BOCA ROSA)
    [("f", 23, 24), ("f", 25, 28)],                                                 # Em agosto, / o médico dela contou
    [("f", 29, 32), ("b", 33, 34)],                                                 # que o protocolo totalizava / 1 LITRO
    [("f", 35, 36), ("f", 37, 39)],                                                 # de bioestimulador / e ácido hial.
    [("f", 40, 42)],                                                                # E falando assim,
    [("b", 43, 44), ("b", 45, 46)],                                                 # 1 LITRO / ATÉ ASSUSTA (P&B)
    [("f", 47, 52)],                                                                # Mas repara no que vem junto.
    # o que vem junto, palavra por palavra
    [("b", 53, 54, {"palavras": True}), ("f", 55, 56)],                             # DOIS ANOS / de acompanhamento,
    [("b", 57, 58)],                                                                # VÁRIAS SESSÕES
    [("f", 59, 61), ("b", 62, 64, {"palavras": True})],                             # e agora só / UM PEQUENO RETOQUE
    [("f", 65, 68)],                                                                # Mas é importante pontuar
    # o único risco do vídeo: não foi assim
    #   (o "Associou os dois produtos" entra embaixo, com o riscado ainda na tela: não foi assim, foi assim)
    [("f", 69, 72), ("b", 73, 74, {"risco": 27.06}), ("b", 75, 78, {"risco": 27.48}), ("f", 79, 82)],
    # o par (cada lado entra com o produto)
    [("f", 83, 85), ("b", 86, 87)],                                                 # O ácido hialurônico, / QUE PROJETA
    [("f", 88, 90), ("b", 91, 92)],                                                 # e o bioestimulador, / QUE SUSTENTA
    [("f", 93, 95)],                                                                # Na harmonização glútea,
    [("f", 96, 98), ("b", 99, 100)],                                                # essa é a / COMBINAÇÃO PERFEITA
    [("f", 101, 105)],                                                              # e que entrega um resultado
    [("f", 106, 106), ("b", 107, 107, {"desfoca": True})],                          # extremamente / NATURAL
    # a única de cantos arredondados
    [("f", 108, 111)],                                                              # Porque volume e sustentação,
    [("f", 112, 114)],                                                              # quando trabalhados juntos,
    [("f", 115, 117), ("f", 118, 120)],                                             # trazem um resultado / ainda mais h.
    [("f", 121, 125)],                                                              # E ela voltou para retocar,
    [("f", 126, 129), ("f", 130, 132)],                                             # o que mostra que / a harm. glútea
    [("f", 133, 134), ("b", 135, 135, {"sublinha": True})],                         # é uma / CONSTRUÇÃO (sublinhada)
    [("f", 136, 139)],                                                              # e não um evento.
    # a tela cheia
    [("f", 140, 147), ("f", 148, 150)],                                             # E o que o caso da Boca Rosa / ...
    [("f", 151, 153), ("f", 154, 157)],                                             # Que resultado bonito / é constr...
    [("f", 158, 158), ("b", 159, 160), ("f", 161, 162)],                            # com / PRODUTO CERTO / e acomp.
    [("f", 163, 165), ("b", 166, 169)],                                             # O volume dela / É O VOLUME DELA
    [("f", 170, 176), ("b", 177, 177)],                                             # E o seu a gente descobre na / AVAL.
]
linhas_todas = [l for b in BLOCOS for l in b]
assert linhas_todas[0][1] == 0 and linhas_todas[-1][2] == len(ws) - 1
assert all(b[1] == a[2] + 1 for a, b in zip(linhas_todas, linhas_todas[1:])), "os blocos têm que cobrir todas as palavras"

Y_TEXTO = 1200                       # a altura de todo texto, a do "Bioestimulador" (no peito dela, de blusa branca)
PAUSA_INI, PAUSA_FIM = PAUSA_EM, PAUSA_EM + PAUSA_DUR
# a abertura no tempo da música: um tempo forte no começo da pausa, um plano a cada dois tempos
BPM, FASE = 115.0, 0.476             # "Disco con Tutti": o bumbo (40–150 Hz) a 115 por minuto, o primeiro a 0,476 s
BATIDA = 60 / BPM
AB_INI = round(PAUSA_INI - 0.22, 3)  # o empurrão de entrada começa com o vídeo dela ainda andando
C1, C2 = round(PAUSA_INI + 2 * BATIDA, 3), round(PAUSA_INI + 4 * BATIDA, 3)
AB_FIM = round(PAUSA_FIM + 0.34, 3)  # o empurrão de saída: o 2º take chega andando


def palavra(i, caixa_alta):
    t = TEXTO.get(i, ws[i]["t"])
    return re.sub(r"[.,:;]+$", "", t).upper() if caixa_alta else t


def n(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def aparece(l):
    return (l[3] if len(l) > 3 else {}).get("aparece", ws[l[1]]["s"])


def w_(i):
    return ws[i]["s"]


html_l, js_l, sons_texto = [], [], []


for k, bloco in enumerate(BLOCOS):
    ini = aparece(bloco[0])
    ult = ws[bloco[-1][2]]
    prox = aparece(BLOCOS[k + 1][0]) if k + 1 < len(BLOCOS) else DUR
    fim = prox if prox - ult["e"] < 0.7 else round(ult["e"] + 0.3, 3)
    fim = min(fim, MOTION_INI + (0.4 if k == len(BLOCOS) - 1 else 0))   # a última fica até o cartão cobrir
    if ini < PAUSA_INI:
        fim = min(fim, AB_INI)              # o texto do gancho sai quando a abertura começa a entrar
    bid = f"b{k + 1}"
    linhas = []
    js_l += [f'tl.set("#{bid}", {{opacity:1}}, {n(ini)});', f'tl.set("#{bid}", {{opacity:0}}, {n(fim)});']
    for j, l in enumerate(bloco):
        tipo, a, b = l[:3]
        op = l[3] if len(l) > 3 else {}
        lid = f"{bid}l{j}"
        t = aparece(l)
        texto = " ".join(palavra(i, True) for i in range(a, b + 1))
        if op.get("palavras"):
            conteudo = " ".join(f'<span class="pal" id="{lid}p{i}">{palavra(i, True)}</span>' for i in range(a, b + 1))
        else:
            conteudo = " ".join(palavra(i, tipo != "f") for i in range(a, b + 1))
        if "risco" in op:
            conteudo = f'<span class="alvo" id="{lid}a">{conteudo}<i class="risco" id="{lid}r"></i></span>'
        if op.get("sublinha"):
            conteudo = f'<span class="alvo">{conteudo}<i class="sub" id="{lid}s"></i></span>'
        classe = f"r r{tipo}"
        # maiúscula com acento logo abaixo de outra maiúscula: um respiro para o acento não encostar
        if tipo == "b" and j > 0 and bloco[j - 1][0] == "b" and re.search("[ÁÉÍÓÚÂÊÔÃÕ]", conteudo):
            classe += " acento"
        linhas.append(f'<div class="{classe}" id="{lid}">{conteudo}</div>')
        if tipo == "f":
            js_l.append(f'tl.set("#{lid}", {{opacity:1}}, {n(t)});')
        elif op.get("palavras"):
            js_l.append(f'tl.set("#{lid}", {{opacity:1}}, {n(t)});')
            for i in range(a, b + 1):
                js_l.append(f'tl.fromTo("#{lid}p{i}", {{opacity:0}}, {{opacity:1, duration:0.12, ease:"none", immediateRender:false}}, {n(ws[i]["s"])});')
                sons_texto.append((ws[i]["s"], "click-agudo", 0.6))
        elif op.get("desfoca"):
            js_l.append(f'tl.fromTo("#{lid}", {{opacity:0, filter:"blur(14px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.5, ease:"power1.out", immediateRender:false}}, {n(t)});')
            sons_texto.append((t, "click-agudo", 0.7))
        else:
            js_l.append(f'tl.fromTo("#{lid}", {{opacity:0}}, {{opacity:1, duration:0.15, ease:"none", immediateRender:false}}, {n(t)});')
            if not op.get("sublinha"):                       # a linha sublinhada tem o som do traço
                sons_texto.append((t, "click-agudo", 0.7))
        if op.get("sublinha"):
            js_l.append(f'tl.fromTo("#{lid}s", {{scaleX:0}}, {{scaleX:1, duration:0.35, ease:"power2.inOut", immediateRender:false}}, {n(t + 0.2)});')
            sons_texto.append((t + 0.2, "lapis", 0.35))
        if "risco" in op:
            r = T(op["risco"])
            js_l += [f'tl.fromTo("#{lid}r", {{scaleX:0}}, {{scaleX:1, duration:0.3, ease:"power2.inOut", immediateRender:false}}, {n(r)});',
                     f'tl.to("#{lid}a", {{opacity:0.62, duration:0.2, ease:"none"}}, {n(r + 0.3)});']
            sons_texto.append((r, "lapis", 0.4))
    html_l.append(f'<div class="b" id="{bid}" style="top:{Y_TEXTO}px">{"".join(linhas)}</div>')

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
    .rb {{ font-weight: 300; font-size: 84px; line-height: 0.98; letter-spacing: -0.045em; }}
    .pal {{ opacity: 0; }}
    .acento {{ padding-top: 14px; }}
    .alvo {{ position: relative; display: inline-block; }}
    .risco {{ position: absolute; left: -3%; width: 106%; top: 50%; height: 3px; margin-top: -1px; background: #FFFFFF;
             transform: scaleX(0); transform-origin: 0 50%; }}
    .sub {{ position: absolute; left: 0; width: 100%; bottom: -12px; height: 3px; background: #FFFFFF;
           transform: scaleX(0); transform-origin: 0 50%; }}"""
(AQUI / "compositions").mkdir(exist_ok=True)
(AQUI / "compositions" / "legendas-br.html").write_text(
    composicao("legendas-br", css_l, "    " + "\n    ".join(html_l), js_l))

# ── os vídeos da Boca Rosa (preparar_clipes.py) ──────────────────────────────────────────────────────────────────
CORTE, DISSOLVE, DESCE = 840, 0.32, 140   # tela dividida: o painel de cima (no lugar dos quadros da parede) e o
#   quanto o vídeo dela desce (a cabeça fica abaixo do painel e o texto a 1200 cai no peito dela, como no resto)
DIVIDIDAS = [(0, 98, "div-praia"), (98, 161, "div-piscina"), (161, 250, "div-quarto")]   # quadros do vídeo final
PAR_X, PAR_Y, PAR_L, PAR_A, FIO = 100, 1300, 438, 420, 4
UNI_X, UNI_Y, UNI_L, UNI_A = 150, 1300, 780, 480
PAR_E, PAR_D, PAR_FIM = w_(83), w_(88), w_(93) - 0.02      # o que projeta, o que sustenta, a frase seguinte
UNI_INI, UNI_FIM = w_(108), w_(115) - 0.12                  # "Porque volume e sustentação, quando trabalhados juntos,"
CHEIA_INI, CHEIA_FIM = w_(140) - 0.05, w_(151) - 0.02       # "E o que o caso da Boca Rosa traz pra gente?"
JANELAS = {"ab-1": (AB_INI, C1), "ab-2": (C1, C2), "ab-3": (C2, AB_FIM), "par-projeta": (PAR_E, PAR_FIM),
           "par-sustenta": (PAR_D, PAR_FIM), "unica": (UNI_INI, UNI_FIM), "cheia": (CHEIA_INI, CHEIA_FIM)}
for a, b, nome_c in DIVIDIDAS:   # o último painel continua andando enquanto é empurrado para fora
    JANELAS[nome_c] = (a / FPS, b / FPS if b < 250 else AB_INI + 0.32)
for nome_c, (t0, t1) in JANELAS.items():   # cada vídeo tem que ter quadros para a janela inteira
    precisa = round((t1 - t0) * FPS) + 1
    assert CLIPES[nome_c][6] >= precisa, f"{nome_c}: {CLIPES[nome_c][6]} quadros, a janela pede {precisa}"


def video(nome_c, t0, t1):
    """O vídeo começa PRE quadros antes de aparecer (o 1º quadro carrega a tempo); no começo do vídeo, pula-os."""
    v0, m0 = (0.0, PRE / FPS) if t0 < 0.01 else (t0 - PRE / FPS, 0.0)
    return (f'<video id="v-{nome_c}" class="clip" src="assets/broll/{nome_c}.mp4" data-start="{n(v0)}" '
            f'data-duration="{n(t1 - v0)}" data-media-start="{n(m0)}" muted playsinline></video>')


html_c, js_c = [], []
# tela dividida esfumada do gancho, como na Virgínia: os três vídeos trocam em corte seco nas frases dela
for a, b, nome_c in DIVIDIDAS:
    t0, t1 = JANELAS[nome_c]
    html_c.append(f'<div class="painel" id="p-{nome_c}">{video(nome_c, t0, t1)}</div>')
    js_c.append(f'tl.fromTo("#p-{nome_c}", {{opacity:1}}, {{opacity:1, duration:0.001}}, 0);' if a == 0 else
                f'tl.set("#p-{nome_c}", {{opacity:1}}, {n(t0 - 0.005)});')
    js_c.append(f'tl.set("#p-{nome_c}", {{opacity:0}}, {n(t1 - 0.005)});')
# a abertura do quadro, no tempo da música: empurra o vídeo dela para a esquerda (chicote, com desfoque de movimento),
# três planos do glúteo trocando em corte seco a cada dois tempos, cada um com um tranco de zoom; "CASO" e BOCA / ROSA
# subindo de uma máscara, um traço sublinhando o nome; sai empurrada pelo 2º take (que já chega andando: nada parado)
planos = [("ab-1", AB_INI, C1), ("ab-2", C1, C2), ("ab-3", C2, AB_FIM)]
TOPO_T = Y_TEXTO - 82                  # "CASO" (64 px de linha) + BOCA ROSA (100 px): o meio do bloco em Y_TEXTO
html_c.append('<div id="ab">' + "".join(f'<div class="cheia ab-p" id="c-{nm}">{video(nm, t0, t1)}</div>'
                                         for nm, t0, t1 in planos)
              + f'<div id="ab-t" style="top:{TOPO_T}px"><div class="mask"><span class="sobe" id="ab-caso">CASO</span></div>'
              '<div><span class="nome"><span class="mask"><span class="sobe" id="ab-boca">BOCA</span></span> '
              '<span class="mask"><span class="sobe" id="ab-rosa">ROSA</span></span><i class="sub" id="ab-sub"></i></span></div>'
              '</div></div>')
js_c += [f'tl.set("#ab", {{opacity:1}}, {n(AB_INI)});', f'tl.set("#ab", {{opacity:0}}, {n(AB_FIM)});',
         f'tl.fromTo("#ab", {{x:1080, filter:"blur(20px)"}}, {{x:0, filter:"blur(0px)", duration:0.3, ease:"power3.inOut", immediateRender:false}}, {n(AB_INI)});',
         f'tl.to("#ab", {{x:-1080, filter:"blur(20px)", duration:0.34, ease:"power3.inOut"}}, {n(PAUSA_FIM)});',
         f'tl.to("#p-div-quarto", {{x:-1080, filter:"blur(20px)", duration:0.3, ease:"power3.inOut"}}, {n(AB_INI)});']
for nm, t0, t1 in planos:
    js_c += [f'tl.set("#c-{nm}", {{opacity:1}}, {n(t0 - 0.005)});', f'tl.set("#c-{nm}", {{opacity:0}}, {n(t1 - 0.005)});',
             f'tl.fromTo("#v-{nm}", {{scale:1.13}}, {{scale:1, duration:0.5, ease:"power3.out", immediateRender:false}}, {n(t0)});']
js_c += [f'tl.fromTo("#ab-caso", {{yPercent:110}}, {{yPercent:0, duration:0.4, ease:"power3.out"}}, {n(PAUSA_INI + 0.1)});',
         f'tl.fromTo("#ab-boca", {{yPercent:110}}, {{yPercent:0, duration:0.4, ease:"power3.out"}}, {n(PAUSA_INI + BATIDA)});',
         f'tl.fromTo("#ab-rosa", {{yPercent:110}}, {{yPercent:0, duration:0.4, ease:"power3.out"}}, {n(PAUSA_INI + 1.5 * BATIDA)});',
         f'tl.fromTo("#ab-sub", {{scaleX:0}}, {{scaleX:1, duration:0.4, ease:"power2.inOut", immediateRender:false}}, {n(PAUSA_INI + 2.5 * BATIDA)});']
# o par lado a lado com o fio branco no meio (referência do antes e depois): cresce de leve ao entrar; o lado do
# bioestimulador entra quando ela diz o produto; sai num esmaecer rápido antes da frase seguinte
html_c.append(f'<div class="par" id="par"><div class="lado" id="par-e">{video("par-projeta", PAR_E, PAR_FIM)}</div>'
              f'<i id="fio"></i><div class="lado" id="par-d">{video("par-sustenta", PAR_D, PAR_FIM)}</div></div>')
js_c += [f'tl.fromTo("#par", {{opacity:0, scale:0.86}}, {{opacity:1, scale:1, duration:0.4, ease:"power2.out", immediateRender:false}}, {n(PAR_E)});',
         f'tl.fromTo("#fio", {{scaleY:0}}, {{scaleY:1, duration:0.4, ease:"power2.out", immediateRender:false}}, {n(PAR_E + 0.1)});',
         f'tl.fromTo("#par-d", {{opacity:0, filter:"blur(14px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.4, ease:"power2.out", immediateRender:false}}, {n(PAR_D)});',
         f'tl.to("#par", {{opacity:0, duration:0.22, ease:"none"}}, {n(PAR_FIM - 0.22)});']
# a única de cantos arredondados, saindo do desfoque
html_c.append(f'<div class="unica" id="unica">{video("unica", UNI_INI, UNI_FIM)}</div>')
js_c += [f'tl.fromTo("#unica", {{opacity:0, scale:1.05, filter:"blur(16px)"}}, {{opacity:1, scale:1, filter:"blur(0px)", duration:0.5, ease:"power2.out", immediateRender:false}}, {n(UNI_INI)});',
         f'tl.to("#unica", {{opacity:0, duration:0.25, ease:"none"}}, {n(UNI_FIM - 0.25)});']
# a tela cheia esmaecendo
html_c.append(f'<div class="cheia" id="c-cheia">{video("cheia", CHEIA_INI, CHEIA_FIM)}</div>')
js_c += [f'tl.fromTo("#c-cheia", {{opacity:0, filter:"blur(12px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.45, ease:"sine.inOut", immediateRender:false}}, {n(CHEIA_INI)});',
         f'tl.fromTo("#v-cheia", {{scale:1}}, {{scale:1.05, duration:{n(CHEIA_FIM - CHEIA_INI)}, ease:"none", immediateRender:false}}, {n(CHEIA_INI)});',
         f'tl.to("#c-cheia", {{opacity:0, duration:0.35, ease:"sine.inOut"}}, {n(CHEIA_FIM - 0.35)});']
css_c = f"""    .painel {{ position: absolute; left: 0; top: 0; width: 1080px; height: {CORTE}px; overflow: hidden; opacity: 0;
              -webkit-mask-image: linear-gradient(to bottom, #000 {n((1 - DISSOLVE) * 100)}%, transparent 100%);
              mask-image: linear-gradient(to bottom, #000 {n((1 - DISSOLVE) * 100)}%, transparent 100%); }}
    .painel video {{ position: absolute; left: 0; top: 0; width: 1080px; height: {CORTE}px; object-fit: cover; }}
    .cheia {{ position: absolute; inset: 0; overflow: hidden; opacity: 0; }}
    .cheia video {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; transform-origin: 50% 50%; }}
    .par {{ position: absolute; left: {PAR_X}px; top: {PAR_Y}px; width: {2 * PAR_L + FIO}px; height: {PAR_A}px; opacity: 0;
           transform-origin: 50% 50%; }}
    .par .lado {{ position: absolute; top: 0; width: {PAR_L}px; height: {PAR_A}px; overflow: hidden; }}
    #par-e {{ left: 0; }}
    #par-d {{ left: {PAR_L + FIO}px; }}
    .par .lado video {{ width: {PAR_L}px; height: {PAR_A}px; object-fit: cover; display: block; }}
    #fio {{ position: absolute; left: {PAR_L}px; top: 0; width: {FIO}px; height: {PAR_A}px; background: #FFFFFF;
           transform: scaleY(0); transform-origin: 50% 0; }}
    .unica {{ position: absolute; left: {UNI_X}px; top: {UNI_Y}px; width: {UNI_L}px; height: {UNI_A}px; overflow: hidden;
             border-radius: 26px; opacity: 0; transform-origin: 50% 50%; }}
    .unica video {{ width: {UNI_L}px; height: {UNI_A}px; object-fit: cover; display: block; }}
    #ab {{ position: absolute; inset: 0; overflow: hidden; opacity: 0; }}
    #ab .ab-p video {{ transform-origin: 50% 50%; }}
    #ab-t {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: "Roboto Ref"; color: #FFFFFF;
            font-weight: 300; white-space: nowrap; }}
    #ab-t .mask {{ display: inline-block; overflow: hidden; vertical-align: top; }}
    #ab-t .sobe {{ display: inline-block; }}
    #ab-caso {{ font-size: 40px; line-height: 64px; letter-spacing: 0.42em; padding-left: 0.42em; }}
    #ab-t .nome {{ position: relative; display: inline-block; font-size: 100px; line-height: 100px; letter-spacing: -0.04em; }}
    #ab-t .sub {{ position: absolute; left: 0; width: 100%; bottom: -10px; height: 3px; background: #FFFFFF;
                 transform: scaleX(0); transform-origin: 0 50%; }}"""
(AQUI / "compositions" / "clipes-br.html").write_text(composicao("clipes-br", css_c, "    " + "\n    ".join(html_c), js_c))

# o vídeo dela desce DESCE px enquanto a tela dividida está no alto; sai empurrado pela abertura e o 2º take volta
# empurrando-a (já na altura normal), com o desfoque de movimento
js_raiz = [f'tl.fromTo(".cam", {{y:{DESCE}}}, {{y:{DESCE}, duration:0.001}}, 0);',
           f'tl.fromTo(".cam", {{x:0, filter:"blur(0px)"}}, {{x:-1080, filter:"blur(20px)", duration:0.3, ease:"power3.inOut", immediateRender:false}}, {n(AB_INI)});',
           f'tl.set(".cam", {{y:0}}, {n(PAUSA_FIM - 0.02)});',
           f'tl.fromTo(".cam", {{x:1080, filter:"blur(20px)"}}, {{x:0, filter:"blur(0px)", duration:0.34, ease:"power3.inOut", immediateRender:false}}, {n(PAUSA_FIM)});']

# ── o cartão de fim: o motion final por cima do último take, entrando em 0,4 s ──
css_m = """    #fim { position: absolute; inset: 0; opacity: 0; }
    #fim video { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }"""
corpo_m = (f'    <div id="fim"><video id="v-fim" class="clip" src="assets/video/motion-final.mp4" '
           f'data-start="{n(MOTION_INI)}" data-duration="{n(MOTION_DUR)}" data-media-start="0" muted playsinline></video></div>')
js_m = [f'tl.fromTo("#fim", {{opacity:0}}, {{opacity:1, duration:0.4, ease:"power1.inOut"}}, {n(MOTION_INI)});']
(AQUI / "compositions" / "motion-fim.html").write_text(composicao("motion-fim", css_m, corpo_m, js_m))

# ── sons (um em cada evento, como na referência de blazer marrom) ─────────────────────────────────────────────────
PB_INI = Q(PB[0]) / FPS
sons = [{"t": PB_INI + 0.01, "som": "impacto", "vol": 0.9},                              # o grave do P&B
        # o zoom in (corte seco): o pico do whoosh-rapido (0,144 s) no corte; o do P&B fica só com o grave
        *[{"t": round(Q(z[0]) / FPS - 0.144, 3), "som": "whoosh-rapido", "vol": 0.45} for z in ZOOMS
          if z[0] not in (0, PB[0])],
        # a abertura: um whoosh em cada empurrão, o whoosh rápido (pico a 0,144 s) em cada corte e o lápis no traço
        {"t": round(AB_INI - 0.05, 3), "som": "whoosh", "vol": 0.6},
        {"t": round(C1 - 0.144, 3), "som": "whoosh-rapido", "vol": 0.45},
        {"t": round(C2 - 0.144, 3), "som": "whoosh-rapido", "vol": 0.45},
        {"t": round(PAUSA_INI + 2.5 * BATIDA, 3), "som": "lapis", "vol": 0.3},
        {"t": round(PAUSA_FIM - 0.05, 3), "som": "whoosh", "vol": 0.6},
        # os vídeos dela: o par (um whoosh quando entra, um clique no 2º lado), a única e a tela cheia
        {"t": round(PAR_E - 0.144, 3), "som": "whoosh-rapido", "vol": 0.6},
        {"t": PAR_D, "som": "click", "vol": 0.6},
        {"t": round(UNI_INI - 0.144, 3), "som": "whoosh-rapido", "vol": 0.6},
        {"t": round(CHEIA_INI, 3), "som": "whoosh", "vol": 0.5},
        # um brilho no "harmonioso"
        {"t": w_(120), "som": "brilho", "vol": 0.6},
        # o som do cartão no mesmo instante do vídeo dele (2,0 × volume_efeitos 0,5, como nos outros)
        {"t": MOTION_INI + 0.08 - 1 / FPS, "som": "motion-final", "vol": 2.0}]
# os trocos de vídeo na tela dividida: um clique
sons += [{"t": a / FPS, "som": "click", "vol": 0.5} for a, _, _ in DIVIDIDAS[1:]]
# os cortes dela e as voltas ao plano aberto (no vídeo final; o corte do 1º para o 2º take é a saída da abertura)
for q in sorted((set(TAKES[1:-1]) | {z[1] for z in ZOOMS if z[1] < TAKES[-1]}) - {z[0] for z in ZOOMS}):
    t = Q(q) / FPS
    if all(abs(t - s_["t"]) > 0.3 for s_ in sons):
        sons.append({"t": t, "som": "whoosh", "vol": 0.45})
for t, som, vol in sorted(sons_texto):                                                 # riscos e maiúsculas
    if som == "lapis" or all(abs(t - s_["t"]) > 0.25 for s_ in sons):
        sons.append({"t": t, "som": som, "vol": vol})
sons.sort(key=lambda s: s["t"])

# música: "Disco con Tutti" (Kevin MacLeod, CC BY 4.0, incompetech.com), animada, com um tempo forte no começo da
# abertura; um pouco mais alta que nos outros (11 dB abaixo da voz) e subindo 6 dB na abertura e no cartão
k = -(-(PAUSA_INI - FASE) // BATIDA)
while k % 4 != 3:                    # o grave mais forte cai nos tempos 1 e 3 contando da FASE (medido: 6,4 e 7,2 contra 3,3
    k += 1                           # e 3,5): a abertura começa num deles e os cortes caem nos outros fortes
INICIO_TRILHA = round(FASE + k * BATIDA - PAUSA_INI, 4)
TRILHA = {"src": "assets/musica/Disco_con_Tutti.mp3", "inicio_trilha": INICIO_TRILHA, "fade_in": 0.5, "fade_out": 2.0,
          "abaixo_da_voz_db": 11, "sobe_nas_pausas_db": 6}
plano = {
    "video": "assets/video/base.mp4",
    "video_original": "assets/video/voz.wav",          # o som do original, amostra por amostra, com a pausa e o fim
    "video_tem_audio": True,
    "duracao": DUR,
    "cores": {"texto": "#FFFFFF", "destaque": "#FFFFFF", "destaque_escuro": "#FFFFFF", "brilho": False, "vazamento": "#FF7A2E"},
    "legendas": [],
    "fotos": [],
    "transicoes": [],
    "extras": [{"id": "clipes-br", "src": "compositions/clipes-br.html", "z": 6},
               {"id": "legendas-br", "src": "compositions/legendas-br.html", "z": 7},
               {"id": "motion-fim", "src": "compositions/motion-fim.html", "z": 9}],
    "js_raiz": js_raiz,
    "sfx_extra": sons,
    "volume_efeitos": 0.5,
    "trilha": TRILHA,
}
(AQUI / "plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1))
subprocess.run(["python3", str(SCRIPTS / "gerar.py"), str(AQUI)], check=True)
print(f"ok: {len(BLOCOS)} blocos, {sum(1 for l in linhas_todas if l[0] != 'f')} linhas em maiúsculas, "
      f"{sum(1 for l in linhas_todas if len(l) > 3 and 'risco' in l[3])} riscos, {len(sons)} sons extras; "
      f"par {PAR_E:.2f}–{PAR_FIM:.2f}, única {UNI_INI:.2f}–{UNI_FIM:.2f}, cheia {CHEIA_INI:.2f}–{CHEIA_FIM:.2f}")
