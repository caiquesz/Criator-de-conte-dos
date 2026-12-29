"""Plano do "Caso celulite" (Dra. Nádia, 29/12): a paciente de 21 anos, no padrão de agora dela (o do "Flacidez" v2),
com as fotos e o vídeo do procedimento que vieram pelo chat.

Uso: python3 montar_video.py; python3 preparar_midia.py; python3 montar_plano.py   (na pasta do projeto)
Escreve compositions/legendas-cc.html, midia-cc.html e motion-fim.html, o plano.json e roda o gerar.py.

- **Legendas de uma linha** (como no "Posso pesar o clima"): a fala em Roboto 300 59 px ou a maiúscula em Roboto 300
  84 px, uma linha por vez, trocando seca; tudo branco, sem sombra, sem risco nem sublinhado, numa altura só (Y_TEXTO).
- **A história do caso, contada pelas imagens** (a referência do antes e depois da dentista): no "Essa foto é o antes
  do procedimento", o antes numa faixa de cantos arredondados no alto, saindo do desfoque, com ela embaixo; no
  "Subcisão para soltar os septos que tracionavam a pele", a foto da marcação em tela cheia, chegando devagar; no "e
  bioestimulador de colágeno para devolver a firmeza", o vídeo do procedimento (a seringa junto da marcação) em tela
  cheia; no "Olha esse depois", o depois na faixa; e no "A diferença é gritante", o par lado a lado na mesma escala de
  corpo, o antes à esquerda e o depois chegando com o fio branco no "diferença". Cada imagem só enquanto ela fala dela,
  e as trocas caem nos cortes dela.
- **A fala da paciente em P&B** (montar_video.py), como uma lembrança, com o grave na entrada.
- **A música conta junto:** "Coastal" (Heyson, Epidemic Sound, deep house, 120 por minuto) tem 16 compassos de
  respiro (só o bumbo e o baixo) e uma pausa de 1,5 s antes da batida cheia voltar. Começando o arquivo em 94,2 s, a
  batida cheia acompanha o gancho ("Essa paciente tem 21 anos"), o respiro começa no "Ela chegou até o consultório", a
  pausa cai no "o que somou muito no resultado" e a batida volta no instante do "Olha esse depois", com a foto.
- Um som em cada evento (volume_efeitos 0,5), 15 dB abaixo da voz; o motion final no fim.
- **2ª versão** ("no começo, até lá pelos 20 segundos, faltou algo pra chamar a atenção, alguma imagem do paciente";
  "pra prender a pessoa do começo até o final"): **o gancho é o resultado** — no "Essa paciente tem 21 anos", o antes
  na metade de cima e o depois na de baixo, em tela cheia, com o fio branco atravessando e as duas fotos assentando
  de um tranco de zoom; abre como uma porta (o antes sobe, o depois desce) e revela ela no "Ela chegou". E as imagens
  da paciente vêm mais cedo: o procedimento no "que chegam aqui no consultório", a marcação no "Celulite e pele sem
  firmeza na região do glúteo e da coxa", e no "Subcisão" o procedimento de novo (outro trecho), cortando para o de
  perto no "e bioestimulador".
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
from montar_video import FPS, MOTION_DUR, MOTION_INI, PBS, PLANOS, TAKES, TOTAL, zoom  # noqa: E402
from preparar_midia import PAR_A, PAR_L, PILHA_A, PILHA_D, PRE, PROCS, UNICA  # noqa: E402

DUR = round(TOTAL / FPS, 4)
ws = [w for s in json.loads((AQUI / "transcricao.json").read_text()) for w in s["palavras"]]
assert len(ws) == 147, len(ws)
trechos = trechos_de_fala(AQUI / "assets" / "video" / "original.mov")
ant = -1.0
for w in ws:
    w["s"] = round(max(inicio_corrigido(w["s"], trechos), ant + 0.06), 3)
    ant = w["s"]
TEXTO = {13: "Nádia,"}               # o Whisper escreveu "Nadia,"

# (tipo, primeira palavra, última palavra[, opções]); tipo f: a fala, b: maiúscula. Opções: "palavras" (cada palavra
# aparece quando ela diz), "desfoca" (sai do desfoque)
L = [
    ("f", 0, 2), ("b", 3, 4), ("f", 5, 9), ("f", 10, 12),                           # Essa paciente tem / 21 ANOS
    ("f", 13, 19), ("f", 20, 22), ("b", 23, 25, {"palavras": True}),                 # a fala dela, em P&B
    ("f", 26, 31),                                                                   # E eu já entendi na hora.
    ("f", 32, 34), ("f", 35, 37), ("b", 38, 39), ("f", 40, 44),                      # MAIS COMUNS
    ("b", 45, 45, {"desfoca": True}), ("f", 46, 49), ("f", 50, 53), ("f", 54, 56),   # CELULITE
    ("f", 57, 59), ("b", 60, 61), ("f", 62, 63),                                     # o antes: O ANTES
    ("f", 64, 68), ("f", 69, 72),                                                    # O que a gente fez...
    ("b", 73, 73, {"desfoca": True}), ("f", 74, 77), ("f", 78, 81),                  # a marcação: SUBCISÃO
    ("b", 82, 83), ("f", 84, 85), ("f", 86, 89),                                     # o procedimento: E BIOESTIMULADOR
    ("f", 90, 92), ("f", 93, 95), ("f", 96, 98), ("f", 99, 100),                     # Durante o tratamento...
    ("f", 101, 103), ("f", 104, 106),                                                # o que somou muito no resultado.
    ("b", 107, 109, {"palavras": True}),                                             # o depois: OLHA ESSE DEPOIS
    ("f", 110, 111), ("b", 112, 113), ("f", 114, 117), ("b", 118, 119),              # o par: É GRITANTE / 21 ANOS
    ("f", 120, 124), ("f", 125, 129), ("b", 130, 131, {"desfoca": True}),            # NÃO É
    ("f", 132, 136), ("b", 137, 138), ("f", 139, 142), ("b", 143, 146, {"desfoca": True}),  # NO DIRECT / PODE SER A SUA
]
assert L[0][1] == 0 and L[-1][2] == len(ws) - 1
assert all(b[1] == a[2] + 1 for a, b in zip(L, L[1:])), "as legendas têm que cobrir todas as palavras"

Y_TEXTO = 1240                       # o meio da linha: nas mãos e nos braços dela, ~235 px abaixo do queixo no plano aberto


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
    if fim - ini < 0.3:
        curtas.append((k, " ".join(palavra(i, False) for i in range(a, b + 1)), round(fim - ini, 2)))
    lid = f"l{k + 1}"
    if op.get("palavras"):
        conteudo = " ".join(f'<span class="pal" id="{lid}p{i}">{palavra(i, True)}</span>' for i in range(a, b + 1))
    else:
        conteudo = " ".join(palavra(i, tipo != "f") for i in range(a, b + 1))
    html_l.append(f'<div class="b r r{tipo}" id="{lid}" style="top:{Y_TEXTO}px">{conteudo}</div>')
    js_l.append(f'tl.set("#{lid}", {{opacity:0}}, {n(fim)});')
    if tipo == "f":                                    # a fala troca seca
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
(AQUI / "compositions" / "legendas-cc.html").write_text(
    composicao("legendas-cc", css_l, "    " + "\n    ".join(html_l), js_l))

# ── as fotos e o vídeo do procedimento (preparar_midia.py) ─────────────────────────────────────────────────────────
UNI_L, UNI_A = UNICA
UNI_X, UNI_Y = (1080 - UNI_L) // 2, 70          # no alto, acima da cabeça dela (o cabelo começa a ~685 px)
PAR_X, PAR_Y, FIO = 40, 80, 4
Q = {a: a / FPS for a in TAKES}
GANCHO_FIM = w_(5) - 0.03                        # o resultado em tela cheia até o "Ela chegou até o consultório"
ABRE = 0.32                                      # a porta abrindo: termina no fim do gancho
# os trechos do procedimento em tela cheia: (arquivo, início, fim), cada um na fala que ele ilustra
P_TRECHOS = [
    ("proc-consultorio", 345 / FPS, w_(45) - 0.03),  # "que chegam aqui no consultório."
    ("proc-subcisao", 656 / FPS, Q[754]),            # "Subcisão para soltar os septos que tracionavam a pele"
    ("proc-bio", Q[754], Q[842]),                    # "e bioestimulador de colágeno para devolver a firmeza"
]
MARC_INI, MARC_FIM = w_(45) - 0.03, Q[522]       # "Celulite e pele sem firmeza na região do glúteo e da coxa."
ANTES_INI, ANTES_FIM = Q[522], Q[587] - 0.02     # o trecho dela do "Essa foto é o antes do procedimento"
# as telas cheias (o vídeo dela fica escondido): nenhuma troca de plano soa dentro delas
CHEIAS = [(0, GANCHO_FIM), (345 / FPS, MARC_FIM), (656 / FPS, Q[842])]
DEP_INI, DEP_FIM = w_(107) - 0.03, Q[1057] - 0.03   # "Olha esse depois", até o corte dela
PAR_E, PAR_D, PAR_FIM = Q[1057], w_(111), Q[1172] - 0.02   # o antes no corte dela; o depois e o fio no "diferença"
assert any(p[0] <= 522 and 587 <= p[1] and p[3] is None for p in PLANOS)
for nome, ini, fim in P_TRECHOS:
    t0, t1 = PROCS[nome]
    assert fim - ini <= t1 - t0 + 0.2 + 1e-6, f"{nome}: o trecho do vídeo é curto para a fala ({fim - ini:.2f} s)"
assert P_TRECHOS[0][2] == MARC_INI and P_TRECHOS[1][2] == P_TRECHOS[2][1]
PI_L, PI_A = PILHA_A
PI_D = PILHA_D[1]
FIO_G = 1920 - PI_A - PI_D


def img(nome, id_):
    return f'<img id="{id_}" src="assets/fotos/{nome}.jpg" alt="" />'


html_m = [
    f'<div class="cheia" id="gancho"><div class="metade" id="g-a">{img("pilha-antes", "i-g-a")}</div>'
    f'<div class="metade" id="g-d">{img("pilha-depois", "i-g-d")}</div><i id="fio-g"></i></div>',
    *[f'<div class="cheia" id="c-{nome}"><video id="v-{nome}" class="clip" src="assets/broll/{nome}.mp4" '
      f'data-start="{n(ini - PRE / FPS)}" data-duration="{n(fim - ini + PRE / FPS)}" data-media-start="0" '
      f'muted playsinline></video></div>' for nome, ini, fim in P_TRECHOS],
    f'<div class="cheia" id="c-marc">{img("cheia-marcacao", "i-marc")}</div>',
    f'<div class="unica" id="u-antes">{img("unica-antes", "i-u-antes")}</div>',
    f'<div class="unica" id="u-dep">{img("unica-depois", "i-u-dep")}</div>',
    f'<div class="par" id="par"><div class="lado" id="par-e">{img("par-antes", "i-par-e")}</div><i id="fio"></i>'
    f'<div class="lado" id="par-d">{img("par-depois", "i-par-d")}</div></div>',
]
js_m = [
    # o gancho: o resultado já no 1º quadro, as duas fotos assentando de um tranco de zoom e o fio correndo de lado a
    # lado; no fim, abre como uma porta (o antes sobe, o depois desce) e ela aparece no "Ela chegou"
    f'tl.fromTo(["#i-g-a", "#i-g-d"], {{scale:1.08}}, {{scale:1, duration:{n(GANCHO_FIM - ABRE)}, ease:"power2.out"}}, 0);',
    f'tl.fromTo("#fio-g", {{scaleX:0}}, {{scaleX:1, duration:0.5, ease:"power2.out"}}, 0);',
    f'tl.to("#g-a", {{yPercent:-101, duration:{ABRE}, ease:"power2.in"}}, {n(GANCHO_FIM - ABRE)});',
    f'tl.to("#g-d", {{yPercent:101, duration:{ABRE}, ease:"power2.in"}}, {n(GANCHO_FIM - ABRE)});',
    f'tl.to("#fio-g", {{opacity:0, duration:0.12, ease:"none"}}, {n(GANCHO_FIM - ABRE)});',
    f'tl.set("#gancho", {{opacity:0}}, {n(GANCHO_FIM)});',
    # o procedimento em tela cheia: cada trecho chega com um tranco de zoom e sai seco
    *[x for nome, ini, fim in P_TRECHOS for x in (
        f'tl.set("#c-{nome}", {{opacity:1}}, {n(ini)});',
        f'tl.fromTo("#v-{nome}", {{scale:1.1}}, {{scale:1, duration:0.45, ease:"expo.out", immediateRender:false}}, {n(ini)});',
        f'tl.set("#c-{nome}", {{opacity:0}}, {n(fim)});')],
    # a marcação em tela cheia, em corte seco depois do procedimento, chegando devagar até o corte dela
    f'tl.set("#c-marc", {{opacity:1}}, {n(MARC_INI)});',
    f'tl.fromTo("#i-marc", {{scale:1}}, {{scale:1.06, duration:{n(MARC_FIM - MARC_INI)}, ease:"none", immediateRender:false}}, {n(MARC_INI)});',
    f'tl.set("#c-marc", {{opacity:0}}, {n(MARC_FIM)});',
    # o antes: a faixa sai do desfoque, crescendo de leve, e esmaece antes do corte dela
    f'tl.fromTo("#u-antes", {{opacity:0, scale:1.05, filter:"blur(16px)"}}, {{opacity:1, scale:1, filter:"blur(0px)", duration:0.5, ease:"power2.out", immediateRender:false}}, {n(ANTES_INI)});',
    f'tl.to("#u-antes", {{opacity:0, duration:0.25, ease:"none"}}, {n(ANTES_FIM - 0.25)});',
    # o depois na faixa, como o antes
    f'tl.fromTo("#u-dep", {{opacity:0, scale:1.05, filter:"blur(16px)"}}, {{opacity:1, scale:1, filter:"blur(0px)", duration:0.4, ease:"power2.out", immediateRender:false}}, {n(DEP_INI)});',
    f'tl.set("#u-dep", {{opacity:0}}, {n(DEP_FIM)});',
    # o par: o antes no corte dela, o depois e o fio no "diferença"; esmaece antes do corte seguinte
    f'tl.fromTo("#par", {{opacity:0, scale:0.92}}, {{opacity:1, scale:1, duration:0.35, ease:"power2.out", immediateRender:false}}, {n(PAR_E)});',
    f'tl.set("#par-d", {{opacity:0}}, {n(PAR_E)});',
    f'tl.fromTo("#par-d", {{opacity:0, filter:"blur(14px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.4, ease:"power2.out", immediateRender:false}}, {n(PAR_D)});',
    f'tl.fromTo("#fio", {{scaleY:0}}, {{scaleY:1, duration:0.4, ease:"power2.out", immediateRender:false}}, {n(PAR_D)});',
    f'tl.to("#par", {{opacity:0, duration:0.22, ease:"none"}}, {n(PAR_FIM - 0.22)});',
]
css_m = f"""    .unica {{ position: absolute; left: {UNI_X}px; top: {UNI_Y}px; width: {UNI_L}px; height: {UNI_A}px; overflow: hidden;
             border-radius: 26px; opacity: 0; transform-origin: 50% 50%; }}
    .unica img {{ width: {UNI_L}px; height: {UNI_A}px; display: block; }}
    .cheia {{ position: absolute; inset: 0; overflow: hidden; opacity: 0; }}
    #gancho {{ opacity: 1; overflow: visible; }}
    .metade {{ position: absolute; left: 0; width: {PI_L}px; overflow: hidden; }}
    #g-a {{ top: 0; height: {PI_A}px; }}
    #g-d {{ top: {PI_A + FIO_G}px; height: {PI_D}px; }}
    #gancho .metade img {{ position: static; width: {PI_L}px; height: 100%; display: block; object-fit: fill;
                          transform-origin: 50% 50%; }}   /* mais forte que o ".cheia img" (tela inteira) */
    #fio-g {{ position: absolute; left: 0; top: {PI_A}px; width: 1080px; height: {FIO_G}px; background: #FFFFFF;
             transform: scaleX(0); transform-origin: 50% 50%; }}
    .cheia img, .cheia video {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover;
                               transform-origin: 50% 62%; }}
    .par {{ position: absolute; left: {PAR_X}px; top: {PAR_Y}px; width: {2 * PAR_L + FIO}px; height: {PAR_A}px; opacity: 0;
           transform-origin: 50% 50%; }}
    .par .lado {{ position: absolute; top: 0; width: {PAR_L}px; height: {PAR_A}px; overflow: hidden; }}
    #par-e {{ left: 0; }}
    #par-d {{ left: {PAR_L + FIO}px; }}
    .par .lado img {{ width: {PAR_L}px; height: {PAR_A}px; display: block; }}
    #fio {{ position: absolute; left: {PAR_L}px; top: 0; width: {FIO}px; height: {PAR_A}px; background: #FFFFFF;
           transform: scaleY(0); transform-origin: 50% 0; }}"""
(AQUI / "compositions" / "midia-cc.html").write_text(composicao("midia-cc", css_m, "    " + "\n    ".join(html_m), js_m))

# ── o cartão de fim: o motion final por cima do último take, entrando em 0,4 s ──
css_f = """    #fim { position: absolute; inset: 0; opacity: 0; }
    #fim video { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }"""
