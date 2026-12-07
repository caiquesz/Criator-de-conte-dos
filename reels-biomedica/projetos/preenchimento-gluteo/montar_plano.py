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

2ª versão (07/12), depois da amostra de estilos: "gostei muito dos números que contam; a estética pode manter a do
Verão, gosto muito das frases maiúsculas; a única coisa que eu não gosto no Verão é o plano fechando por frase, o zoom e
o chicote"; "50 ml é pouco e 100 ml é muito é uma pergunta"; "o P&B numa frase mais dramática, no 100 ml é muito ficou
estranho"; "o bege é lindo, mas não gosto da sombra"; "no final, nas seringas, um chamado para agendar uma avaliação";
"gostei muito da amostra de como você faria, só trocar as fontes pelas do Verão". Então:
  - sem plano fechado, sem zoom, sem chicote, sem empurrão: só os cortes dela (e os closes da seringa dela no "é 50 ml
    é pouco", montar_video.py);
  - as maiúsculas do Verão com as perguntas ("É 50 ML / É POUCO?", "E 100 ML / É MUITO?");
  - os números contam (0→50, 0→100 um pouco maior, 0→240 e 240→300), em bege sem sombra nenhuma;
  - "ÁREA EXTENSA" numa linha que estica (as letras se afastam);
  - P&B em "NÃO CONTA / A HISTÓRIA TODA";
  - no close final das seringas, "AGENDE SUA / AVALIAÇÃO" e depois a assinatura.
3ª versão (07/12): "fixe as legendas em um lugar só, tem hora que está mais para cima, tem hora mais para baixo, não
quero que fique sambando"; "na área extensa não quero que expanda"; "acrescente efeitos sonoros de acordo com as
referências". Então:
  - todo texto com o meio na mesma altura (Y_TEXTO): legenda fina, maiúsculas, números e o chamado; nada desce nem sobe
    ao entrar (as maiúsculas aparecem no lugar, em 0,15 s); os blocos fora do lugar (o "50 ML" no alto dos closes, o
    "UM TERÇO" no alto do close da seringa) voltaram para a altura de todos; os closes que eu tinha posto saíram;
  - "ÁREA / EXTENSA" como as outras maiúsculas, parado;
  - sons como na referência de blazer marrom (um som em cada evento): whoosh nos cortes dela, whoosh e clique nos
    closes da seringa, clique agudo nas palavras que pesam (as maiúsculas), um tique enquanto o número conta e o clique
    quando ele chega, grave no P&B, brilho no chamado; tudo a 0,5 (o volume que ela aprovou).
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
TEXTO = {92: "lembre-se", 93: "", 117: "240", 118: "a 300", 14: "pouco?", 19: "muito?"}
BEGE = "#EED6A4"
# os números que contam (2ª versão): palavra → (de, até, tamanho relativo). O 100 ("é muito?") um pouco maior que o 50
CONTA = {11: (0, 50, 1.0, 0.45), 16: (0, 100, 1.3, 0.55), 117: (0, 240, 1.0, 0.5), 118: (240, 300, 1.0, 0.4)}


def palavra(i, caixa_alta=False, html=True):
    t = TEXTO.get(i, ws[i]["t"])
    if caixa_alta:
        if html and i in CONTA:
            de, _, tam, _ = CONTA[i]
            num = f'<span class="num" id="n{i}" style="font-size:{tam}em">{de}</span>'
            # o "A 300" não ocupa lugar até ela dizer "300" (com opacity 0 ficava um buraco no meio da linha)
            return f'<span id="a{i}" style="display:none">A {num}</span>' if i == 118 else num
        return re.sub(r"[.,:;]+$", "", t).upper()
    return t


def junta(a, b, caixa_alta=False, html=True):
    return " ".join(p for p in (palavra(i, caixa_alta, html) for i in range(a, b + 1)) if p)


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

# 3ª versão: uma altura só para todo texto (o meio da linha ou do bloco), a da legenda que ela aprovou no "pesar"
Y_TEXTO = 1159
Y_LEGENDA = Y_MAIUSC = Y_TEXTO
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
# blocos fora do lugar padrão: palavra → (altura, início, fim) (None = o normal)
#   "UM TERÇO" cai no close da seringa (55,70–56,60 s), claro embaixo: sobe para cima da blusa escura dela e sai no corte
#   "É 50 ML / É POUCO?" fica sobre os closes da seringa (172–229): no alto, em cima da blusa escura, de corte a corte
POS = {}                         # 3ª versão: nenhum (na 2ª: o "UM TERÇO" a 700 e o "50 ML" a 560, nos closes)
# "ÁREA EXTENSA" estica: cada letra parte deslocada para o meio e anda até o lugar (só transform; letter-spacing
# animado trava quadro a quadro no render)
ESTICA = {}                      # 3ª versão: "na área extensa não quero que expanda" (na 2ª: {33: 0.2 * 98})


def inicio(k):
    e = L[k]
    p_ = POS.get(primeira(e))
    return p_[1] if p_ and p_[1] is not None else ws[primeira(e)]["s"]
html_l, js_l, entradas_maiusc = [], [], []
for k, e in enumerate(L):
    ini = inicio(k)
    ult = ws[ultima(e)]
    prox = inicio(k + 1) if k + 1 < len(L) else DUR
    fim = prox if prox - ult["e"] < 0.7 else round(ult["e"] + 0.3, 3)
    fim = min(fim, DUR) if k + 1 < len(L) else FIM_FALA
    gid = f"g{k + 1}"
    if e[0] == "M":
        linhas = "".join(f'<div class="ml">{junta(a, b, True)}</div>' for a, b in e[1])
        if primeira(e) in ESTICA:
            letras = junta(*e[1][0], True)
            meio = (len(letras) - 1) / 2
            linhas = '<div class="ml" style="letter-spacing:0.16em">' + "".join(
                f'<span class="lt" id="lt{j}">{c if c != " " else "&nbsp;"}</span>' for j, c in enumerate(letras)) + "</div>"
            for j in range(len(letras)):
                x0 = -(j - meio) * ESTICA[primeira(e)]
                js_l += [f'tl.set("#lt{j}", {{x:{x0:.1f}}}, {n(ini - 0.01)});',
                         f'tl.fromTo("#lt{j}", {{x:{x0:.1f}}}, {{x:0, duration:0.75, ease:"power2.out", immediateRender:false}}, '
                         f'{n(ini + 0.05)});']
        # com acento em maiúscula da 2ª linha em diante (GLÚTEO, HISTÓRIA, AVALIAÇÃO), as linhas coladas da referência
        # (0,84) encostam o acento na linha de cima: ali a entrelinha abre para 0,92
        acento = any(c in "ÁÉÍÓÚÂÊÔÃÕ" for a_, b_ in e[1][1:] for c in junta(a_, b_, True, False))
        extra = "; line-height:0.92" if acento else ""
        y_m = Y_MAIUSC
        if primeira(e) in POS:
            y_m, _, corte = POS[primeira(e)]
            fim = min(fim, corte)
        html_l.append(f'<div class="m" id="{gid}" style="top:{y_m}px{extra}">{linhas}</div>')
        seguida = k > 0 and L[k - 1][0] == "M"
        if seguida or primeira(e) in ESTICA:
            js_l.append(f'tl.set("#{gid}", {{opacity:1, yPercent:-50}}, {n(ini)});')
        else:                    # 3ª versão: aparece no lugar, sem descer (nada "sambando")
            js_l += [f'tl.set("#{gid}", {{yPercent:-50}}, {n(ini)});',
                     f'tl.fromTo("#{gid}", {{opacity:0}}, {{opacity:1, duration:0.15, ease:"none"}}, {n(ini)});']
        js_l.append(f'tl.set("#{gid}", {{opacity:0}}, {n(fim)});')
        entradas_maiusc.append((ini, seguida))
    else:
        html_l.append(f'<div class="c" id="{gid}" style="top:{Y_LEGENDA}px">{junta(e[0], e[1])}</div>')
        js_l += [f'tl.set("#{gid}", {{opacity:1}}, {n(ini)});', f'tl.set("#{gid}", {{opacity:0}}, {n(fim)});']
# os números contando, quando ela fala cada um (o "A 300" aparece no "300")
for i, (de, ate, _, dur_c) in CONTA.items():
    t = ws[i]["s"]
    js_l += [f'tl.set("#n{i}", {{innerText:{de}}}, 0);',
             f'tl.fromTo("#n{i}", {{innerText:{de}}}, {{innerText:{ate}, snap:{{innerText:1}}, duration:{dur_c}, '
             f'ease:"power2.out", immediateRender:false}}, {n(t)});']
js_l += [f'tl.set("#a118", {{display:"none"}}, 0);', f'tl.set("#a118", {{display:"inline"}}, {n(ws[118]["s"])});']
# o chamado no close final das seringas (a parte mais escura é o espelho, no meio da tela): primeiro o convite, depois
# a assinatura no mesmo lugar. Roboto 300 (a 100 some no mármore claro sem sombra)
CTA_FIM = round(FIM_FALA + 1.7, 3)
html_l.append('<div class="m cta" id="cta"><div class="ml">AGENDE SUA</div><div class="ml">AVALIAÇÃO</div></div>')
js_l += [f'tl.set("#cta", {{yPercent:-50}}, {n(FIM_FALA)});',
         f'tl.fromTo("#cta", {{opacity:0}}, {{opacity:1, duration:0.15, ease:"none"}}, {n(FIM_FALA)});',
         f'tl.set("#cta", {{opacity:0}}, {n(CTA_FIM)});']
html_l = ['<div id="txt">'] + html_l + ['</div>']

# ── assinatura no fim (referência: "Dra Enyla / Cerqueira" em pincel, aparecendo da esquerda depois da fala) ──
ASSIN_T = CTA_FIM                # 2ª versão: depois do chamado "AGENDE SUA AVALIAÇÃO"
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
    .num {{ color: {BEGE}; text-shadow: none; }}
    .lt {{ display: inline-block; }}
    .cta {{ top: {Y_TEXTO}px; font-weight: 300; font-size: 92px; line-height: 0.95; letter-spacing: -0.04em; }}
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

# ── sons (3ª versão: como na referência de blazer marrom, um som em cada evento) ────────────────────────────────
PB_INI = 1304 / FPS                  # "não conta a história toda" (montar_video.py)
TAKES = [230, 287, 304, 592, 667, 817, 850, 1048, 1115, 1304, 1351, 1671, 1698, 1731, 2245]   # os cortes dela
CLOSES = {287, 817, 1671, 2245}      # os closes da seringa e da bandeja
js_raiz = []
sons = [{"t": PB_INI + 0.01, "som": "impacto", "vol": 0.9},                              # o grave do P&B
        {"t": FIM_FALA, "som": "brilho", "vol": 0.6},                                    # o chamado
        {"t": CTA_FIM, "som": "impacto", "vol": 0.3}]                                    # a assinatura
for q in TAKES:                                                                        # os cortes dela
    t = q / FPS
    if q == 1304:
        continue
    if q in CLOSES:                  # o close: whoosh e o clique
        sons += [{"t": t, "som": "whoosh-rapido", "vol": 0.6}, {"t": t + 0.22, "som": "click", "vol": 0.6}]
    else:
        sons.append({"t": t, "som": "whoosh", "vol": 0.45})
# o número contando: um tique a cada ~0,07 s enquanto conta e o clique agudo quando chega
for i, (_, _, _, d) in CONTA.items():
    t = ws[i]["s"]
    sons += [{"t": round(t + k * 0.07, 3), "som": "tique", "vol": 0.35} for k in range(int(d / 0.07))]
    sons.append({"t": t + d, "som": "click-agudo", "vol": 0.7})
for t, seguida in entradas_maiusc:                                                     # as palavras que pesam
    if all(abs(t - s_["t"]) > 0.25 for s_ in sons if s_["som"] != "tique"):
        sons.append({"t": t, "som": "click-agudo", "vol": 0.7})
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
