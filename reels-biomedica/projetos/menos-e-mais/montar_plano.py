"""Edição do "Menos é mais" (Dra. Nádia, 17/12): 2026, a virada da harmonização corporal.
Escreve compositions/legendas-menos.html, compositions/motion-fim.html, o plano.json e roda o gerar.py.

Uso: python3 montar_video.py; python3 montar_plano.py   (na pasta do projeto)

Chegou sem tema, sem observação e sem música. O padrão dela é o do "Preenchimento glúteo" (3ª versão), que ela aprovou:
  - o vídeo como veio (os cortes dela), sem plano fechando por frase, sem zoom e sem chicote; os takes com o mesmo tom
    (montar_video.py);
  - todo texto com o meio na mesma altura (Y_TEXTO): legendas finas (Roboto 300) e as palavras que pesam em maiúsculas
    ultrafinas, aparecendo no lugar em 0,15 s (nada "sambando"), letra branca sem sombra nenhuma;
  - os números contando em bege (o "2026" do começo, 2000→2026);
  - P&B numa frase dramática: "do que o exagero causa no corpo de várias mulheres. E elas não querem isso";
  - sons como na referência de blazer marrom, um em cada evento, a 0,5 (volume_efeitos);
  - a música do "Verão", que ela escolheu ("Airport Lounge", Kevin MacLeod, CC BY 4.0), uns 12 dB abaixo da voz.
Novo: o fim é o motion final (projetos/motion-final, o cartão com a logo, "agende sua avaliação" e os contatos), que
entra por cima do último take em 0,4 s logo depois da fala, no lugar do chamado e da assinatura do Preenchimento.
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
from montar_video import FPS, MOTION_DUR, MOTION_INI, PB, TAKES, TOTAL  # noqa: E402

DUR = round(TOTAL / FPS, 4)
ws = [w for s in json.loads((AQUI / "transcricao.json").read_text()) for w in s["palavras"]]
trechos = trechos_de_fala(AQUI / "assets" / "video" / "original.mov")
ant = -1.0
for w in ws:
    w["s"] = round(max(inicio_corrigido(w["s"], trechos), ant + 0.06), 3)
    ant = w["s"]
# "entrou no estimulador": o Whisper ouviu "no" com 14% de certeza; na legenda, "o", como nas outras duas
TEXTO = {128: "o"}
BEGE = "#EED6A4"
# os números que contam: palavra → (de, até, tamanho relativo, duração)
CONTA = {18: (2000, 2026, 1.0, 0.5)}


def palavra(i, caixa_alta=False, html=True):
    t = TEXTO.get(i, ws[i]["t"])
    if caixa_alta:
        if html and i in CONTA:
            de, _, tam, _ = CONTA[i]
            return f'<span class="num" id="n{i}" style="font-size:{tam}em">{de}</span>'
        return re.sub(r"[.,:;]+$", "", t).upper()
    return t


def junta(a, b, caixa_alta=False, html=True):
    return " ".join(p for p in (palavra(i, caixa_alta, html) for i in range(a, b + 1)) if p)


def n(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


# ── legendas: (primeira palavra, última palavra) ou ("M", [(a, b), ...]) para as maiúsculas (uma tupla por linha) ──
L = [
    (0, 1), (2, 4), (5, 10),
    ("M", [(11, 12)]), ("M", [(13, 14)]), ("M", [(15, 17)]),           # "mais volume, mais projeção e mais produto"
    ("M", [(18, 18), (19, 21)]), (22, 26), (27, 31), (32, 34),         # "2026 / FOI O ANO", o 2026 contando
    (35, 37), ("M", [(38, 38), (39, 39)]), (40, 41), (42, 45),         # "HARMONIZAÇÃO / GLÚTEA"
    (46, 48), (49, 51), (52, 55), ("M", [(56, 56)]), (57, 59), (60, 63),   # "NATURALIDADE"
    (64, 67), (68, 70), (71, 74), (75, 79), ("M", [(80, 81), (82, 84)]), (85, 89),   # P&B: "o exagero causa..."
    (90, 92), (93, 96), (97, 100), (101, 103), (104, 107),
    (108, 109), ("M", [(110, 112)]),                                   # "O MERCADO VIROU"
    (113, 115), ("M", [(116, 118), (119, 119)]),                       # "saiu o volume / E ENTROU A PROPORÇÃO"
    (120, 122), (123, 125), ("M", [(126, 128), (129, 129)]),           # "E ENTROU O / ESTIMULADOR"
    (130, 133), (134, 137), (138, 143),
    (144, 146), (147, 150), (151, 154), ("M", [(155, 156)]),           # "e entrou o planejamento / EM ETAPAS"
    (157, 159), (160, 162), (163, 167), (168, 171), ("M", [(172, 173), (174, 175)]),   # "MAIS BONITA, MAIS HARMÔNICA"
    (176, 179), (180, 181), (182, 185),
    (186, 188), ("M", [(189, 191)]),                                   # "2026 mostrou que / MENOS É MAIS"
    (192, 195), (196, 198),
]
primeira = lambda e: e[0] if e[0] != "M" else e[1][0][0]
ultima = lambda e: e[1] if e[0] != "M" else e[1][-1][1]
assert primeira(L[0]) == 0 and ultima(L[-1]) == len(ws) - 1
assert all(primeira(b) == ultima(a) + 1 for a, b in zip(L, L[1:])), "as legendas têm que cobrir todas as palavras"

Y_TEXTO = 1159                       # a altura de todo texto (Preenchimento, 3ª versão)

html_l, js_l, entradas_maiusc = [], [], []
for k, e in enumerate(L):
    ini = ws[primeira(e)]["s"]
    ult = ws[ultima(e)]
    prox = ws[primeira(L[k + 1])]["s"] if k + 1 < len(L) else DUR
    fim = prox if prox - ult["e"] < 0.7 else round(ult["e"] + 0.3, 3)
    fim = min(fim, MOTION_INI)
    gid = f"g{k + 1}"
    if e[0] == "M":
        linhas = "".join(f'<div class="ml">{junta(a, b, True)}</div>' for a, b in e[1])
        # maiúscula com acento da 2ª linha em diante: a entrelinha abre de 0,84 para 0,96 (no Preenchimento, 0,92; aqui
        # o acento do Ú de GLÚTEA e o do Ô de HARMÔNICA caem bem embaixo de uma letra da linha de cima e quase encostam)
        acento = any(c in "ÁÉÍÓÚÂÊÔÃÕ" for a_, b_ in e[1][1:] for c in junta(a_, b_, True, False))
        extra = "; line-height:0.96" if acento else ""
        html_l.append(f'<div class="m" id="{gid}" style="top:{Y_TEXTO}px{extra}">{linhas}</div>')
        seguida = k > 0 and L[k - 1][0] == "M"
        if seguida:
            js_l.append(f'tl.set("#{gid}", {{opacity:1, yPercent:-50}}, {n(ini)});')
        else:
            js_l += [f'tl.set("#{gid}", {{yPercent:-50}}, {n(ini)});',
                     f'tl.fromTo("#{gid}", {{opacity:0}}, {{opacity:1, duration:0.15, ease:"none"}}, {n(ini)});']
        js_l.append(f'tl.set("#{gid}", {{opacity:0}}, {n(fim)});')
        entradas_maiusc.append((ini, seguida))
    else:
        html_l.append(f'<div class="c" id="{gid}" style="top:{Y_TEXTO}px">{junta(e[0], e[1])}</div>')
        js_l += [f'tl.set("#{gid}", {{opacity:1}}, {n(ini)});', f'tl.set("#{gid}", {{opacity:0}}, {n(fim)});']
for i, (de, ate, _, dur_c) in CONTA.items():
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


css_l = f"""    .c {{ position: absolute; left: 60px; width: 960px; transform: translateY(-50%); text-align: center; opacity: 0;
         font-family: "Roboto Ref"; font-weight: 300; font-size: 59px; line-height: 1.1; letter-spacing: -0.055em;
         color: #FFFFFF; text-shadow: {SOMBRA}; white-space: nowrap; }}
    .m {{ position: absolute; left: 20px; width: 1040px; transform: translateY(-50%); text-align: center; opacity: 0;
         font-family: "Roboto Ref"; font-weight: 100; font-size: 98px; line-height: 0.84; letter-spacing: -0.052em;
         color: #FFFFFF; text-shadow: {SOMBRA}; }}
    .ml {{ white-space: nowrap; }}
    .num {{ color: {BEGE}; font-weight: 300; text-shadow: none; }}   /* a 100 bege some no claro da poltrona */
    #txt {{ position: absolute; inset: 0; }}"""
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
        # o som do cartão (whoosh, brilho, caneta, clique) no mesmo instante do vídeo dele; o volume_efeitos (0,5) e o
        # ajuste à voz dela entram como nos outros efeitos, então 2,0 deixa o cartão na mesma proporção que os outros
        {"t": MOTION_INI + 0.08 - 1 / FPS, "som": "motion-final", "vol": 2.0}]
for q in TAKES[1:-1]:                                                                  # os cortes dela
    sons.append({"t": q / FPS, "som": "whoosh", "vol": 0.45})
for i, (_, _, _, d) in CONTA.items():                                                  # o número contando
    t = ws[i]["s"]
    sons += [{"t": round(t + k * 0.07, 3), "som": "tique", "vol": 0.7} for k in range(int(d / 0.07))]
    sons.append({"t": t + d, "som": "click-agudo", "vol": 0.7})
for t, seguida in entradas_maiusc:                                                     # as palavras que pesam
    if all(abs(t - s_["t"]) > 0.25 for s_ in sons if s_["som"] != "tique"):
        sons.append({"t": t, "som": "click-agudo", "vol": 0.7})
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
print(f"ok: {len(L)} legendas ({sum(1 for e in L if e[0] == 'M')} em maiúsculas), {len(sons)} sons extras")