corpo_f = (f'    <div id="fim"><video id="v-fim" class="clip" src="assets/video/motion-final.mp4" '
           f'data-start="{n(MOTION_INI)}" data-duration="{n(MOTION_DUR)}" data-media-start="0" muted playsinline></video></div>')
js_f = [f'tl.fromTo("#fim", {{opacity:0}}, {{opacity:1, duration:0.4, ease:"power1.inOut"}}, {n(MOTION_INI)});']
(AQUI / "compositions" / "motion-fim.html").write_text(composicao("motion-fim", css_f, corpo_f, js_f))

# ── sons (um em cada evento, nunca dois a menos de 0,4 s) ─────────────────────────────────────────────────────────
# o grave no P&B; a foto e o vídeo, cada um com o seu; nas outras trocas de plano, o whoosh-rapido com o pico (0,144 s)
# no corte quando o plano fecha e o whoosh quando abre ou troca de take. O cartão de fim com os sons dele (os do
# projeto motion-final, nos mesmos instantes: o cartão aqui começa no 0,417 s dele)
INICIOS_PB = {a for a, _ in PBS}
MIDIA = {345: ("whoosh", 0.6), 522: ("whoosh", 0.6), 656: ("whoosh", 0.6), 754: ("whoosh-rapido", 0.6),
         1057: ("whoosh", 0.6)}
