"""Plano do "Flacidez" (Dra. Nádia, 23/12): a estética de agora dela (a do "Menos é mais" v3 e do "Boca Rosa" v4),
sem perguntar.

Uso: python3 montar_plano.py   (depois do montar_video.py; escreve compositions/*.html e plano.json e roda o gerar.py)

- **Legendas de uma linha** (como no "Posso pesar o clima"): a fala em Roboto 300 59 px ou a maiúscula em Roboto 300
  84 px, uma linha por vez, trocando seca; tudo branco, sem sombra, sem risco nem sublinhado, numa altura só
  (Y_TEXTO, no cabelo dela, longe do rosto).
- **A ideia deste vídeo, tirada da fala:** são cinco histórias ("Vejo quem emagreceu... teve filho... treinou pesado...
  pegou sol... herdou uma pele mais fina") e a resposta ("E todas têm flacidez"). Cada história tem o seu plano (aberto,
  fechado, aberto, fechado, aberto, no montar_video.py) e a sua palavra em maiúscula; o fecho vem em P&B, palavra por
  palavra. A música conta junto: a batida cheia do gancho até a 5ª história, sem o grave na reflexão (o P&B, "o que a
  pele viveu", "existem caminhos") e a batida voltando no instante em que ela diz "Os bioestimuladores de colágeno".
- Cada maiúscula que pesa entra de um jeito: o 30 do gancho contando até ela dizer "30", NÃO É CEDO DEMAIS e E TODAS
  TÊM FLACIDEZ palavra por palavra, OUTRA HISTÓRIA, O QUE A PELE VIVEU e COM A SUA PELE saindo do desfoque; as das
  histórias aparecem no lugar (0,15 s).
- Um som em cada evento (volume_efeitos 0,5); "Sona" (Valante, Epidemic Sound, deep house, 120 por minuto) 15 dB
  abaixo da voz; o motion final no fim.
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

DUR = round(TOTAL / FPS, 4)
ws = [w for s in json.loads((AQUI / "transcricao.json").read_text()) for w in s["palavras"]]
trechos = trechos_de_fala(AQUI / "assets" / "video" / "original.mov")
ant = -1.0
for w in ws:
    w["s"] = round(max(inicio_corrigido(w["s"], trechos), ant + 0.06), 3)
    ant = w["s"]
TEXTO = {150: "bioestimuladores"}     # o Whisper escreveu "biotimuladores"

# (tipo, primeira palavra, última palavra[, opções]); tipo f: a fala, b: maiúscula. Opções: "palavras" (cada palavra
# aparece quando ela diz), "desfoca" (sai do desfoque), "conta" (palavra do número, de, até: conta até ela dizer)
L = [
    ("f", 0, 2), ("b", 3, 6, {"conta": (5, 10, 30)}), ("f", 7, 11), ("f", 12, 15), ("f", 16, 17),   # gancho
    ("b", 18, 21, {"palavras": True}), ("f", 22, 25), ("f", 26, 29),                 # NÃO É CEDO DEMAIS
    ("f", 30, 33), ("f", 34, 38), ("f", 39, 42), ("f", 43, 44), ("b", 45, 46, {"desfoca": True}),  # OUTRA HISTÓRIA
    ("f", 47, 50), ("f", 51, 53), ("b", 54, 56), ("f", 57, 61),                      # 1: emagreceu / EXCESSO DE PELE
    ("f", 62, 65), ("f", 66, 69), ("b", 70, 71),                                     # 2: teve filho / O ABDÔMEN
    ("f", 72, 73), ("b", 74, 75), ("f", 76, 80), ("f", 81, 84), ("f", 85, 86),       # 3: TREINOU PESADO
    ("f", 87, 89), ("b", 90, 92), ("f", 93, 95), ("f", 96, 100), ("b", 101, 103),    # 4: SOL EM EXCESSO / DESTRÓI...
    ("f", 104, 107), ("f", 108, 109), ("b", 110, 113),                               # 5: UMA PELE MAIS FINA
    ("b", 114, 117, {"palavras": True}),                                             # E TODAS TÊM FLACIDEZ (P&B)
    ("f", 118, 121), ("f", 122, 127), ("f", 128, 130), ("b", 131, 135, {"desfoca": True}),  # O QUE A PELE VIVEU
    ("f", 136, 139), ("f", 140, 142), ("f", 143, 144), ("f", 145, 148),              # ... existem caminhos
    ("f", 149, 150), ("f", 151, 154), ("f", 155, 156), ("b", 157, 158), ("f", 159, 161),  # A FIRMEZA
    ("f", 162, 165), ("b", 166, 168),                                                # DE UMA AVALIAÇÃO
    ("f", 169, 170), ("f", 171, 173), ("b", 174, 177), ("f", 178, 181), ("f", 182, 185),  # TEM A MESMA CAUSA
    ("f", 186, 190), ("f", 191, 194), ("f", 195, 197), ("f", 198, 200), ("f", 201, 203),  # o fecho, de perto
    ("f", 204, 208), ("b", 209, 212, {"desfoca": True}),                             # COM A SUA PELE
]
assert L[0][1] == 0 and L[-1][2] == len(ws) - 1
assert all(b[1] == a[2] + 1 for a, b in zip(L, L[1:])), "as legendas têm que cobrir todas as palavras"

Y_TEXTO = 1240                       # o meio da linha: no cabelo dela, ~200 px abaixo do queixo no plano aberto (o mais
#   escuro do quadro entre 1120 e 1280; abaixo disso, a saia branca e o mármore)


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
    elif op.get("conta"):
        ic, de, _ = op["conta"]
        conteudo = " ".join(f'<span class="num" id="{lid}n">{de}</span>' if i == ic else palavra(i, True)
                            for i in range(a, b + 1))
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
        if not op.get("conta"):
            sons_texto.append((ini, "click-agudo", 0.7))
    if op.get("conta"):                                # o número conta do começo da linha até ela dizer o número
        ic, de, ate = op["conta"]
        dur_c = round(w_(ic) - ini, 3)
        js_l += [f'tl.set("#{lid}n", {{innerText:{de}}}, 0);',
                 f'tl.fromTo("#{lid}n", {{innerText:{de}}}, {{innerText:{ate}, snap:{{innerText:1}}, duration:{dur_c}, '
                 f'ease:"power1.out", immediateRender:false}}, {n(ini)});']
        sons_texto += [(round(ini + j * 0.07, 3), "tique", 0.5) for j in range(int(dur_c / 0.07))]
        sons_texto.append((w_(ic), "click-agudo", 0.7))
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
    .pal {{ opacity: 0; }}
    .num {{ font-variant-numeric: tabular-nums; }}"""
