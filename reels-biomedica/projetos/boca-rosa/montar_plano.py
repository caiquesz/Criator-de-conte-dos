"""Edição do "Caso Boca Rosa" (Dra. Nádia, 22/12; quadro de famosas).
Escreve compositions/legendas-br.html, compositions/clipes-br.html, compositions/motion-fim.html, o plano.json e roda o
gerar.py.

Uso: python3 montar_video.py; python3 preparar_clipes.py; python3 montar_plano.py   (na pasta do projeto)

O pedido (22/12): "quero ele tipo da Virgínia, seguindo também essa estética que a gente está usando agora; a ideia
dele é fundo esfumado, é para usar igual o da Virgínia"; os três vídeos da Boca Rosa "em qualquer momento do vídeo,
desde que seja mostrando o glúteo"; "usando as referências de antes e depois que eu te mostrei"; "as mesmas fontes, a
mesma estética que a gente vem usando". Então:
  - **do Caso Virgínia**: o gancho em tela dividida esfumada (a Boca Rosa no alto, dissolvendo no vídeo dela) e a
    abertura do quadro em tela cheia numa pausa logo depois do gancho (sem luz nem véu: regra do Verão). 3ª versão ("a
    entrada do caso, na hora que fala caso Boca Rosa, achei bem sem graça"): o grave da música volta no instante em que
    ela entra, empurrando o vídeo dela para o lado (chicote com desfoque); seis planos do glúteo, um por tempo, em
    velocidade normal e com tranco de zoom; "CASO" sobe no 2º tempo e BOCA ROSA chega no 3º, as letras se juntando de
    longe; sai empurrada pelo 2º take;
  - **da referência do antes e depois (a dentista)**, com os vídeos no lugar das fotos: o par lado a lado com o fio
    branco no meio no "o ácido hialurônico, que projeta, e o bioestimulador, que sustenta" (cada lado entra quando ela
    diz o produto); a única de cantos arredondados saindo do desfoque no "volume e sustentação, quando trabalhados
    juntos"; os dois no alto, acima da cabeça dela; a tela cheia esmaecendo no "E o que o caso da Boca Rosa traz pra
    gente?";
  - **as legendas do "Posso pesar o clima"** (3ª versão: "uma linha por cada fala; passou de uma linha, troca pra
    próxima"; "baixa um pouco, ficou muito próximo do rosto dela"; "não tô gostando desses riscos"): uma linha por vez
    trocando seca, a fala fina e as palavras que pesam em maiúscula de 84 px, Roboto branca sem sombra, sempre a 1370;
    nenhum risco nem sublinhado; zoom leve em corte seco, P&B no "1 litro até assusta" e o motion final;
  - **música animada**: "World of Magic" (Duckmaw, Epidemic Sound; a que ele escolheu entre as amostras da 3ª
    versão), com a batida cheia voltando na abertura; 4ª versão: 4 dB mais baixa ("a música está um pouco alta").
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

# ── as legendas (3ª versão: "quero uma linha por cada fala; passou de uma linha, troca pra próxima", como no "Posso
#    pesar o clima"): cada uma é uma linha só, a fina (a fala, Roboto 300 59 px) ou a maiúscula (Roboto 300 84 px), e troca
#    seca pela seguinte. Nada empilhado, nada riscado nem sublinhado ("não faz sentido a construção com esse risco").
#    (tipo, primeira palavra, última palavra[, opções]); opções: "palavras" (cada palavra aparece quando ela diz),
#    "desfoca" (aparece saindo do desfoque)
L = [
    ("f", 0, 2), ("b", 3, 5), ("f", 6, 9),                                   # A harmonização glútea / DA BOCA ROSA / ...
    ("f", 10, 15), ("f", 16, 19), ("f", 20, 22),                             # E não foi só pelo retoque, / foi também...
    # (a pausa: a abertura do quadro, CASO / BOCA ROSA)
    ("f", 23, 24), ("f", 25, 28), ("f", 29, 32), ("b", 33, 34),              # Em agosto, / ... / 1 LITRO
    ("f", 35, 36), ("f", 37, 39), ("f", 40, 42),                             # de bioestimulador / e ácido hialurônico.
    ("b", 43, 46),                                                           # 1 LITRO ATÉ ASSUSTA (P&B)
    ("f", 47, 52),                                                           # Mas repara no que vem junto.
    ("b", 53, 54, {"palavras": True}), ("f", 55, 56), ("b", 57, 58),         # DOIS ANOS / de acompanhamento, / VÁRIAS SESSÕES
    ("f", 59, 61), ("b", 62, 64, {"palavras": True}),                        # e agora só / UM PEQUENO RETOQUE
    ("f", 65, 68), ("f", 69, 74), ("b", 75, 78), ("f", 79, 82),              # ... que não foi colocado 1 litro / EM UMA ÚNICA SESSÃO
    ("f", 83, 85), ("b", 86, 87), ("f", 88, 90), ("b", 91, 92),              # o par: QUE PROJETA / QUE SUSTENTA
    ("f", 93, 98), ("b", 99, 100), ("f", 101, 105),                          # Na harm. glútea, essa é a / COMBINAÇÃO PERFEITA
    ("f", 106, 106), ("b", 107, 107, {"desfoca": True}),                     # extremamente / NATURAL
    ("f", 108, 111), ("f", 112, 114), ("f", 115, 117), ("f", 118, 120),      # a única: Porque volume e sustentação, ...
    ("f", 121, 125), ("f", 126, 129), ("f", 130, 132), ("f", 133, 134), ("b", 135, 135), ("f", 136, 139),  # CONSTRUÇÃO
    ("f", 140, 144), ("f", 145, 150),                                        # a tela cheia: E o que o caso / da Boca Rosa...
    ("f", 151, 153), ("f", 154, 157), ("b", 158, 160), ("f", 161, 162),      # ... / COM PRODUTO CERTO / e acompanhamento.
    ("f", 163, 165), ("b", 166, 169), ("f", 170, 172), ("f", 173, 176), ("b", 177, 177),  # ... / AVALIAÇÃO
]
assert L[0][1] == 0 and L[-1][2] == len(ws) - 1
assert all(b[1] == a[2] + 1 for a, b in zip(L, L[1:])), "as legendas têm que cobrir todas as palavras"

Y_TEXTO = 1370                       # 3ª versão: "baixa um pouco as legendas, ficou muito próximo do rosto dela" (era
#   1200: no gancho, com ela de longe, caía no queixo). Aqui fica na mão e no cabelo dela (a parte escura do quadro)
PAUSA_INI, PAUSA_FIM = PAUSA_EM, PAUSA_EM + PAUSA_DUR
# a abertura no tempo da música ("World of Magic", 123,94 por minuto): seis tempos, um plano por tempo
BPM, FASE = 123.94, 0.430            # o bumbo (40–150 Hz) a 123,94 por minuto, o primeiro a 0,430 s do arquivo
BATIDA = 60 / BPM
VOLTA = FASE + 31 * BATIDA           # 15,44 s do arquivo: a batida cheia entra depois de dois tempos sem grave (14,5–15,4 s)
AB_INI = round(PAUSA_INI - 0.22, 3)  # o empurrão de entrada começa com o vídeo dela ainda andando
CORTES = [round(PAUSA_INI + k * BATIDA, 3) for k in range(1, 6)]
AB_FIM = round(PAUSA_FIM + 0.34, 3)  # o empurrão de saída: o 2º take chega andando


def palavra(i, caixa_alta):
    t = TEXTO.get(i, ws[i]["t"])
    return re.sub(r"[.,:;]+$", "", t).upper() if caixa_alta else t


def n(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def w_(i):
    return ws[i]["s"]


html_l, js_l, sons_texto, curtas = [], [], [], []
for k, (tipo, a, b, *op) in enumerate(L):
    op = op[0] if op else {}
    ini = w_(a)
    prox = w_(L[k + 1][1]) if k + 1 < len(L) else DUR
    fim = prox if prox - ws[b]["e"] < 0.7 else round(ws[b]["e"] + 0.3, 3)
    fim = min(fim, MOTION_INI + (0.4 if k == len(L) - 1 else 0))   # a última fica até o cartão cobrir
    if ini < PAUSA_INI:
        fim = min(fim, AB_INI)              # o texto do gancho sai quando a abertura começa a entrar
    if fim - ini < 0.3:
        curtas.append((k, " ".join(palavra(i, False) for i in range(a, b + 1)), round(fim - ini, 2)))
    lid = f"l{k + 1}"
    if op.get("palavras"):
        conteudo = " ".join(f'<span class="pal" id="{lid}p{i}">{palavra(i, True)}</span>' for i in range(a, b + 1))
    else:
        conteudo = " ".join(palavra(i, tipo != "f") for i in range(a, b + 1))
    html_l.append(f'<div class="b r r{tipo}" id="{lid}" style="top:{Y_TEXTO}px">{conteudo}</div>')
    js_l.append(f'tl.set("#{lid}", {{opacity:0}}, {n(fim)});')
    if tipo == "f":                                    # a fala troca seca, como no "Posso pesar o clima"
        js_l.insert(-1, f'tl.set("#{lid}", {{opacity:1}}, {n(ini)});')
    elif op.get("palavras"):
        js_l.insert(-1, f'tl.set("#{lid}", {{opacity:1}}, {n(ini)});')
        for i in range(a, b + 1):
            js_l.insert(-1, f'tl.fromTo("#{lid}p{i}", {{opacity:0}}, {{opacity:1, duration:0.12, ease:"none", immediateRender:false}}, {n(w_(i))});')
            sons_texto.append((w_(i), "click-agudo", 0.6))
    elif op.get("desfoca"):
        js_l.insert(-1, f'tl.fromTo("#{lid}", {{opacity:0, filter:"blur(14px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.5, ease:"power1.out", immediateRender:false}}, {n(ini)});')
        sons_texto.append((ini, "click-agudo", 0.7))
    else:
        js_l.insert(-1, f'tl.fromTo("#{lid}", {{opacity:0}}, {{opacity:1, duration:0.15, ease:"none", immediateRender:false}}, {n(ini)});')
        sons_texto.append((ini, "click-agudo", 0.7))
if curtas:
    print("legendas curtas (< 0,3 s):", curtas)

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
         font-family: "Roboto Ref"; color: #FFFFFF; text-shadow: {SOMBRA}; white-space: nowrap; }}
    .rf {{ font-weight: 300; font-size: 59px; line-height: 1.15; letter-spacing: -0.055em; }}
    .rb {{ font-weight: 300; font-size: 84px; line-height: 0.98; letter-spacing: -0.045em; }}
    .pal {{ opacity: 0; }}"""
