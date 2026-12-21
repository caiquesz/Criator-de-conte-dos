"""Edição do "Bioestimulador de colágeno" (Dra. Nádia, 21/12).
Escreve compositions/legendas-bio.html, compositions/motion-fim.html, o plano.json e roda o gerar.py.

Uso: python3 montar_video.py; python3 preparar_musica.py; python3 montar_plano.py   (na pasta do projeto)

1ª versão: o padrão do "Menos é mais" v3 (riscado no que não funciona, sublinhado na solução, o "25" contando).
2ª versão (21/12: "não gostei desses riscos em várias frases, pode deixar em alguma para deixar algo mais dramático,
mas em todas ficou enjoativo"; "desça as legendas um pouco"; "use muito sua criatividade, todos estão ficando muito
iguais"). Este vídeo ganhou uma ideia só dele, que conta a fala:
  - **o gráfico do colágeno**, uma linha branca fina desenhada por cima dela enquanto ela explica: sobe até o pico no
    "25" (um ponto e "25 anos"), e no "o corpo para de produzir colágeno na mesma intensidade" desce devagar, no ritmo
    da fala ("é gradual"). No fim, no "Ele devolve toda a firmeza e sustentação", o mesmo gráfico volta com a queda
    apagada e uma linha nova **subindo** a partir dos 40 (com um brilho no "sustentação"). Sem números no eixo da
    produção: é o desenho do que ela diz, não um dado;
  - **o risco ficou só no momento mais dramático**, no P&B: "Não existe / CREME / TREINO / OU DIETA";
  - sublinhado nenhum; **cada palavra que pesa com um jeito próprio de entrar**: a lista do gancho trocando no lugar,
    uma palavra grande por vez (CREMES → ÁGUA → COLÁGENO EM PÓ → TREINO) e "E NADA"; VISÍVEL saindo do desfoque ("só
    não é visível"); SILENCIOSO letra por letra, devagar e **sem som** (o único texto sem clique); FRUSTRAÇÃO grande
    no close em P&B; É O ESTÍMULO grande, palavra por palavra, quando a cor volta;
  - **a música conta junto** (preparar_musica.py): abafada no P&B (o problema) e limpa de novo quando a cor volta
    ("O que existe é o estímulo");
  - o texto desceu 90 px (`Y_TEXTO` 1110, era 1020), sempre com o meio na mesma altura; o gráfico fica entre o queixo
    dela e a legenda, que no tempo dele tem uma linha só;
  - os planos (montar_video.py): abre fechado no rosto ("Quando o assunto é colágeno") e abre no "eu já sei".
3ª versão (21/12: "não gostei dos gráficos"; "pode descer a legenda um pouco mais"; "o zoom ficou muito agressivo,
muito focado no rosto dela"):
  - **o gráfico saiu**: no lugar, "Por volta dos / 25 / ANOS" com o 25 contando (0→25) e "o corpo para de produzir /
    COLÁGENO / na mesma intensidade"; no fim, "Ele devolve toda a / FIRMEZA / E SUSTENTAÇÃO" num bloco só, com o brilho
    no "sustentação";
  - o texto desceu mais 90 px (`Y_TEXTO` 1200);
  - os zooms ficaram leves (montar_video.py) e o whoosh deles, mais baixo (0,45, o mesmo das voltas ao aberto).
  Ficou da 2ª: o risco só no "creme, treino ou dieta", a lista trocando no lugar, VISÍVEL do desfoque, SILENCIOSO letra
  por letra, a música abafada no P&B.
4ª versão (21/12: "dá uma diferencializada, faz ele bem diferente mesmo; o que você acha que ficaria bom nessa
estética da Nádia, de acordo com o seu gosto"): a estética de **revista** (editorial de moda, como os posts dela):
  - **menos texto em maiúscula, e o que fica, gigante**: COLÁGENO no gancho, o 25, FRUSTRAÇÃO e ESTÍMULO ocupam a largura
    da tela (160–360 px), as letras aparecendo depressa uma a uma, com um whoosh grave; o resto é legenda calma, fina,
    uma frase por vez (MOTIVO, RECEITINHAS, GRANDE ALIADO e o 2º COLÁGENO viraram legenda);
  - a lista do gancho numerada, pequena, em cima de cada palavra (01, 02, 03, 04), como num índice; o "E NADA" sem número;
  - **música nova**: "Bossa Antigua" (bossa nova, Kevin MacLeod, CC BY 4.0); a "Airport Lounge" estava em todos.
  Ficou da 3ª: os zooms leves, a legenda a 1200, o risco só no "creme, treino ou dieta", VISÍVEL e SILENCIOSO.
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
TEXTO = {}
CONTA = {30: (0, 25, 0.5)}           # palavra → (de, até, duração): o "25 anos" (3ª versão, no lugar do gráfico)

# ── os blocos: cada um, uma lista de linhas (tipo, primeira palavra, última palavra[, opções]) ──────────────────────
#   f: fina (a fala)   m: maiúscula fina   b: maiúscula mais cheia (Roboto 300)   n: número contando; tudo branco
#   opções: "risco": instante em que o traço começa a riscar; "sublinha": o traço por baixo; "aparece": instante em que
#   a linha aparece (senão, na primeira palavra dela); "palavras": cada palavra aparece na hora em que ela diz;
#   "grande": maiúscula maior; "desfoca": aparece saindo do desfoque; "letras": letra por letra, sem som;
#   h: a palavra gigante (4ª versão), com "tam" (px), letra por letra depressa e um whoosh grave; "tam" também no n;
#   "indice": um número pequeno em cima da palavra (a lista)
BLOCOS = [
    [("f", 0, 3), ("h", 4, 4, {"tam": 190})],                                      # Quando o assunto é / COLÁGENO
    [("f", 5, 7), ("f", 8, 10)],                                                   # eu já sei, / você já tentou
    # a lista: uma palavra por vez, no lugar, com o número dela pequeno em cima (01–04)
    [("b", 11, 11, {"grande": True, "indice": "01"})], [("b", 12, 12, {"grande": True, "indice": "02"})],
    [("b", 13, 15, {"grande": True, "indice": "03"})], [("b", 16, 16, {"grande": True, "indice": "04"})],
    [("b", 17, 18, {"grande": True}), ("f", 19, 19)],                              # E NADA / resolveu. (o zoom in)
    [("f", 20, 22)],                                                               # Existe um motivo,
    [("f", 23, 25), ("b", 26, 26, {"desfoca": True})],                             # só não é / VISÍVEL
    [("f", 27, 29), ("n", 30, 30, {"tam": 360}), ("f", 31, 31)],                   # Por volta dos / 25 / anos,
    [("f", 32, 36), ("f", 37, 40)],                                                # o corpo para de produzir / colágeno ...
    [("f", 41, 42), ("b", 43, 43, {"letras": True})],                              # É gradual, / SILENCIOSO
    [("f", 44, 48, {"aparece": 18.92}), ("f", 49, 53)],                            # ... receitinhas / que você vê na internet.
    [("f", 54, 57), ("h", 58, 58, {"tam": 160})],                                  # E por isso a / FRUSTRAÇÃO (P&B)
    # o único risco do vídeo
    [("f", 59, 60), ("b", 61, 61, {"risco": 25.20}), ("b", 62, 62, {"risco": 25.28}),
     ("b", 63, 64, {"risco": 25.36})],                                             # Não existe / CREME / TREINO / OU DIETA
    [("f", 65, 67)], [("f", 68, 71), ("f", 72, 74)], [("f", 75, 77)],
    [("f", 78, 80), ("f", 81, 82), ("h", 83, 83, {"tam": 205})],                   # O que existe / é o / ESTÍMULO (a cor)
    [("b", 84, 85), ("b", 86, 87)],                                                # O BIOESTIMULADOR / DE COLÁGENO
    [("f", 88, 92), ("f", 93, 94)],                                                # entra como um grande aliado / ...
    [("f", 95, 98), ("b", 99, 99), ("b", 100, 101)],                               # Ele devolve toda a / FIRMEZA / E SUST.
    [("f", 102, 105), ("f", 106, 109)],                                            # que você vem perdendo / ao longo dos anos.
]
linhas_todas = [l for b in BLOCOS for l in b]
assert linhas_todas[0][1] == 0 and linhas_todas[-1][2] == len(ws) - 1
assert all(b[1] == a[2] + 1 for a, b in zip(linhas_todas, linhas_todas[1:])), "os blocos têm que cobrir todas as palavras"

Y_TEXTO = 1200                       # a altura de todo texto (1ª versão: 1020; 2ª: 1110; 3ª: "desça mais um pouco")
# a 1200 o texto cai na blusa branca, no blazer e no iPad (tudo claro): a maiúscula ultrafina (Roboto 100) sumia ali,
# então na 3ª versão todas as maiúsculas são Roboto 300 (VISÍVEL, ANOS, SILENCIOSO, RECEITINHAS, CREME / TREINO / OU DIETA)


def palavra(i, caixa_alta):
    t = TEXTO.get(i, ws[i]["t"])
    return re.sub(r"[.,:;]+$", "", t).upper() if caixa_alta else t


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
        elif op.get("letras") or tipo == "h":
            texto = " ".join(palavra(i, True) for i in range(a, b + 1))
            conteudo = "".join(f'<span class="pal" id="{lid}c{c}">{ch}</span>' for c, ch in enumerate(texto))
        else:
            conteudo = " ".join(f'<span id="n{i}">{CONTA[i][0]}</span>' if i in CONTA else palavra(i, tipo != "f")
                                for i in range(a, b + 1) if palavra(i, tipo != "f"))
        if "risco" in op:
            conteudo = f'<span class="alvo" id="{lid}a">{conteudo}<i class="risco" id="{lid}r"></i></span>'
        if op.get("sublinha"):
            conteudo = f'<span class="alvo">{conteudo}<i class="sub" id="{lid}s"></i></span>'
        if op.get("indice"):
            conteudo = f'<span class="idx">{op["indice"]}</span>' + conteudo
        classe = f"r r{tipo}" + (" grande" if op.get("grande") else "") + (" com-idx" if op.get("indice") else "")
        # maiúscula com acento logo abaixo de outra maiúscula: um respiro para o acento não encostar
        if tipo in "mb" and j > 0 and bloco[j - 1][0] in "mb" and re.search("[ÁÉÍÓÚÂÊÔÃÕ]", conteudo):
            classe += " acento"
        estilo = f' style="font-size:{op["tam"]}px; line-height:0.86"' if op.get("tam") else ""
        linhas.append(f'<div class="{classe}" id="{lid}"{estilo}>{conteudo}</div>')
        if tipo == "f":
            js_l.append(f'tl.set("#{lid}", {{opacity:1}}, {n(t)});')
        elif op.get("palavras"):
            js_l.append(f'tl.set("#{lid}", {{opacity:1}}, {n(t)});')
            for i in range(a, b + 1):
                js_l.append(f'tl.fromTo("#{lid}p{i}", {{opacity:0}}, {{opacity:1, duration:0.12, ease:"none", immediateRender:false}}, {n(ws[i]["s"])});')
                # um clique por palavra (menos os artigos do meio, para o da palavra que pesa não cair por estar
                # perto demais; e a última, se tiver o traço); as perto de outro som caem
                if (i == a or len(palavra(i, True)) > 2) and (i < b or not op.get("sublinha")):
                    sons_texto.append((ws[i]["s"], "click-agudo", 0.6))
        elif op.get("letras"):
            # "gradual, silencioso": uma letra a cada 0,05 s, cada uma em 0,14 s, sem som nenhum
            js_l.append(f'tl.set("#{lid}", {{opacity:1}}, {n(t)});')
            for c in range(len(texto)):
                js_l.append(f'tl.fromTo("#{lid}c{c}", {{opacity:0}}, {{opacity:1, duration:0.14, ease:"none", immediateRender:false}}, {n(t + 0.05 * c)});')
        elif tipo == "h":
            # a palavra gigante: as letras aparecem depressa, uma a cada 0,03 s, e o whoosh grave chega no pico (0,2 s)
            js_l.append(f'tl.set("#{lid}", {{opacity:1}}, {n(t)});')
            for c in range(len(texto)):
                js_l.append(f'tl.fromTo("#{lid}c{c}", {{opacity:0}}, {{opacity:1, duration:0.2, ease:"none", immediateRender:false}}, {n(t + 0.03 * c)});')
            sons_texto.append((round(t - 0.205, 3), "whoosh-grave", 0.55))
        elif op.get("desfoca"):
            # "só não é visível": a palavra sai do desfoque em 0,5 s
            js_l.append(f'tl.fromTo("#{lid}", {{opacity:0, filter:"blur(14px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.5, ease:"power1.out", immediateRender:false}}, {n(t)});')
            sons_texto.append((t, "click-agudo", 0.7))
        else:
            js_l.append(f'tl.fromTo("#{lid}", {{opacity:0}}, {{opacity:1, duration:0.15, ease:"none", immediateRender:false}}, {n(t)});')
            if not op.get("sublinha"):
                sons_texto.append((t, "click-agudo", 0.7))
        if op.get("sublinha"):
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
    .rh {{ font-weight: 300; letter-spacing: -0.04em; }}
    .com-idx {{ position: relative; }}
    .idx {{ position: absolute; left: 0; right: 0; top: -52px; font-size: 38px; line-height: 1; font-weight: 300;
           letter-spacing: 0.3em; text-indent: 0.3em; }}
    .pal {{ opacity: 0; }}
    .acento {{ padding-top: 14px; }}
    .alvo {{ position: relative; display: inline-block; }}
    .risco {{ position: absolute; left: -3%; width: 106%; top: 50%; height: 3px; margin-top: -1px; background: #FFFFFF;
             transform: scaleX(0); transform-origin: 0 50%; }}
    .sub {{ position: absolute; left: 0; width: 100%; bottom: -12px; height: 3px; background: #FFFFFF;
           transform: scaleX(0); transform-origin: 0 50%; }}"""
