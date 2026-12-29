"""Edição do "Menos é mais" (Dra. Nádia, 17/12): 2026, a virada da harmonização corporal.
Escreve compositions/legendas-menos.html, compositions/motion-fim.html, o plano.json e roda o gerar.py.

Uso: python3 montar_video.py; python3 montar_plano.py   (na pasta do projeto)

Chegou sem tema, sem observação e sem música. Base: o padrão do "Preenchimento glúteo" (3ª versão), que ela aprovou:
todo texto com o meio na mesma altura (Y_TEXTO), legenda fina (Roboto 300) e as palavras que pesam em maiúsculas
ultrafinas (Roboto 100) aparecendo no lugar, sem sombra; números contando em bege; P&B numa frase dramática; um som
em cada evento a 0,5. Música: a do "Verão" ("Airport Lounge", Kevin MacLeod, CC BY 4.0), uns 12 dB abaixo da voz. No
fim, o motion final (projetos/motion-final) entrando por cima do último take logo depois da fala.

2ª versão (17/12: "achei que ficou bem a desejar a edição, me entregue algo bem melhor"; o zoom no rosto e a cor do
vídeo dela ficam no montar_video.py). O vídeo é uma virada ("saiu o volume e entrou a proporção"), então o texto
conta essa virada com uma gramática só, em blocos de linhas (BLOCOS) com o meio sempre em Y_TEXTO (as linhas do bloco
já ocupam o lugar delas desde o começo e só aparecem: nada sobe nem desce):
  - **o que saiu** em maiúsculas finas brancas, **riscado** por um traço que corre da esquerda para a direita (com
    som de lápis) e esmaece: a lista do começo ("MAIS VOLUME / MAIS PROJEÇÃO / E MAIS PRODUTO") antes do 2026,
    "EXAGERO", "VOLUME", "COMO ÚNICA SOLUÇÃO" e "EM UMA ÚNICA SESSÃO";
  - **o que entrou / o que ela quer** em maiúsculas bege (Roboto 300: a 100 bege some no claro da poltrona):
    "NATURALIDADE", "FIRMEZA", "CONTORNO", "SE RECONHECENDO", "PROPORÇÃO", "ESTIMULADOR", "EM ETAPAS", "MAIS BONITA /
    MAIS HARMÔNICA" e "MENOS É MAIS";
  - a fala em volta em fina pequena em cima e embaixo (a referência de blazer marrom: "a fina pequena em cima da
    palavra de impacto"), ex.: "saiu o" / VOLUME riscado / "e entrou a" / PROPORÇÃO;
  - o "2026" contando (2000→2026) em bege grande, com "FOI O ANO" embaixo.

3ª versão (17/12: "eu quero o texto todo em branco"; o zoom in em corte seco fica no montar_video.py; "se você achar
que tem alguma coisa para incrementar, para o vídeo ficar mais elaborado, pode colocar"):
  - **tudo branco**: o bege saiu; o que entrou continua em maiúscula mais cheia (Roboto 300) e o que saiu em fina;
  - **o que entrou é sublinhado** por um traço que corre da esquerda para a direita (o contrário do risco, com o
    mesmo som de lápis, mais baixo): PROPORÇÃO, ESTIMULADOR, EM ETAPAS e MENOS É MAIS (o traço fica embaixo da última
    linha do bloco, longe da fina de baixo: NATURALIDADE, no meio do bloco, não leva);
  - **o "2026" do fim conta** como o do começo ("2026 mostrou que", 2000→2026 em 0,4 s, com os tiques);
  - **MENOS É MAIS palavra por palavra**, cada uma no instante em que ela diz, no lugar dela na linha (nada se mexe),
    e sublinhado no fim; a primeira cai no zoom in.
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
# "entrou no estimulador": o Whisper ouviu "no" com 14% de certeza; na legenda, "o", como nas outras duas
TEXTO = {128: "o"}
CONTA = {18: (2000, 2026, 0.5), 186: (2000, 2026, 0.4)}   # palavra → (de, até, duração): o 2026 do começo e o do fim

# ── os blocos: cada um, uma lista de linhas (tipo, primeira palavra, última palavra[, opções]) ──────────────────────
#   f: fina (a fala)   m: maiúscula fina   b: maiúscula mais cheia (Roboto 300)   n: número contando; tudo branco
#   opções: "risco": instante em que o traço começa a riscar (o que saiu); "sublinha": o traço por baixo (o que
#   entrou), desenhado logo depois de a linha aparecer; "aparece": instante em que a linha aparece (senão, na primeira
#   palavra dela); "palavras": cada palavra aparece na hora em que ela diz
BLOCOS = [
    [("f", 0, 1)], [("f", 2, 4)],
    [("f", 5, 7), ("m", 8, 10)],                                                   # foi sinônimo de / UMA COISA SÓ
    [("m", 11, 12, {"risco": 7.12}), ("m", 13, 14, {"risco": 7.20}), ("m", 15, 17, {"risco": 7.28})],
    [("n", 18, 18), ("m", 19, 21)],                                                # 2026 / FOI O ANO
    [("f", 22, 26)], [("f", 27, 31)], [("f", 32, 34)],
    [("f", 35, 37), ("m", 38, 38), ("m", 39, 39)],                                 # a busca pela / HARMONIZAÇÃO / GLÚTEA
    [("f", 40, 41)], [("f", 42, 45)], [("f", 46, 48)], [("f", 49, 51)], [("f", 52, 54)],
    [("f", 55, 55), ("b", 56, 56), ("f", 57, 58), ("m", 59, 59, {"risco": 20.95})],   # NATURALIDADE e não EXAGERO
    [("f", 60, 63)], [("f", 64, 67)], [("f", 68, 70)], [("f", 71, 74)],
    [("f", 75, 79)],                                                               # o P&B entra no "exagero"
    [("m", 80, 81), ("m", 82, 84)],                                                # NO CORPO / DE VÁRIAS MULHERES
    [("f", 85, 89)],
    # o que a paciente quer (o zoom no rosto)
    [("f", 90, 91), ("b", 92, 92), ("f", 93, 96)],                                 # ela quer / FIRMEZA / onde a pele perdeu
    [("b", 97, 97), ("f", 98, 100)],                                               # CONTORNO / onde falta definição
    [("f", 101, 103), ("b", 104, 105), ("f", 106, 107)],                           # SE RECONHECENDO / no espelho
    [("f", 108, 109), ("m", 110, 112)],                                            # por isso, / O MERCADO VIROU
    # saiu / entrou
    [("f", 113, 114), ("m", 115, 115, {"risco": 39.66}), ("f", 116, 118, {"aparece": 40.10}), ("b", 119, 119, {"sublinha": True})],
    [("f", 120, 122), ("m", 123, 125, {"risco": 43.90}), ("f", 126, 128, {"aparece": 44.20}), ("b", 129, 129, {"sublinha": True})],
    [("f", 130, 133)], [("f", 134, 137)], [("f", 138, 143)],
    [("f", 144, 146), ("m", 147, 150, {"risco": 52.45}), ("f", 151, 154, {"aparece": 52.78}), ("b", 155, 156, {"sublinha": True})],
    [("f", 157, 159)], [("f", 160, 162)], [("f", 163, 167)], [("f", 168, 171)],
    [("b", 172, 173), ("b", 174, 175)],                                            # MAIS BONITA / MAIS HARMÔNICA
    [("f", 176, 179)], [("f", 180, 181)], [("f", 182, 185)],
    [("f", 186, 188), ("b", 189, 191, {"grande": True, "palavras": True, "sublinha": True})],   # 2026 mostrou que / MENOS É MAIS
    [("f", 192, 195, {"aparece": 69.05})], [("f", 196, 198)],   # "e eu trabalho assim" 0,17 s depois: o MENOS É MAIS
                                                                # fica inteiro e sublinhado por quase meio segundo
]
linhas_todas = [l for b in BLOCOS for l in b]
assert linhas_todas[0][1] == 0 and linhas_todas[-1][2] == len(ws) - 1
assert all(b[1] == a[2] + 1 for a, b in zip(linhas_todas, linhas_todas[1:])), "os blocos têm que cobrir todas as palavras"

Y_TEXTO = 1159                       # a altura de todo texto (Preenchimento, 3ª versão)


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
                if a < i < b or (i == b and not op.get("sublinha")):   # a primeira cai no zoom in (o whoosh);
                    # a última, no traço (o lápis)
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
(AQUI / "compositions" / "legendas-menos.html").write_text(
    composicao("legendas-menos", css_l, "    " + "\n    ".join(html_l), js_l))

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
        *[{"t": round(z[0] / FPS - 0.144, 3), "som": "whoosh-rapido", "vol": 0.55} for z in ZOOMS],
        # o som do cartão (whoosh, brilho, caneta, clique) no mesmo instante do vídeo dele; o volume_efeitos (0,5) e o
        # ajuste à voz dela entram como nos outros efeitos, então 2,0 deixa o cartão na mesma proporção que os outros
        {"t": MOTION_INI + 0.08 - 1 / FPS, "som": "motion-final", "vol": 2.0}]
for q in TAKES[1:-1]:                                                                  # os cortes dela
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
    "extras": [{"id": "legendas-menos", "src": "compositions/legendas-menos.html", "z": 7},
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