(AQUI / "compositions").mkdir(exist_ok=True)
(AQUI / "compositions" / "legendas-fl.html").write_text(
    composicao("legendas-fl", css_l, "    " + "\n    ".join(html_l), js_l))

# ── o cartão de fim: o motion final por cima do último take, entrando em 0,4 s ──
css_m = """    #fim { position: absolute; inset: 0; opacity: 0; }
    #fim video { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }"""
corpo_m = (f'    <div id="fim"><video id="v-fim" class="clip" src="assets/video/motion-final.mp4" '
           f'data-start="{n(MOTION_INI)}" data-duration="{n(MOTION_DUR)}" data-media-start="0" muted playsinline></video></div>')
js_m = [f'tl.fromTo("#fim", {{opacity:0}}, {{opacity:1, duration:0.4, ease:"power1.inOut"}}, {n(MOTION_INI)});']
(AQUI / "compositions" / "motion-fim.html").write_text(composicao("motion-fim", css_m, corpo_m, js_m))

# ── sons (um em cada evento, nunca dois a menos de 0,4 s; os tiques do número à parte) ──────────────────────────────
# o grave em cada P&B; nas outras trocas de plano, o whoosh-rapido com o pico (0,144 s) no corte quando o plano fecha e
# o whoosh quando abre ou troca de take
INICIOS_PB = {a for a, _ in PBS}
sons = [*[{"t": a / FPS + 0.01, "som": "impacto", "vol": 0.9} for a in sorted(INICIOS_PB)],
        {"t": w_(131), "som": "brilho", "vol": 0.6},                                    # "o que a pele viveu"
        # o som do cartão no mesmo instante do vídeo dele (2,0 × volume_efeitos 0,5, como nos outros)
        {"t": MOTION_INI + 0.08 - 1 / FPS, "som": "motion-final", "vol": 2.0}]
for antes, plano in zip(PLANOS, PLANOS[1:]):
    q = plano[0]
    if q in INICIOS_PB:
        continue
    fecha = zoom(plano) > zoom(antes) and q not in TAKES
    t = round(q / FPS - 0.144, 3) if fecha else q / FPS
    if all(abs(t - s_["t"]) > 0.4 for s_ in sons):
        sons.append({"t": t, "som": "whoosh-rapido" if fecha else "whoosh", "vol": 0.45})
for t, som, vol in sorted(sons_texto):                                                 # as maiúsculas e o número
    if som == "tique" or all(abs(t - s_["t"]) > 0.4 for s_ in sons if s_["som"] != "tique"):
        sons.append({"t": t, "som": som, "vol": vol})
sons.sort(key=lambda s: s["t"])

# música: "Sona" (Valante, Epidemic Sound), deep house a 119,98 por minuto, o bumbo a 0,447 s do arquivo. O arquivo tem
# a batida cheia de 15,95 a 47,95 s, um respiro sem grave de 47,95 a 63,95 s e a batida de novo a partir de 63,95 s.
# Começando em 15,947 s, a batida cheia entra com o vídeo, o respiro cai em 32,0 s (a 5ª história, o P&B e a
# reflexão) e a batida volta em 48,0 s, junto do "Os bioestimuladores de colágeno" (48,04 s) e do zoom dele
BPM, FASE = 119.98, 0.447
BATIDA = 60 / BPM
INICIO_TRILHA = round(FASE + 31 * BATIDA, 4)          # 15,947 s: o 1º tempo da batida cheia
TRILHA = {"src": "assets/musica/ES_Sona-Valante.mp3", "inicio_trilha": INICIO_TRILHA, "fade_in": 0.05,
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
    "extras": [{"id": "legendas-fl", "src": "compositions/legendas-fl.html", "z": 7},
               {"id": "motion-fim", "src": "compositions/motion-fim.html", "z": 9}],
    "sfx_extra": sons,
    "volume_efeitos": 0.5,
    "trilha": TRILHA,
}
(AQUI / "plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1))
subprocess.run(["python3", str(SCRIPTS / "gerar.py"), str(AQUI)], check=True)
print(f"ok: {len(L)} legendas de uma linha, {sum(1 for l in L if l[0] != 'f')} em maiúsculas, {len(sons)} sons extras; "
      f"trilha a partir de {INICIO_TRILHA} s")