(AQUI / "compositions").mkdir(exist_ok=True)
(AQUI / "compositions" / "legendas-bio.html").write_text(
    composicao("legendas-bio", css_l, "    " + "\n    ".join(html_l), js_l))

def w_(i):
    return ws[i]["s"]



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
        # o zoom in (corte seco): o pico do whoosh-rapido (0,144 s) no corte; o do "frustração" cai no P&B (fica só
        # o grave) e o da abertura é o primeiro quadro
        *[{"t": round(z[0] / FPS - 0.144, 3), "som": "whoosh-rapido", "vol": 0.45} for z in ZOOMS
          if z[0] not in (0, PB[0])],
        # um brilho no "sustentação" (o fecho da solução)
        {"t": w_(101), "som": "brilho", "vol": 0.6},
        # o som do cartão (whoosh, brilho, caneta, clique) no mesmo instante do vídeo dele; o volume_efeitos (0,5) e o
        # ajuste à voz dela entram como nos outros efeitos, então 2,0 deixa o cartão na mesma proporção que os outros
        {"t": MOTION_INI + 0.08 - 1 / FPS, "som": "motion-final", "vol": 2.0}]
# os cortes dela e as voltas ao plano aberto
for q in sorted((set(TAKES[1:-1]) | {z[1] for z in ZOOMS if z[1] < TAKES[-1]}) - {z[0] for z in ZOOMS}):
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

# 4ª versão: "Bossa Antigua" (Kevin MacLeod, CC BY 4.0) no lugar da "Airport Lounge" dos últimos três vídeos;
# abafada no P&B (preparar_musica.py)
TRILHA = {"src": "assets/musica/bossa-bio.mp3", "inicio_trilha": 0.0, "fade_in": 0.5, "fade_out": 2.0}
plano = {
    "video": "assets/video/base.mp4",
    "video_original": "assets/video/voz.wav",          # o som do original, amostra por amostra, mais silêncio no fim
    "video_tem_audio": True,
    "duracao": DUR,
    "cores": {"texto": "#FFFFFF", "destaque": "#FFFFFF", "destaque_escuro": "#FFFFFF", "brilho": False, "vazamento": "#FF7A2E"},
    "legendas": [],
    "fotos": [],
    "transicoes": [],
    "extras": [{"id": "legendas-bio", "src": "compositions/legendas-bio.html", "z": 7},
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
