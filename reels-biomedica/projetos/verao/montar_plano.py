"""Edição do "Verão" (Dra. Nádia, 27/11) na estética do "Posso pesar o clima?" (projetos/pesar-o-clima), o último que a
cliente aprovou: "gostei muito assim, ficou muito igual à referência". Ela escolheu esta estética e música leve.
Escreve compositions/abertura-verao.html e compositions/legendas-verao.html, o plano.json e roda o gerar.py.

Uso: python3 montar_video.py; python3 montar_plano.py   (na pasta do projeto)

Tudo como lá (medidas, fontes, movimentos e a 5ª versão de lá: legenda normal mais baixa, na Roboto 300):
  - abertura: "ESPERANDO / PELO / VERÃO" (o que ela diz: "a gente passa o ano todo esperando pelo verão") em três
    linhas à esquerda, as duas primeiras ultrafinas e a última em negrito, com "DRA. NÁDIA / RESENDE" embaixo, sobre o
    zoom com o rosto à direita; sai na luz quente em 4,33 s;
  - legendas finas de 1 a 4 palavras, troca seca; palavras de impacto em maiúsculas ultrafinas, entrando como os blocos
    da referência (as seguidas trocam seco);
  - P&B em "ou um dia de piscina acaba virando motivo de preocupação.", com luz quente na entrada e na saída;
  - a assinatura em pincel (Satisfy) sozinha no fim;
  - sons a 0,5 (o volume que ela aprovou), sem sombra nas letras; música leve por baixo (TRILHA, a opção 2 que ela
    escolheu) e o ronco da rua tirado sem mexer na voz (reduzir_ruido.py: ordem montar_video, reduzir_ruido, montar_plano).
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
QUADROS = 1994                   # o vídeo-base tem o último quadro parado no fim (montar_video.py, CAUDA)
DUR = round(QUADROS / FPS, 4)
ws = [w for s in json.loads((AQUI / "transcricao.json").read_text()) for w in s["palavras"]]
trechos = trechos_de_fala(AQUI / "assets" / "video" / "original.mov")
ant = -1.0
for w in ws:
    w["s"] = round(max(inicio_corrigido(w["s"], trechos), ant + 0.06), 3)
    ant = w["s"]
# o Whisper escreve "constródio" (consultório) e "agente a sua avaliação" (agende a sua avaliação)
TEXTO = {107: "consultório.", 188: "agende"}


def palavra(i, caixa_alta=False):
    t = TEXTO.get(i, ws[i]["t"])
    if caixa_alta:
        return re.sub(r"[.,:;]+$", "", t).upper()
    return t


def n(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


# ── legendas: (primeira palavra, última palavra) ou ("M", [(a, b), ...]) para as maiúsculas (uma tupla por linha) ──
L = [
    (13, 16), (17, 17), ("M", [(18, 18)]), (19, 20), (21, 22),
    (23, 26), (27, 27), (28, 30), (31, 34), (35, 37), ("M", [(38, 39), (40, 41)]), ("M", [(42, 42), (43, 43)]),
    (44, 47), (48, 50), (51, 53), (54, 56), (57, 59), (60, 62), (63, 64), ("M", [(65, 65), (66, 66)]),
    (67, 69), (70, 72), (73, 76), (77, 78), (79, 82), (83, 85), (86, 87), (88, 89), ("M", [(90, 91), (92, 92)]),
    (93, 96), (97, 97), (98, 101), (102, 104), (105, 107),
    (108, 111), (112, 115), (116, 117), (118, 120), ("M", [(121, 121)]), (122, 123), ("M", [(124, 124), (125, 125)]),
    (126, 128), (129, 131), (132, 134), (135, 137), (138, 140),
    (141, 144), (145, 147), (148, 149), (150, 152), ("M", [(153, 153)]), ("M", [(154, 156), (157, 159)]),
    (160, 162), (163, 164), (165, 167), (168, 170), (171, 172), (173, 175),
    (176, 178), (179, 180), (181, 182), (183, 185), (186, 187), ("M", [(188, 190), (191, 191)]),
]
primeira = lambda e: e[0] if e[0] != "M" else e[1][0][0]
ultima = lambda e: e[1] if e[0] != "M" else e[1][-1][1]
assert primeira(L[0]) == 13 and ultima(L[-1]) == len(ws) - 1
assert all(primeira(b) == ultima(a) + 1 for a, b in zip(L, L[1:])), "as legendas têm que cobrir todas as palavras"

# 4ª versão (18/11: "desce a legenda um pouco mais"): a referência tem a legenda a 1089 (726 de 1280); a cliente
# pediu mais baixa que lá. Só a legenda normal desce; as maiúsculas, que ela aprovou, ficam onde estão
Y_LEGENDA = 1159                 # meio da linha da legenda
Y_MAIUSC = 1107                  # meio do bloco de maiúsculas (referência: 736–747 de 1280, centralizado em x)
# na referência o "HARMONIZAÇÃO / GLÚTEA" fica alinhado à esquerda (x 138 de 720) e mais baixo (meio a 758 de 1280):
# o "HARMONIZAÇÃO / CORPORAL" daqui vai do mesmo jeito (como no "pesar")
ESQUERDA = {124: (200, 1145)}
# na referência a última legenda sai e, no mesmo quadro, a assinatura entra, sozinha na tela, e fica 1,1 s até o fim
FIM_FALA = round(ws[-1]["e"] + 0.15, 3)
# como cada bloco de maiúsculas entra (3ª versão, medido quadro a quadro na referência por correlação com o quadro
# parado): o primeiro de uma sequência desliza até o lugar e aparece; o que vem logo depois de outro troca seco
# (O CONTORNO, OU O FORMATO, DO SEU BUMBUM). O movimento é sempre quadrático (power1.out: a raiz da distância que
# falta cai igual a cada quadro); a opacidade sobe linear. (deslocamento inicial em px, duração do movimento, da opacidade)
ENTRADAS_REF = {
    "agachamento": (-360, 0.47, 0.30),   # "SÓ FAZENDO AGACHAMENTO": desce de 360 px em 0,47 s
    "nao_e_isso": (-170, 0.38, 0.30),    # "NÃO É ISSO!": desce de 170 px em 0,38 s
    "projecao": (-235, 0.12, 0.12),      # "A PROJEÇÃO": desce rápido, 0,12 s
    "harmonizacao": (200, 0.22, 0.13),   # "HARMONIZAÇÃO GLÚTEA": sobe de baixo, 0,22 s
}
# bloco daqui (primeira palavra) → o da referência; os outros como o "NÃO É ISSO!"
ENTRADA = {18: "agachamento", 38: "projecao", 90: "projecao", 124: "harmonizacao"}
# o "HARMONIZAÇÃO / GLÚTEA" da referência tem letra menor (maiúscula de 58 px contra 68–70 dos outros blocos), mais
# espaço entre as letras e entre as linhas (linha a cada 85 px)
ESTILO = {124: "font-size:83.5px; line-height:1.02; letter-spacing:0.05em"}
html_l, js_l, entradas_maiusc = [], [], []
for k, e in enumerate(L):
    ini = ws[primeira(e)]["s"]
    ult = ws[ultima(e)]
    prox = ws[primeira(L[k + 1])]["s"] if k + 1 < len(L) else DUR
    fim = prox if prox - ult["e"] < 0.7 else round(ult["e"] + 0.3, 3)
    fim = min(fim, DUR) if k + 1 < len(L) else FIM_FALA
    gid = f"g{k + 1}"
    if e[0] == "M":
        linhas = "".join(f'<div class="ml">{" ".join(palavra(i, True) for i in range(a, b + 1))}</div>' for a, b in e[1])
        extra = "; " + ESTILO[primeira(e)] if primeira(e) in ESTILO else ""
        if primeira(e) in ESQUERDA:
            xe, ye = ESQUERDA[primeira(e)]
            html_l.append(f'<div class="m" id="{gid}" style="top:{ye}px; left:{xe}px; width:auto; text-align:left{extra}">'
                          f'{linhas}</div>')
        else:
            html_l.append(f'<div class="m" id="{gid}" style="top:{Y_MAIUSC}px{extra}">{linhas}</div>')
        # sai seca. O yPercent mantém o bloco centrado no top (o "y" do GSAP sobrescreve o translateY do CSS: na 2ª
        # versão as maiúsculas ficaram 80 px baixas)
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
        texto = " ".join(palavra(i) for i in range(e[0], e[1] + 1))
        html_l.append(f'<div class="c" id="{gid}" style="top:{Y_LEGENDA}px">{texto}</div>')
        js_l += [f'tl.set("#{gid}", {{opacity:1}}, {n(ini)});', f'tl.set("#{gid}", {{opacity:0}}, {n(fim)});']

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
(AQUI / "compositions" / "legendas-verao.html").write_text(composicao("legendas-verao", css_l, "    " + "\n    ".join(html_l), js_l))

# ── abertura: o título enquanto ela diz "...o ano todo esperando pelo verão" (0–4,19 s) ──────────────────────────
TITULO_FIM = 4.333               # na pausa antes de "e quando ele chega" (4,48 s); a luz quente cobre a volta do zoom
# 3ª versão ("até a posição que tá as falas, as palavras, eu quero igual, idêntico"): cada linha no lugar e no tamanho
# medidos na referência a 0,8 s (1080×1920). As duas linhas finas têm a mesma largura (x 277–548): o "PESAR" é maior
# que o "POSSO" (letra de 72 px contra 65). Topo das maiúsculas: POSSO 882, PESAR 960, O CLIMA? 1049 (x 190–627);
# o nome em duas linhas de maiúscula de 25 px, topo em 1216 e 1247, alinhado à esquerda em x 319.
# Cada linha: (texto, classe, centro ou esquerda em x, topo da maiúscula, tamanho da letra, espaço entre letras)
# Aqui: a mesma altura de cada linha do "pesar" (topo 882 / 957 / 1049) e o bloco à esquerda; "ESPERANDO" é bem mais
# largo que "POSSO", então as linhas finas ficam com 84 px e o bloco centrado um pouco mais à esquerda (x 392),
# longe do rosto (que no recorte fica a 70% da largura)
TITULO = [("ESPERANDO", "t1", 392, 882, 84, -0.02), ("PELO", "t1", 392, 957, 92, -0.02),
          ("VERÃO", "t2", 392, 1049, 97, -0.025)]
# o nome centralizado sob o título, como no "pesar" (lá, centro do nome 414 e do título 412): aqui o título está em 392
NOME = [('<span class="drf">DRA.</span> NÁDIA', 298, 1216), ("RESENDE", 298, 1249)]
NOME_PX = 35.5
# do topo da caixa (line-height 1) ao topo da maiúscula, em fração do tamanho da letra (medido no render)
TOPO_CAPS = {"t1": 0.103, "t2": 0.061, "dr": 0.09}
abertura = '    <div id="tit"><div id="tit-l">\n' + "".join(
    f'      <div class="tl {c}" style="left:{x}px; top:{y - TOPO_CAPS[c] * px:.1f}px; font-size:{px}px; '
    f'letter-spacing:{ls}em">{t}</div>\n' for t, c, x, y, px, ls in TITULO) + '    </div><div id="tit-n">\n' + "".join(
    f'      <div class="dr" style="left:{x}px; top:{y - TOPO_CAPS["dr"] * NOME_PX:.1f}px">{t}</div>\n'
    for t, x, y in NOME) + "    </div></div>"
css_a = f"""    #tit {{ position: absolute; inset: 0; color: #FFFFFF; text-shadow: {SOMBRA}; white-space: nowrap; }}
    #tit-l, #tit-n {{ position: absolute; inset: 0; opacity: 0; }}
    .tl {{ position: absolute; transform: translateX(-50%); line-height: 1; }}
    .t1 {{ font-family: "Roboto Ref"; font-weight: 100; }}
    .t2 {{ font-family: "Helvetica Ref"; font-weight: 700; }}
    .dr {{ position: absolute; font-family: "Helvetica Ref"; font-weight: 700; font-size: {NOME_PX}px; line-height: 1;
          letter-spacing: -0.02em; }}
    .drf {{ font-family: "Roboto Ref"; font-weight: 300; }}"""
# entrada (medida na referência): as três linhas descem de 400 px até o lugar em 0,5 s (power1.out) aparecendo em
# 0,47 s (sine.out), desde o primeiro quadro; o nome, separado, sobe de 45 px em 0,18 s a partir de 0,05 s e aparece em
# 0,1 s. Saída: tudo some linear (0,23 s até zero) começando 0,15 s antes do corte, que tira o resto
js_a = ['tl.fromTo("#tit-l", {y:-400}, {y:0, duration:0.5, ease:"power1.out"}, 0);',
        'tl.fromTo("#tit-l", {opacity:0}, {opacity:1, duration:0.47, ease:"sine.out"}, 0);',
        'tl.fromTo("#tit-n", {y:45}, {y:0, duration:0.18, ease:"power1.out"}, 0.05);',
        'tl.fromTo("#tit-n", {opacity:0}, {opacity:1, duration:0.1, ease:"none"}, 0.05);',
        f'tl.to("#tit", {{opacity:0, duration:0.23, ease:"none"}}, {n(TITULO_FIM - 0.15)});',
        f'tl.set("#tit", {{opacity:0}}, {n(TITULO_FIM)});']
(AQUI / "compositions" / "abertura-verao.html").write_text(composicao("abertura-verao", css_a, abertura, js_a))

# ── transições e sons ───────────────────────────────────────────────────────────────────────────────────────
PB_INI, PB_FIM = 870 / FPS, 958 / FPS
transicoes = [
    {"t": 0.0, "tipo": "corte", "escala": 1.1},                                        # o vídeo sai de um zoom na abertura
    {"t": TITULO_FIM, "tipo": "luz", "zoom": False, "som": "whoosh-transicao", "vol": 0.6},
    {"t": PB_INI, "tipo": "luz", "zoom": False, "som": "whoosh-transicao", "vol": 0.6},
    {"t": PB_FIM, "tipo": "luz", "zoom": False, "som": "whoosh-grave", "vol": 0.5},
]
sons = [{"t": 0.04, "som": "whoosh-rapido", "vol": 0.5},                               # o título descendo
        {"t": PB_INI + 0.02, "som": "impacto", "vol": 0.6},                             # o grave da entrada do P&B
        {"t": ASSIN_T, "som": "brilho", "vol": 0.6}, {"t": ASSIN_T + 0.02, "som": "impacto", "vol": 0.35}]
for t, seguida in entradas_maiusc:                                                     # as palavras de impacto
    if not seguida:
        sons.append({"t": t, "som": "whoosh-rapido", "vol": 0.55})
sons.sort(key=lambda s: s["t"])

# a música: das três amostras (renders/amostras/), a cliente escolheu a 2 (27/11). "Airport Lounge", Kevin MacLeod
# (incompetech.com), CC BY 4.0: o crédito vai na legenda do post. Uns 12 dB abaixo da voz, subindo 4 dB nas pausas
# longas (mixar.py); começa do início do arquivo e some nos 2 s finais, por baixo da assinatura
TRILHA = {"src": "assets/musica/Airport_Lounge.mp3", "inicio_trilha": 0.0, "fade_in": 0.5, "fade_out": 2.0}
plano = {
    "video": "assets/video/base.mp4",
    # o som do original até o fim da fala, mais silêncio (montar_video.py), sem o ronco da rua (reduzir_ruido.py)
    "video_original": "assets/video/voz-limpa.wav",
    "video_tem_audio": True,
    "duracao": DUR,
    "cores": {"texto": "#FFFFFF", "destaque": "#FFFFFF", "destaque_escuro": "#FFFFFF", "brilho": False, "vazamento": "#FF7A2E"},
    "legendas": [],
    "fotos": [],
    "transicoes": transicoes,
    "extras": [{"id": "abertura-verao", "src": "compositions/abertura-verao.html", "z": 6},
               {"id": "legendas-verao", "src": "compositions/legendas-verao.html", "z": 7}],
    "sfx_extra": sons,
    "volume_efeitos": 0.5,
}
if TRILHA:
    plano["trilha"] = TRILHA
(AQUI / "plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1))
subprocess.run(["python3", str(SCRIPTS / "gerar.py"), str(AQUI)], check=True)
print(f"ok: {len(L)} legendas ({sum(1 for e in L if e[0] == 'M')} em maiúsculas), {len(sons)} sons extras")