sons = [*[{"t": a / FPS + 0.01, "som": "impacto", "vol": 0.9} for a in sorted(INICIOS_PB)],
        {"t": 0.03, "som": "brilho", "vol": 0.5},                            # o gancho: o resultado
        {"t": round(GANCHO_FIM - ABRE, 3), "som": "whoosh", "vol": 0.6},       # a porta abrindo
        {"t": round(MARC_INI - 0.144, 3), "som": "whoosh-rapido", "vol": 0.6},  # a marcação, em corte seco
        {"t": DEP_INI, "som": "brilho", "vol": 0.6},                         # o depois
        {"t": PAR_D, "som": "click", "vol": 0.6},                            # o 2º lado do par, com o fio
        *[{"t": q / FPS - (0.144 if som == "whoosh-rapido" else 0), "som": som, "vol": vol} for q, (som, vol) in MIDIA.items()],
        {"t": MOTION_INI, "som": "whoosh", "vol": 0.5},
        {"t": MOTION_INI + 0.533, "som": "sparkle", "vol": 0.6},
        {"t": MOTION_INI + 0.933, "som": "lapis", "vol": 0.5},
        {"t": MOTION_INI + 1.883, "som": "click-soft", "vol": 0.6}]
for antes, plano in zip(PLANOS, PLANOS[1:]):
    q = plano[0]
    if q in INICIOS_PB or q in MIDIA or any(a * FPS - 1 < q < b * FPS for a, b in CHEIAS):
        continue
    fecha = zoom(plano) > zoom(antes) and q not in TAKES
    t = round(q / FPS - 0.144, 3) if fecha else q / FPS
    if all(abs(t - s_["t"]) > 0.4 for s_ in sons):
        sons.append({"t": t, "som": "whoosh-rapido" if fecha else "whoosh", "vol": 0.45})
