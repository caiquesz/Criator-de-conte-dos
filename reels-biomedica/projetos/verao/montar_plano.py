"""Edição do "Verão" (Dra. Nádia, 27/11). Escreve compositions/legendas-verao.html, o plano.json e roda o gerar.py.

Uso: python3 montar_video.py; python3 reduzir_ruido.py; python3 montar_plano.py   (na pasta do projeto)

1ª versão: a estética do "Posso pesar o clima?" (zoom e título na abertura, luz quente nas trocas). 2ª versão (27/11):
"não gostei do zoom no começo, ficou muito parecido com o pesar o clima, a ideia desse não é isso"; "você mexeu na
luz, não é para mexer na luz, todos os takes têm que ficar bem uniformes"; "essa edição tem muito mais potencial: tudo
que você vê em outras referências que for ficar interessante, pode colocar". Agora:
  - sem título com zoom na abertura e sem nenhum efeito de luz (nada de luz quente nem clarão): o gancho abre com a
    fala e o primeiro bloco em maiúsculas ("ESPERANDO / PELO VERÃO", entrando devagar de cima);
  - takes com a mesma luz e o mesmo tom, planos aberto e fechado alternando a cada troca de take (montar_video.py), um
    som em cada troca (a referência da moça de blazer marrom);
  - do "pesar", o que ela aprovou: legendas finas mais baixas (Roboto 300), blocos em maiúsculas ultrafinas entrando
    como na referência, a assinatura em pincel no fim, letra branca sem sombra;
  - P&B em "ou um dia de piscina acaba virando motivo de preocupação.", entrando seco, com o grave;
  - sons a 0,5 (o volume que ela aprovou), música leve por baixo (TRILHA) e a voz sem o ronco da rua.
3ª versão (27/11): "ficou uma edição normal; pega algumas coisas das referências; eu queria uma edição diferenciada";
"o preto e branco pode ser só no 'acaba virando motivo de preocupação'"; "pode acrescentar os efeitos sonoros, as
transições". Do que as referências têm:
  - tela dividida esfumada (a da referência 1, que ela aprovou na Virgínia) com vídeos de verão em cima, cada um só
    enquanto ela fala daquilo: a praia no gancho, a saída de praia, o dia de praia que vira dia de piscina, "o verão é
    pra ser vivido" (preparar_broll.py; Mixkit, sem rosto reconhecível). O vídeo dela desce DESCE px e as legendas
    descem junto;
  - transições de movimento, sem luz nenhuma (ela não quer mexer na luz): zoom com desfoque e chicote (o quadro
    corre de lado borrado e o seguinte chega do outro lado), além do empurrão discreto nos cortes de take e dos cortes
    secos por item da lista (montar_video.py); um som em cada uma;
  - P&B só em "acaba virando motivo de preocupação", fechado no rosto, entrando seco com o grave;
  - mais efeitos: o mar por baixo das praias, o mergulho quando a praia vira piscina, cliques na lista (o mar e o
    mergulho saíram na 4ª e na 5ª versões: ela não quer som de cena).
Versão sem imagens (28/11: "faça sem essas imagens, vou mandar os dois para ela ver qual quer; mesmo assim, dê uma
diferencializada"): VARIANTE=sem-imagens (aqui e no montar_video.py). Sem a tela dividida; no lugar dela:
  - a fina pequena em cima da palavra de impacto (a referência de blazer marrom: "a palavra de impacto grande com a
    fina pequena em cima"): quando entra um bloco em maiúsculas, a frase que vinha antes sobe e fica em cima dele, e o
    bloco chega de baixo ("o ano todo / ESPERANDO PELO VERÃO", "acaba virando / MOTIVO DE PREOCUPAÇÃO");
  - "UM DIA / DE PRAIA" em maiúsculas (a imagem da praia dizia isso) e mais um corte de plano antes do P&B.
6ª versão (01/12: "mantenha o primeiro take com as imagens, o segundo da moça também; só tire o drone passando por
cima da praia e a piscina"): o padrão (VARIANTE=imagens) fica com a praia do gancho, a saída de praia e "o verão é pra
ser vivido"; no "um dia de praia / ou um dia de piscina" o vídeo dela ocupa a tela, com o corte de plano da versão sem
imagens (montar_video.py), e as legendas ficam como na 5ª. A 5ª, com as cinco imagens: VARIANTE=imagens-5a.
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
VARIANTE = os.environ.get("VARIANTE", "imagens")      # "imagens" (6ª), "imagens-5a" ou "sem-imagens"
SEM_IMAGENS = VARIANTE == "sem-imagens"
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
    (0, 2), (3, 6), (7, 9), ("M", [(10, 10), (11, 12)]),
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
if SEM_IMAGENS:                  # sem a praia no alto, a palavra vem escrita
    L[L.index((79, 82))] = ("M", [(79, 80), (81, 82)])
primeira = lambda e: e[0] if e[0] != "M" else e[1][0][0]
ultima = lambda e: e[1] if e[0] != "M" else e[1][-1][1]
assert primeira(L[0]) == 0 and ultima(L[-1]) == len(ws) - 1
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
    "sobe": (110, 0.28, 0.2),            # sem imagens: chega de baixo enquanto a fina sobe para cima dele
}
# bloco daqui (primeira palavra) → o da referência; os outros como o "NÃO É ISSO!"
# 2ª versão: o gancho "ESPERANDO / PELO VERÃO" abre o vídeo como o "SÓ FAZENDO AGACHAMENTO" (o mais lento)
ENTRADA = {10: "agachamento", 38: "projecao", 90: "projecao", 124: "harmonizacao"}
# o "HARMONIZAÇÃO / GLÚTEA" da referência tem letra menor (maiúscula de 58 px contra 68–70 dos outros blocos), mais
# espaço entre as letras e entre as linhas (linha a cada 85 px)
ESTILO = {124: "font-size:83.5px; line-height:1.02; letter-spacing:0.05em"}
# tela dividida (3ª versão): (quadro inicial, quadro final, vídeo de cima). O vídeo dela desce DESCE px enquanto isso
DIVIDIDAS = [(0, 133, "praia-abertura"), (407, 536, "saida-de-praia"), (731, 871, "dia-de-praia"),
             (871, 905, "dia-de-piscina"), (1545, 1711, "verao-vivido")] if not SEM_IMAGENS else []
if VARIANTE == "imagens":        # 6ª versão: sem o drone sobre a praia e sem a piscina
    DIVIDIDAS = [d for d in DIVIDIDAS if d[2] not in ("dia-de-praia", "dia-de-piscina")]
CORTE, DISSOLVE, DESCE = 880, 0.35, 360
PRE = 3                          # quadros a mais no começo de cada vídeo de cima (preparar_broll.py)
# os trechos com a tela dividida (vídeos de cima colados viram um trecho só)
JANELAS = []
for a, b, _ in DIVIDIDAS:
    if JANELAS and JANELAS[-1][1] == a:
        JANELAS[-1][1] = b
    else:
        JANELAS.append([a, b])
def tempos(k):
    e = L[k]
    ini = ws[primeira(e)]["s"]
    ult = ws[ultima(e)]
    prox = ws[primeira(L[k + 1])]["s"] if k + 1 < len(L) else DUR
    fim = prox if prox - ult["e"] < 0.7 else round(ult["e"] + 0.3, 3)
    fim = min(fim, DUR) if k + 1 < len(L) else FIM_FALA
    # 3ª versão: a legenda não atravessa a entrada nem a saída da tela dividida (lá ela muda de altura)
    fim = min([fim] + [q / FPS for j in JANELAS for q in j if ini + 0.1 < q / FPS < fim])
    return ini, fim


LINHA_M = 98 * 0.84              # altura de uma linha das maiúsculas (font-size × line-height do .m)


def fina_em_cima(k):
    """Sem imagens: a legenda k sobe e fica em cima do bloco de maiúsculas seguinte? Devolve quanto sobe (px)."""
    if not SEM_IMAGENS or k + 1 >= len(L) or L[k][0] == "M" or L[k + 1][0] != "M" or primeira(L[k + 1]) in ESQUERDA:
        return None
    if abs(tempos(k)[1] - tempos(k + 1)[0]) > 0.05:
        return None
    topo = Y_MAIUSC - len(L[k + 1][1]) * LINHA_M / 2          # o alto do bloco de maiúsculas
    return round(Y_LEGENDA - (topo - 46))                      # o meio da fina 46 px acima dele


html_l, js_l, entradas_maiusc = [], [], []
for k, e in enumerate(L):
    ini, fim = tempos(k)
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
            dy, dur_m, dur_o = ENTRADAS_REF["sobe" if fina_em_cima(k - 1) else ENTRADA.get(primeira(e), "nao_e_isso")]
            js_l += [f'tl.fromTo("#{gid}", {{y:{dy}, yPercent:-50}}, {{y:0, yPercent:-50, duration:{dur_m}, ease:"power1.out"}}, '
                     f'{n(ini)});',
                     f'tl.fromTo("#{gid}", {{opacity:0}}, {{opacity:1, duration:{dur_o}, ease:"none"}}, {n(ini)});']
        js_l.append(f'tl.set("#{gid}", {{opacity:0}}, {n(fim)});')
        entradas_maiusc.append((ini, seguida))
    else:
        texto = " ".join(palavra(i) for i in range(e[0], e[1] + 1))
        html_l.append(f'<div class="c" id="{gid}" style="top:{Y_LEGENDA}px">{texto}</div>')
        sobe = fina_em_cima(k)
        if sobe:                 # fica até o bloco de maiúsculas sair, em cima dele
            ini_m, fim = tempos(k + 1)
            js_l.append(f'tl.fromTo("#{gid}", {{y:0, yPercent:-50}}, {{y:{-sobe}, yPercent:-50, duration:0.28, '
                        f'ease:"power2.out", immediateRender:false}}, {n(ini_m)});')
        js_l += [f'tl.set("#{gid}", {{opacity:1}}, {n(ini)});', f'tl.set("#{gid}", {{opacity:0}}, {n(fim)});']

# as legendas descem com o vídeo na tela dividida (ficam no peito dela, como fora dela)
for a, b in JANELAS:
    if a == 0:
        js_l.append(f'tl.fromTo("#txt", {{y:{DESCE}}}, {{y:{DESCE}, duration:0.001}}, 0);')
    else:
        js_l.append(f'tl.set("#txt", {{y:{DESCE}}}, {n(a / FPS - 0.005)});')
    js_l.append(f'tl.set("#txt", {{y:0}}, {n(b / FPS - 0.005)});')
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
(AQUI / "compositions" / "legendas-verao.html").write_text(composicao("legendas-verao", css_l, "    " + "\n    ".join(html_l), js_l))

# ── transições e sons ───────────────────────────────────────────────────────────────────────────────────────
# 3ª versão: em cada corte do vídeo-base (montar_video.py, SEGMENTOS) uma transição de movimento, sem luz:
#   zoom     o quadro que sai cresce e borra em 0,14 s; o que entra chega borrado e maior e assenta em 0,34 s
#   chicote  o quadro corre de lado, borrado, em 0,12 s; o seguinte chega do outro lado em 0,3 s (entrada e saída
#            da tela dividida: o painel de cima vai junto)
#   corte    corte seco com o empurrão discreto de câmera (1,045 → 1) nas trocas de take
#   seco     corte seco sem nada (a lista "separa o biquíni, / experimenta, / olha no espelho / e troca por outro",
#            o P&B entrando, o "agende")
TRANSICOES = {133: "zoom", 250: "corte", 309: "seco", 343: "seco", 377: "seco", 407: "chicote", 536: "chicote",
              684: "corte", 731: "chicote", 905: "seco", 957: "zoom", 1067: "corte", 1246: "zoom", 1392: "corte",
              1545: "chicote", 1711: "zoom", 1790: "chicote", 1925: "seco"}
if VARIANTE in ("imagens", "sem-imagens"):
    TRANSICOES[872] = "corte"    # "um dia de praia" fechado | "ou um dia de piscina" aberto (montar_video.py)
PB_INI = 905 / FPS
ANTES = {"zoom": 0.14, "chicote": 0.12}
CHEGADA = {"zoom": 0.34, "chicote": 0.3, "corte": 0.45}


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
# o vídeo dela desce na tela dividida (no mesmo quadro do corte)
for a, b in JANELAS:
    if a == 0:
        js_raiz.append(f'tl.fromTo(".cam", {{y:{DESCE}}}, {{y:{DESCE}, duration:0.001}}, 0);')
    else:
        js_raiz.append(f'tl.set(".cam", {{y:{DESCE}}}, {n(a / FPS - 0.005)});')
    js_raiz.append(f'tl.set(".cam", {{y:0}}, {n(b / FPS - 0.005)});')

# os vídeos de verão no alto, esfumando para baixo no vídeo dela (como a tela dividida esfumada da Virgínia)
html_b, js_b = [], []
for a, b, nome in DIVIDIDAS:
    t0, t1 = a / FPS, b / FPS
    # o vídeo começa PRE quadros antes (preparar_broll.py), com o painel ainda invisível; no começo do vídeo, pula-os
    v0, m0 = (0.0, PRE / FPS) if a == 0 else (t0 - PRE / FPS, 0.0)
    html_b.append(f'<div class="painel" id="p-{nome}"><video id="v-{nome}" class="clip" src="assets/broll/{nome}.mp4" '
                  f'data-start="{n(v0)}" data-duration="{n(t1 - v0)}" data-media-start="{n(m0)}" muted playsinline></video></div>')
    if a == 0:
        js_b.append(f'tl.fromTo("#p-{nome}", {{opacity:1}}, {{opacity:1, duration:0.001}}, 0);')
    else:
        js_b.append(f'tl.set("#p-{nome}", {{opacity:1}}, {n(t0 - 0.005)});')
    js_b.append(f'tl.set("#p-{nome}", {{opacity:0}}, {n(t1 - 0.005)});')
    js_b += entra(f"#p-{nome}", TRANSICOES.get(a, "seco"), t0) if a in TRANSICOES and TRANSICOES[a] != "corte" else []
    js_b += sai(f"#p-{nome}", TRANSICOES.get(b, "seco"), t1) if b in TRANSICOES else []
css_b = f"""    .painel {{ position: absolute; left: 0; top: 0; width: 1080px; height: {CORTE}px; overflow: hidden; opacity: 0;
              transform-origin: 50% 50%;
              -webkit-mask-image: linear-gradient(to bottom, #000 {n((1 - DISSOLVE) * 100)}%, transparent 100%);
              mask-image: linear-gradient(to bottom, #000 {n((1 - DISSOLVE) * 100)}%, transparent 100%); }}
    .painel video {{ position: absolute; left: 0; top: 0; width: 1080px; height: {CORTE}px; object-fit: cover; }}"""
(AQUI / "compositions" / "broll-verao.html").write_text(
    composicao("broll-verao", css_b, "    " + "\n    ".join(html_b), js_b))

# sons: um em cada corte e em cada palavra de impacto, nunca dois a menos de 0,4 s
SOM_CORTE = {"zoom": ("whoosh-rapido", 0.55), "chicote": ("whoosh", 0.5), "corte": ("whoosh", 0.4)}
sons = [{"t": PB_INI + 0.01, "som": "impacto", "vol": 0.6},                              # o grave da entrada do P&B
        {"t": 1925 / FPS, "som": "impacto", "vol": 0.35},                                 # fecha no "agende"
        {"t": ASSIN_T, "som": "brilho", "vol": 0.6}, {"t": ASSIN_T + 0.02, "som": "impacto", "vol": 0.35}]
sons += [{"t": q / FPS, "som": "click-tecla", "vol": 0.55} for q in (309, 343, 377)]   # a lista, item a item
for q, tipo in sorted(TRANSICOES.items()):
    if tipo in SOM_CORTE and all(abs(q / FPS - s_["t"]) > 0.4 for s_ in sons):
        som, vol = SOM_CORTE[tipo]
        sons.append({"t": q / FPS - (0.06 if tipo in ANTES else 0), "som": som, "vol": vol})
for t, seguida in entradas_maiusc:                                                     # as palavras de impacto
    if not seguida and all(abs(t - s_["t"]) > 0.4 for s_ in sons):
        sons.append({"t": t, "som": "whoosh-rapido", "vol": 0.5})
# o mar por baixo das praias saiu na 4ª versão (27/11: "pode fazer ele sem os efeitos sonoros, som da praia") e o
# mergulho na piscina na 5ª ("pode tirar o mergulho também"): ficam os sons das transições, dos cliques, do P&B e da
# assinatura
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
    "transicoes": [],
    "extras": ([{"id": "broll-verao", "src": "compositions/broll-verao.html", "z": 5}] if DIVIDIDAS else [])
              + [{"id": "legendas-verao", "src": "compositions/legendas-verao.html", "z": 7}],
    "js_raiz": js_raiz,
    "sfx_extra": sons,
    "volume_efeitos": 0.5,
}
if TRILHA:
    plano["trilha"] = TRILHA
(AQUI / "plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1))
subprocess.run(["python3", str(SCRIPTS / "gerar.py"), str(AQUI)], check=True)
print(f"ok: {len(L)} legendas ({sum(1 for e in L if e[0] == 'M')} em maiúsculas), {len(sons)} sons extras")