(AQUI / "compositions").mkdir(exist_ok=True)
(AQUI / "compositions" / "legendas-br.html").write_text(
    composicao("legendas-br", css_l, "    " + "\n    ".join(html_l), js_l))

# ── os vídeos da Boca Rosa (preparar_clipes.py) ──────────────────────────────────────────────────────────────────
CORTE, DISSOLVE, DESCE = 840, 0.32, 140   # tela dividida: o painel de cima (no lugar dos quadros da parede) e o
#   quanto o vídeo dela desce (a cabeça fica abaixo do painel)
DIVIDIDAS = [(0, 98, "div-praia"), (98, 161, "div-piscina"), (161, 250, "div-quarto")]   # quadros do vídeo final
# 3ª versão: com a legenda mais baixa, o par e a única sobem para o alto, acima da cabeça dela, no lugar dos quadros da
# parede (como a foto "numa faixa no alto com ela embaixo" da referência da dentista); a cabeça dela começa a ~530 px
PAR_X, PAR_Y, PAR_L, PAR_A, FIO = 100, 125, 438, 390, 4
UNI_X, UNI_Y, UNI_L, UNI_A = 210, 115, 660, 400
PAR_E, PAR_D, PAR_FIM = w_(83), w_(88), w_(93) - 0.02      # o que projeta, o que sustenta, a frase seguinte
UNI_INI, UNI_FIM = w_(108), w_(115) - 0.12                  # "Porque volume e sustentação, quando trabalhados juntos,"
CHEIA_INI, CHEIA_FIM = w_(140) - 0.05, w_(151) - 0.02       # "E o que o caso da Boca Rosa traz pra gente?"
PLANOS = [(f"ab-{k + 1}", t0, t1) for k, (t0, t1) in enumerate(zip([AB_INI] + CORTES, CORTES + [AB_FIM]))]
JANELAS = {**{nm: (t0, t1) for nm, t0, t1 in PLANOS}, "par-projeta": (PAR_E, PAR_FIM),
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
# a abertura do quadro (3ª versão: "a entrada do caso, na hora que fala caso Boca Rosa, achei bem sem graça"): o grave
# da música volta no instante em que ela entra (um compasso sem ele logo antes, no fim do gancho); empurra o vídeo dela
# para a esquerda (chicote, com desfoque de movimento) e são seis planos do glúteo, um por tempo, alternando a piscina e
# o quarto, em velocidade normal, cada um com um tranco de zoom; "CASO" sobe no 2º tempo e BOCA ROSA chega no 3º com as
# letras se juntando de longe (saindo do desfoque); sai empurrada pelo 2º take (que já chega andando: nada parado)
LETRAS = "BOCA ROSA"
TOPO_T = Y_TEXTO - 88                  # "CASO" (64 px de linha) + BOCA ROSA (112 px): o meio do bloco em Y_TEXTO
nome_t = "".join(f'<span class="le" id="ab-l{i}">{c}</span>' if c != " " else '<span class="le esp"> </span>'
                 for i, c in enumerate(LETRAS))
html_c.append('<div id="ab">' + "".join(f'<div class="cheia ab-p" id="c-{nm}">{video(nm, t0, t1)}</div>'
                                         for nm, t0, t1 in PLANOS)
              + f'<div id="ab-t" style="top:{TOPO_T}px"><div class="mask"><span class="sobe" id="ab-caso">CASO</span></div>'
              f'<div class="nome">{nome_t}</div></div></div>')
js_c += [f'tl.set("#ab", {{opacity:1}}, {n(AB_INI)});', f'tl.set("#ab", {{opacity:0}}, {n(AB_FIM)});',
         f'tl.fromTo("#ab", {{x:1080, filter:"blur(20px)"}}, {{x:0, filter:"blur(0px)", duration:0.3, ease:"power3.inOut", immediateRender:false}}, {n(AB_INI)});',
         f'tl.to("#ab", {{x:-1080, filter:"blur(20px)", duration:0.34, ease:"power3.inOut"}}, {n(PAUSA_FIM)});',
         f'tl.to("#p-div-quarto", {{x:-1080, filter:"blur(20px)", duration:0.3, ease:"power3.inOut"}}, {n(AB_INI)});']
for nm, t0, t1 in PLANOS:
    js_c += [f'tl.set("#c-{nm}", {{opacity:1}}, {n(t0 - 0.005)});', f'tl.set("#c-{nm}", {{opacity:0}}, {n(t1 - 0.005)});',
             f'tl.fromTo("#v-{nm}", {{scale:1.14}}, {{scale:1, duration:0.42, ease:"expo.out", immediateRender:false}}, {n(t0)});']
T_CASO, T_NOME = CORTES[0], CORTES[1]
js_c.append(f'tl.fromTo("#ab-caso", {{yPercent:110}}, {{yPercent:0, duration:0.35, ease:"power3.out"}}, {n(T_CASO)});')
meio = (len(LETRAS) - 1) / 2
for i, c in enumerate(LETRAS):           # as letras chegam de longe, cada uma da sua distância do meio, e se juntam
    if c != " ":
        js_c.append(f'tl.fromTo("#ab-l{i}", {{x:{round((i - meio) * 70)}, opacity:0, filter:"blur(10px)"}}, '
                    f'{{x:0, opacity:1, filter:"blur(0px)", duration:0.6, ease:"expo.out"}}, {n(T_NOME)});')
# o par lado a lado com o fio branco no meio (referência do antes e depois): cresce de leve ao entrar; o lado do
# bioestimulador entra quando ela diz o produto, e o fio só com ele (4ª versão: sozinho, na borda do primeiro, o fio
# parecia uma bordinha branca); sai num esmaecer rápido antes da frase seguinte
html_c.append(f'<div class="par" id="par"><div class="lado" id="par-e">{video("par-projeta", PAR_E, PAR_FIM)}</div>'
              f'<i id="fio"></i><div class="lado" id="par-d">{video("par-sustenta", PAR_D, PAR_FIM)}</div></div>')
js_c += [f'tl.fromTo("#par", {{opacity:0, scale:0.86}}, {{opacity:1, scale:1, duration:0.4, ease:"power2.out", immediateRender:false}}, {n(PAR_E)});',
         f'tl.fromTo("#fio", {{scaleY:0}}, {{scaleY:1, duration:0.4, ease:"power2.out", immediateRender:false}}, {n(PAR_D)});',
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
    #ab-t .nome {{ font-size: 112px; line-height: 112px; letter-spacing: -0.03em; }}
    #ab-t .le {{ display: inline-block; opacity: 0; }}
    #ab-t .esp {{ width: 0.26em; }}"""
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
        # a abertura: um whoosh em cada empurrão, um clique no "CASO" e o whoosh rápido (pico a 0,144 s) no nome; os
        # cortes de plano ficam só com a música (o grave volta no instante em que ela entra)
        {"t": round(AB_INI - 0.05, 3), "som": "whoosh", "vol": 0.6},
        {"t": T_CASO, "som": "click-agudo", "vol": 0.5},
        {"t": round(T_NOME - 0.144, 3), "som": "whoosh-rapido", "vol": 0.55},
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
for t, som, vol in sorted(sons_texto):                                                 # as maiúsculas
    if all(abs(t - s_["t"]) > 0.25 for s_ in sons):
        sons.append({"t": t, "som": som, "vol": vol})
sons.sort(key=lambda s: s["t"])

# música (4ª versão: "eu gostei da música World of Magic", uma das amostras da 3ª; "a música está um pouco alta"):
# "World of Magic" (Duckmaw, Epidemic Sound), funky house, 123,94 por minuto. O gancho vai na introdução (grave leve),
# os dois tempos sem grave caem no fim dele e a batida cheia entra no instante em que a abertura entra. 15 dB abaixo da
# voz (eram 11) e subindo 6 nas pausas
INICIO_TRILHA = round(VOLTA - PAUSA_INI, 4)
TRILHA = {"src": "assets/musica/ES_World-of-Magic-Duckmaw.mp3", "inicio_trilha": INICIO_TRILHA, "fade_in": 0.3,
          "fade_out": 2.0, "abaixo_da_voz_db": 15, "sobe_nas_pausas_db": 6}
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
print(f"ok: {len(L)} legendas de uma linha, {sum(1 for l in L if l[0] != 'f')} em maiúsculas, {len(sons)} sons extras; "
      f"par {PAR_E:.2f}–{PAR_FIM:.2f}, única {UNI_INI:.2f}–{UNI_FIM:.2f}, cheia {CHEIA_INI:.2f}–{CHEIA_FIM:.2f}; "
      f"trilha a partir de {INICIO_TRILHA} s")