for t, som, vol in sorted(sons_texto):                                     # as maiúsculas
    if all(abs(t - s_["t"]) > 0.4 for s_ in sons):
        sons.append({"t": t, "som": som, "vol": vol})
sons.sort(key=lambda s: s["t"])

# música: "Coastal" (Heyson, Epidemic Sound), deep house a 120 por minuto, o bumbo nos 0,0/0,5 s de cada segundo do
# arquivo. A batida cheia vai até 96,5 s; de 96,5 a 126,5 s, o respiro (bumbo e baixo); de 126,5 a 128,5 s, a pausa (só
# o ataque de caixa no fim) e a batida cheia volta no bumbo de 128,5 s. Esse bumbo cai no "Olha esse depois"
VOLTA_ARQ = 128.5
INICIO_TRILHA = round(VOLTA_ARQ - DEP_INI, 3)
TRILHA = {"src": "assets/musica/ES_Coastal-Heyson.mp3", "inicio_trilha": INICIO_TRILHA, "fade_in": 0.05,
          "fade_out": 2.0, "abaixo_da_voz_db": 15, "sobe_nas_pausas_db": 6}
plano = {
    "video": "assets/video/base.mp4",
    "video_original": "assets/video/voz.wav",          # o som do original, amostra por amostra, e o silêncio do fim
    "video_tem_audio": True,
    "duracao": DUR,
    "cores": {"texto": "#FFFFFF", "destaque": "#FFFFFF", "destaque_escuro": "#FFFFFF", "brilho": False, "vazamento": "#FF7A2E"},
    "legendas": [],
    "fotos": [],
    "transicoes": [],
    "extras": [{"id": "midia-cc", "src": "compositions/midia-cc.html", "z": 6},
               {"id": "legendas-cc", "src": "compositions/legendas-cc.html", "z": 7},
               {"id": "motion-fim", "src": "compositions/motion-fim.html", "z": 9}],
    "sfx_extra": sons,
    "volume_efeitos": 0.5,
    "trilha": TRILHA,
}
(AQUI / "plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1))
subprocess.run(["python3", str(SCRIPTS / "gerar.py"), str(AQUI)], check=True)
print(f"ok: {len(L)} legendas de uma linha, {sum(1 for l in L if l[0] != 'f')} em maiúsculas, {len(sons)} sons extras; "
      f"trilha a partir de {INICIO_TRILHA} s (a batida volta em {DEP_INI:.2f} s); antes {ANTES_INI:.2f}–{ANTES_FIM:.2f}, "
      f"gancho 0–{GANCHO_FIM:.2f}, marcação {MARC_INI:.2f}–{MARC_FIM:.2f}, procedimento "
      f"{', '.join(f'{i:.2f}–{f:.2f}' for _, i, f in P_TRECHOS)}, depois {DEP_INI:.2f}–{DEP_FIM:.2f}, "
      f"par {PAR_E:.2f}–{PAR_FIM:.2f}")
