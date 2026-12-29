"""Amostra de estilos para a Dra. Nádia escolher (07/12): o mesmo gancho do "Preenchimento glúteo" (0–11,7 s: "Quando
o assunto é preenchimento glúteo, a dúvida mais comum é 50 ml é pouco e 100 ml é muito. Vamos entender o porquê.")
editado em sete estilos, um depois do outro, cada um com um cartão de 1,5 s com o nome antes.

Uso: python3 montar.py   (na pasta do projeto; lê ../preenchimento-gluteo: o 4K original, a 1ª versão renderizada e a
     transcrição). Depois: hyperframes check / render e mixar.py, como nos outros.

Pedido (07/12): "refaça uma pequena amostra para eu poder escolher o que eu mais vou gostar; pode colocar todos os modelos
seguindo as referências que eu te mandei, mas também alguma coisa por conta própria, misturando um pouco de cada".
  1 Verão (o atual): o trecho da 1ª versão do Preenchimento, como foi entregue.
  2 Posso pesar o clima (Dra. de blazer branco): abertura fechada com o rosto à direita e o título à esquerda, legendas
    finas, maiúsculas, P&B no mito.
  3 Caso de paciente (blazer marrom): Poppins itálica fina, o que pesa em bege, a palavra grande com a fina em cima,
    planos alternando em corte seco, a frase forte entrando com borrão no P&B.
  4 Tamanhos misturados (referência do enxerto, "o resultado do / bumbum / da Virgínia?"): fina pequena, palavra enorme
    e o resto médio, no mesmo bloco.
  5 Palavra por palavra (referência da toxina): cada palavra aparece quando ela fala, as que pesam em bege.
  6 Bate-bola (Nina Secrets): a frase em duas linhas, o tema em negrito.
  7 Mistura: a tela dividida esfumada da Virgínia, com o close da bandeja que ela mesma gravou em cima, as palavras
    grandes em bege com a fina em cima (Caso), o zoom com desfoque (Verão) e o P&B no mito.
Regras de sempre: nada de cards ou selos, nada de cursiva na legenda, nada de luz, cor do vídeo e voz intactas, só sons
de edição.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

AQUI = Path(__file__).parent
SRC = AQUI.parent / "preenchimento-gluteo"
SCRIPTS = AQUI.parent.parent.parent / "reels-imobiliaria" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from mixar import TAXA, pcm  # noqa: E402
from sincronizar import inicio_corrigido, trechos_de_fala  # noqa: E402

FPS = 30
TRECHO = 351                     # quadros 0–350 do vídeo dela (11,7 s), até depois de "porquê."
CARTAO = 45                      # 1,5 s de cartão antes de cada estilo
BLOCO = CARTAO + TRECHO
ESTILOS = [
    ("Verão", "o atual: planos por frase, zoom e chicote, maiúsculas finas"),
    ("Posso pesar o clima", "título ao lado do rosto na abertura, legendas finas"),
    ("Caso de paciente", "Poppins itálica, o que pesa em bege"),
    ("Tamanhos misturados", "a referência do enxerto"),
    ("Palavra por palavra", "a referência da toxina"),
    ("Bate-bola", "a frase em duas linhas, o tema em negrito"),
    ("Mistura", "tela dividida com o close dela, bege, zoom e P&B"),
]
N = len(ESTILOS)
QUADROS = N * BLOCO
DUR = round(QUADROS / FPS, 4)
W4, H4 = 2160, 3840
PB = (246, 298)                  # "e 100 ml é muito" (8,19–9,93 s), nos quadros do trecho
MODELO = SCRIPTS / "modelos" / "face_detection_yunet_2023mar.onnx"
V = AQUI / "assets" / "video"

ws = [w for s in json.loads((SRC / "transcricao.json").read_text()) for w in s["palavras"]]
trechos = trechos_de_fala(SRC / "assets" / "video" / "original.mov")
ant = -1.0
for w in ws:
    w["s"] = round(max(inicio_corrigido(w["s"], trechos), ant + 0.06), 3)
    ant = w["s"]
T = [w["s"] for w in ws]          # início de cada palavra (s, no trecho)


def n(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def ini(k):
    """Início do trecho do estilo k (s, na amostra)."""
    return (k * BLOCO + CARTAO) / FPS


# ── o vídeo: cartões pretos e os trechos de cada estilo ──────────────────────────────────────────────────────
def rosto(a, b):
    """Rosto (centro x, y e largura, fração) nos quadros a–b do vídeo dela."""
    det = cv2.FaceDetectorYN.create(str(MODELO), "", (270, 480), 0.6)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SRC / "assets" / "video" / "video.mp4"), "-vf",
                        f"select='between(n\\,{a}\\,{b})*not(mod(n\\,6))',scale=270:480", "-vsync", "0", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    cs = []
    for q in np.frombuffer(r, np.uint8).reshape(-1, 480, 270, 3):
        _, fc = det.detect(np.ascontiguousarray(q[:, :, ::-1]))
        if fc is not None:
            x, y, w, h = max(fc, key=lambda z: z[2] * z[3])[:4]
            cs.append(((x + w / 2) / 270, (y + h / 2) / 480, w / 270))
    return tuple(np.median(cs, axis=0))


def janela(face, zoom, alvo):
    fx, fy = face[:2]
    cw, ch = round(W4 / zoom / 2) * 2, round(H4 / zoom / 2) * 2
    x = min(max(fx * W4 - alvo[0] * cw, 0), W4 - cw)
    y = min(max(fy * H4 - alvo[1] * ch, 0), H4 - ch)
    return f"crop={cw}:{ch}:{round(x / 2) * 2}:{round(y / 2) * 2},"


def trecho(segs, pb, saida):
    """segs: [(quadro inicial, filtro de recorte ou "")]; o trecho vai até o seguinte. pb: P&B (a, b) ou None."""
    bordas = [q for q, _ in segs] + [TRECHO]
    ramos = [f"[s{k}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,{rec}scale=1080:1920:flags=lanczos,setsar=1[o{k}]"
             for k, ((a, rec), b) in enumerate(zip(segs, bordas[1:]))]
    grafo = (f"[0:v]fps={FPS},split={len(segs)}" + "".join(f"[s{k}]" for k in range(len(segs))) + ";" + ";".join(ramos)
             + ";" + "".join(f"[o{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0,format=yuv420p[c]")
    if pb:
        grafo += f";[c]split[c1][c2];[c2]hue=s=0,eq=contrast=1.06[p];[c1][p]overlay=enable='between(n,{pb[0]},{pb[1] - 1})',format=yuv420p[v]"
    else:
        grafo += ";[c]null[v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "12", "-i", str(SRC / "assets" / "video" / "original.mov"),
                    "-filter_complex", grafo, "-map", "[v]", "-frames:v", str(TRECHO), "-c:v", "libx264", "-crf", "14",
                    "-preset", "medium", "-g", "30", "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
                    "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", str(saida)], check=True)


def montar_video():
    f0, f3 = rosto(0, 229), rosto(304, 350)
    fechado0 = janela(f0, 1.30, (0.50, 0.34))
    fechado3 = janela(f3, 1.30, (0.50, 0.34))
    # pesar: na abertura o rosto à direita (69% da largura, 31% da altura) com 28% da largura, como na referência
    abertura = janela(f0, 0.28 / f0[2], (0.69, 0.31))
    print(f"  rosto no take 0: {np.round(f0, 3)}; abertura do pesar com zoom {0.28 / f0[2]:.2f}x")
    tmp = Path(tempfile.mkdtemp(prefix="amostras-", dir=str(V)))
    planos = {
        1: ([(0, abertura), (109, "")], PB),                                        # abertura até "glúteo" (3,63 s)
        2: ([(0, ""), (109, fechado0), (157, ""), (230, "")], PB),                  # alterna em corte seco
        3: ([(0, ""), (157, fechado0), (230, "")], None),                           # fecha no "é 50 ml é pouco"
        4: ([(0, "")], None),
        5: ([(0, "")], PB),
        6: ([(0, ""), (304, fechado3)], PB),                                        # fecha no "vamos entender"
    }
    partes = []
    cartao = tmp / "cartao.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s=1080x1920:r={FPS}",
                    "-frames:v", str(CARTAO), "-c:v", "libx264", "-crf", "14", "-g", "30", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                    str(cartao)], check=True)
    for k in range(N):
        s = tmp / f"estilo{k}.mp4"
        if k == 0:   # o Verão: o trecho da 1ª versão como foi entregue
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC / "renders" / "preenchimento-v1.mp4"), "-an",
                            "-vf", "format=yuv420p", "-frames:v", str(TRECHO), "-c:v", "libx264", "-crf", "14", "-g", "30",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                            str(s)], check=True)
        else:
            trecho(*planos[k], s)
        partes += [cartao, s]
    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{p.name}'\n" for p in partes))
    # a voz: 1,5 s de silêncio no cartão e o som original do trecho (voz e música dela), só com 40 ms de saída no fim
    orig = pcm(SRC / "assets" / "video" / "original.mov")
    pedaco = orig[: round(TRECHO / FPS * TAXA)].copy()
    r = int(0.04 * TAXA)
    pedaco[-r:] *= np.linspace(1, 0, r)[:, None]
    voz = np.concatenate([np.concatenate([np.zeros((round(CARTAO / FPS * TAXA), 2), np.float32), pedaco]) for _ in range(N)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(TAXA), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le",
                    str(V / "voz.wav")], input=voz.astype(np.float32).tobytes(), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-i", str(V / "voz.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-g", "30",
                    "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-color_range", "tv", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(V / "base.mp4")],
                   check=True)
    for p in set(partes) | {lista}:
        p.unlink()
    tmp.rmdir()
    # o close da bandeja (o fim do vídeo dela, quadros 2245–2361) para o alto da tela dividida da mistura
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC / "assets" / "video" / "original.mov"), "-an", "-vf",
                    "fps=30,trim=start_frame=2245:end_frame=2362,setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,"
                    "crop=1080:880:0:760,setsar=1,format=yuv420p", "-c:v", "libx264", "-crf", "14", "-g", "15",
                    str(AQUI / "assets" / "broll" / "bandeja.mp4")], check=True)


# ── as legendas de cada estilo, numa composição só ──────────────────────────────────────────────────────────
BEGE = "#EED6A4"
SOMBRA = "0 1px 3px rgba(20, 12, 8, 0.4), 0 2px 16px rgba(20, 12, 8, 0.4)"
SOMBRA_BEGE = "0 1px 3px rgba(61, 44, 13, 0.55), 0 2px 16px rgba(61, 44, 13, 0.45)"
FONTES = "".join(
    f'\n    @font-face {{ font-family: "Roboto Ref"; font-weight: {p}; src: url("assets/fonts/Roboto-{p}.woff2") format("woff2"); }}'
    for p in (100, 300)) + "".join(
    f'\n    @font-face {{ font-family: "Poppins Ref"; font-weight: {p}; font-style: normal; src: url("assets/fonts/Poppins-{p}.ttf"); }}'
    for p in (400, 600, 700, 800)) + """
    @font-face { font-family: "Poppins Ref"; font-weight: 300; font-style: italic; src: url("assets/fonts/Poppins-300i.ttf"); }
    @font-face { font-family: "Poppins Ref"; font-weight: 800; font-style: italic; src: url("assets/fonts/Poppins-800i.woff2") format("woff2"); }
    @font-face { font-family: "Helvetica Ref"; font-weight: 700; src: url("assets/fonts/FreeSansBold.ttf"); }"""
html, js, sons = [], [], []


def mostra(el, a, b):
    js.extend([f'tl.set("{el}", {{opacity:1}}, {n(a)});', f'tl.set("{el}", {{opacity:0}}, {n(b)});'])


def bloco(bid, top, ancora, linhas, a, b, extra=""):
    """Um bloco de linhas: cada linha (html, quando entra (s ou None), estilo css). ancora: -50 meio, -100 embaixo."""
    corpo = ""
    for k, (h, t, css) in enumerate(linhas):
        lid = f"{bid}l{k}"
        corpo += f'<div class="ln" id="{lid}" style="{css}">{h}</div>'
        if t is not None and t > a + 0.05:
            js.extend([f'tl.set("#{lid}", {{opacity:0}}, {n(a)});', f'tl.set("#{lid}", {{opacity:1}}, {n(t)});'])
    html.append(f'<div class="bl" id="{bid}" style="top:{top}px; transform:translateY({ancora}%);{extra}">{corpo}</div>')
    mostra(f"#{bid}", a, b)


# cartões
for k, (nome, sub) in enumerate(ESTILOS):
    html.append(f'<div class="cartao" id="c{k}"><div class="cn">Estilo {k + 1}</div><div class="ct">{nome}</div>'
                f'<div class="cs">{sub}</div></div>')
    t0 = k * BLOCO / FPS
    mostra(f"#c{k}", t0, t0 + CARTAO / FPS)
    js.append(f'tl.fromTo("#c{k} .ct", {{y:24, opacity:0}}, {{y:0, opacity:1, duration:0.35, ease:"power2.out"}}, {n(t0 + 0.05)});')

FIM = TRECHO / FPS - 0.05            # cada legenda some antes do cartão seguinte
# 1 Verão: o trecho da 1ª versão já tem tudo; os sons dele vêm do plano do Preenchimento
plano_src = json.loads((SRC / "plano.json").read_text())
for s_ in plano_src["sfx_extra"]:
    if s_["t"] < FIM - 0.3:
        sons.append({**s_, "t": round(ini(0) + s_["t"], 3)})

# 2 Posso pesar o clima: o título ao lado do rosto enquanto ela diz "quando o assunto é preenchimento glúteo"
o = ini(1)
html.append(f'''<div id="tit"><div id="tit-l">
      <div class="tl" style="left:300px; top:905px; font-family:'Roboto Ref'; font-weight:100; font-size:76px; letter-spacing:-0.05em">PREENCHIMENTO</div>
      <div class="tl" style="left:300px; top:978px; font-family:'Helvetica Ref'; font-weight:700; font-size:104px; letter-spacing:-0.025em">GLÚTEO</div>
    </div><div id="tit-n">
      <div class="dr" style="left:300px; top:1110px"><span style="font-family:'Roboto Ref'; font-weight:300">DRA.</span> NÁDIA RESENDE</div>
    </div></div>''')
js += [f'tl.set("#tit", {{opacity:1}}, {n(o + 0.5)});', f'tl.set("#tit", {{opacity:0}}, {n(o + 109 / FPS)});',
       f'tl.fromTo("#tit-l", {{y:-400}}, {{y:0, duration:0.5, ease:"power1.out"}}, {n(o + 0.5)});',
       f'tl.fromTo("#tit-l", {{opacity:0}}, {{opacity:1, duration:0.47, ease:"sine.out"}}, {n(o + 0.5)});',
       f'tl.fromTo("#tit-n", {{y:45}}, {{y:0, duration:0.18, ease:"power1.out"}}, {n(o + 0.55)});',
       f'tl.fromTo("#tit-n", {{opacity:0}}, {{opacity:1, duration:0.1, ease:"none"}}, {n(o + 0.55)});']
FINA_R = "font-family:'Roboto Ref'; font-weight:300; font-size:59px; letter-spacing:-0.055em"
MAI_R = "font-family:'Roboto Ref'; font-weight:100; font-size:98px; line-height:0.92; letter-spacing:-0.052em"
bloco("p1", 1159, -50, [("a dúvida mais comum", None, FINA_R)], o + T[6], o + T[10])
bloco("p2", 1107, -50, [("É 50 ML", None, MAI_R), ("É POUCO", None, MAI_R)], o + T[10], o + T[15])
bloco("p3", 1107, -50, [("E 100 ML", None, MAI_R), ("É MUITO", None, MAI_R)], o + T[15], o + T[20])
bloco("p4", 1159, -50, [("Vamos entender", None, FINA_R)], o + T[20], o + T[22])
bloco("p5", 1159, -50, [("o porquê.", None, FINA_R)], o + T[22], o + FIM)
js.append(f'tl.fromTo("#p2", {{y:-170}}, {{y:0, duration:0.38, ease:"power1.out"}}, {n(o + T[10])});')
sons += [{"t": o + 0.5, "som": "whoosh-rapido", "vol": 0.5}, {"t": o + 109 / FPS, "som": "whoosh", "vol": 0.4},
         {"t": o + T[10], "som": "whoosh-rapido", "vol": 0.5}, {"t": o + PB[0] / FPS, "som": "impacto", "vol": 0.6}]

# 3 Caso de paciente: Poppins itálica fina, o que pesa em bege, a palavra grande com a fina pequena em cima
o = ini(2)
F_C = "font-style:italic; font-weight:300; font-size:45px; letter-spacing:-0.045em"
NEG = f'font-weight:800; letter-spacing:-0.04em; color:{BEGE}; text-shadow:{SOMBRA_BEGE}'
GRANDE = f"font-style:normal; font-weight:800; font-size:78px; line-height:0.98; letter-spacing:-0.05em; color:{BEGE}; text-shadow:{SOMBRA_BEGE}"
FORTE = f"font-style:italic; font-weight:800; font-size:58px; letter-spacing:-0.04em; color:{BEGE}; text-shadow:{SOMBRA_BEGE}"
bloco("k1", 1400, -100, [("Quando o assunto é", None, F_C), ("preenchimento glúteo", o + T[4], GRANDE)], o + T[0], o + T[6])
bloco("k2", 1400, -100, [("a dúvida mais comum é", None, F_C)], o + T[6], o + T[11])
bloco("k3", 1400, -100, [(f'<span style="{NEG}">50 ml</span> é pouco', None, F_C)], o + T[11], o + T[15])
bloco("k4", 1400, -100, [("e 100 ml é muito", None, FORTE)], o + T[15], o + T[20])
bloco("k5", 1400, -100, [(f'vamos entender o <span style="{NEG}">porquê</span>', None, F_C)], o + T[20], o + FIM)
js.append(f'tl.fromTo("#k4l0", {{x:-40, filter:"blur(10px)"}}, {{x:0, filter:"blur(0px)", duration:0.2, ease:"power2.out"}}, {n(o + T[15])});')
sons += [{"t": o + T[4], "som": "click-agudo", "vol": 0.6}, {"t": o + 109 / FPS, "som": "whoosh-rapido", "vol": 0.4},
         {"t": o + 157 / FPS, "som": "whoosh-rapido", "vol": 0.4}, {"t": o + T[11], "som": "click-agudo", "vol": 0.6},
         {"t": o + PB[0] / FPS, "som": "impacto", "vol": 0.6}, {"t": o + T[23], "som": "click-agudo", "vol": 0.5}]

# 4 Tamanhos misturados: fina pequena, palavra enorme, o resto médio (referência do enxerto)
o = ini(3)
PEQ = "font-weight:600; font-size:44px; letter-spacing:-0.03em"
MED = "font-weight:700; font-size:66px; line-height:1.0; letter-spacing:-0.04em"
ENORME = "font-weight:800; font-size:{}px; line-height:0.95; letter-spacing:-0.045em"
bloco("t1", 1230, -50, [("quando o assunto é", None, PEQ), ("PREENCHIMENTO", o + T[4], ENORME.format(122)),
                        ("glúteo,", o + T[5], MED)], o + T[0], o + T[6])
bloco("t2", 1230, -50, [("a dúvida mais comum é", None, PEQ), ("50 ML", o + T[11], ENORME.format(190)),
                        ("é pouco?", o + T[13], MED)], o + T[6], o + T[15])
bloco("t3", 1230, -50, [("e", None, PEQ), ("100 ML", o + T[16], ENORME.format(190)), ("é muito?", o + T[18], MED)],
      o + T[15], o + T[20])
bloco("t4", 1230, -50, [("vamos entender", None, PEQ), ("O PORQUÊ", o + T[22], ENORME.format(130))], o + T[20], o + FIM)
js += [f'tl.fromTo(".cam", {{scale:1.06}}, {{scale:1, duration:0.45, ease:"expo.out", immediateRender:false}}, {n(o + T[q])});'
       for q in (11, 16)]
sons += [{"t": o + T[q], "som": "pop", "vol": 0.5} for q in (4, 11, 16, 22)] + \
        [{"t": o + 157 / FPS, "som": "whoosh-rapido", "vol": 0.4}]

# 5 Palavra por palavra: cada palavra aparece quando ela fala; as que pesam em bege, maiores (referência da toxina)
o = ini(4)
FRASES = [(0, 5, 0, 6), (6, 14, 6, 15), (15, 19, 15, 20), (20, 23, 20, None)]
DESTAQUE = {4, 5, 11, 12, 16, 17, 23}
TXT5 = {16: "100", 17: "ml", 19: "muito", 23: "porquê", 20: "vamos"}
for fi, (a, b, ta, tb) in enumerate(FRASES):
    spans = []
    for i in range(a, b + 1):
        txt = TXT5.get(i, ws[i]["t"].rstrip("."))
        st = f'font-weight:800; font-size:66px; color:{BEGE}; text-shadow:{SOMBRA_BEGE}' if i in DESTAQUE else ""
        spans.append(f'<span class="pw" id="w5_{i}" style="{st}">{txt}</span>')
        js.append(f'tl.fromTo("#w5_{i}", {{opacity:0, y:14}}, {{opacity:1, y:0, duration:0.12, ease:"power2.out"}}, {n(o + T[i])});')
    html.append(f'<div class="bl pp" id="f5_{fi}" style="top:1250px; transform:translateY(-50%)">{" ".join(spans)}</div>')
    mostra(f"#f5_{fi}", o + T[ta], o + (T[tb] if tb is not None else FIM))
sons += [{"t": o + T[q], "som": "click-tecla", "vol": 0.5} for q in (4, 11, 16, 23)]

# 6 Bate-bola: a frase em duas linhas, o tema em negrito (o texto da Nina Secrets)
o = ini(5)
REG = "font-weight:400; font-size:46px; letter-spacing:-0.02em"
B6 = "font-weight:700"
bloco("b1", 1300, -50, [("Quando o assunto é", None, REG), (f'<span style="{B6}">preenchimento glúteo</span>', o + T[4], REG)],
      o + T[0], o + T[6])
bloco("b2", 1300, -50, [("a dúvida mais comum é:", None, REG),
                        (f'<span style="{B6}">50 ml é pouco e 100 ml é muito?</span>', o + T[11], REG)], o + T[6], o + T[20])
bloco("b3", 1300, -50, [(f'<span style="{B6}">Vamos entender</span> o porquê.', None, REG)], o + T[20], o + FIM)
sons += [{"t": o + T[0], "som": "whoosh-rapido", "vol": 0.4}, {"t": o + T[6], "som": "whoosh-rapido", "vol": 0.4},
         {"t": o + PB[0] / FPS, "som": "impacto", "vol": 0.6}, {"t": o + T[20], "som": "whoosh-rapido", "vol": 0.4}]

# 7 Mistura: tela dividida esfumada com o close da bandeja dela no alto (3,73–7,53 s), bege com a fina em cima,
# zoom com desfoque no "vamos entender" e P&B no mito
o = ini(6)
SPLIT = (112, 226)
DESCE, CORTE, PRE = 360, 880, 3
html.append(f'<div class="painel" id="p7"><video id="v7" class="clip" src="assets/broll/bandeja.mp4" '
            f'data-start="{n(o + (SPLIT[0] - PRE) / FPS)}" data-duration="{n((SPLIT[1] - SPLIT[0] + PRE) / FPS)}" '
            f'data-media-start="0" muted playsinline></video></div>')
mostra("#p7", o + SPLIT[0] / FPS - 0.005, o + SPLIT[1] / FPS - 0.005)
js.append(f'tl.fromTo("#p7", {{x:90, scale:1.18, filter:"blur(16px)"}}, {{x:0, scale:1, filter:"blur(0px)", duration:0.3, '
          f'ease:"power3.out", immediateRender:false}}, {n(o + SPLIT[0] / FPS)});')
js.append(f'tl.fromTo("#p7", {{x:0, scale:1, filter:"blur(0px)"}}, {{x:-90, scale:1.18, filter:"blur(16px)", duration:0.12, '
          f'ease:"power2.in", immediateRender:false}}, {n(o + SPLIT[1] / FPS - 0.12)});')
bloco("m1", 1400, -100, [("Quando o assunto é", None, F_C), ("preenchimento glúteo", o + T[4], GRANDE)], o + T[0], o + T[6])
bloco("m2", 1520, -100, [("a dúvida mais comum é", None, F_C)], o + T[6], o + T[11])
bloco("m3", 1520, -100, [("50 ml", None, GRANDE), ("é pouco?", o + T[13], F_C)], o + T[11], o + SPLIT[1] / FPS)
bloco("m4", 1400, -100, [("e", None, F_C), ("100 ml", o + T[16], GRANDE), ("é muito?", o + T[18], F_C)], o + T[15], o + T[20])
bloco("m5", 1400, -100, [("vamos entender o", None, F_C), ("porquê", o + T[23], GRANDE)], o + T[20], o + FIM)
sons += [{"t": o + SPLIT[0] / FPS - 0.06, "som": "whoosh", "vol": 0.5}, {"t": o + T[4], "som": "click-agudo", "vol": 0.6},
         {"t": o + T[11], "som": "click-agudo", "vol": 0.6}, {"t": o + SPLIT[1] / FPS - 0.06, "som": "whoosh", "vol": 0.5},
         {"t": o + PB[0] / FPS, "som": "impacto", "vol": 0.6}, {"t": o + 304 / FPS - 0.06, "som": "whoosh-rapido", "vol": 0.55},
         {"t": o + T[23], "som": "click-agudo", "vol": 0.5}]
# no vídeo (".cam"): a descida da tela dividida e o zoom com desfoque do "vamos entender"
js_raiz = [f'tl.set(".cam", {{y:{DESCE}}}, {n(o + SPLIT[0] / FPS - 0.005)});',
           f'tl.set(".cam", {{y:0}}, {n(o + SPLIT[1] / FPS - 0.005)});',
           f'tl.fromTo(".cam", {{x:90, scale:1.18, filter:"blur(16px)"}}, {{x:0, scale:1, filter:"blur(0px)", duration:0.3, ease:"power3.out", immediateRender:false}}, {n(o + SPLIT[0] / FPS)});',
           f'tl.fromTo(".cam", {{x:0, scale:1, filter:"blur(0px)"}}, {{x:-90, scale:1.18, filter:"blur(16px)", duration:0.12, ease:"power2.in", immediateRender:false}}, {n(o + SPLIT[1] / FPS - 0.12)});',
           f'tl.fromTo(".cam", {{x:90, scale:1.18, filter:"blur(16px)"}}, {{x:0, scale:1, filter:"blur(0px)", duration:0.3, ease:"power3.out", immediateRender:false}}, {n(o + SPLIT[1] / FPS)});',
           f'tl.fromTo(".cam", {{scale:1, filter:"blur(0px)"}}, {{scale:1.15, filter:"blur(10px)", duration:0.14, ease:"power2.in", immediateRender:false}}, {n(o + 304 / FPS - 0.14)});',
           f'tl.fromTo(".cam", {{scale:1.15, filter:"blur(10px)"}}, {{scale:1, filter:"blur(0px)", duration:0.34, ease:"expo.out", immediateRender:false}}, {n(o + 304 / FPS)});']
# o zoom de 4 está no js da composição (".cam" não existe lá): passa para a raiz
js_raiz += [l for l in js if '".cam"' in l]
js = [l for l in js if '".cam"' not in l]

css = f"""    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    .cartao {{ position: absolute; inset: 0; opacity: 0; background: #000; display: flex; flex-direction: column;
              align-items: center; justify-content: center; color: #FFFFFF; font-family: "Poppins Ref"; text-align: center; }}
    .cn {{ font-weight: 400; font-size: 34px; letter-spacing: 0.3em; text-transform: uppercase; color: {BEGE}; }}
    .ct {{ font-weight: 700; font-size: 78px; letter-spacing: -0.03em; margin: 18px 40px 14px; line-height: 1.05; }}
    .cs {{ font-weight: 400; font-size: 34px; letter-spacing: -0.01em; color: rgba(255,255,255,0.8); margin: 0 80px; }}
    .bl {{ position: absolute; left: 40px; width: 1000px; opacity: 0; text-align: center; color: #FFFFFF;
          font-family: "Poppins Ref"; text-shadow: {SOMBRA}; }}
    .ln {{ white-space: nowrap; line-height: 1.08; }}
    .pp {{ white-space: normal; font-weight: 700; font-size: 54px; line-height: 1.15; letter-spacing: -0.03em; padding: 0 60px; }}
    .pw {{ display: inline-block; }}
    #p2 .ln, #p3 .ln, #p2, #p3, #p1, #p4, #p5 {{ text-shadow: none; }}
    #tit {{ position: absolute; inset: 0; opacity: 0; color: #FFFFFF; white-space: nowrap; }}
    #tit-l, #tit-n {{ position: absolute; inset: 0; opacity: 0; }}
    .tl {{ position: absolute; transform: translateX(-50%); line-height: 1; }}
    .dr {{ position: absolute; transform: translateX(-50%); font-family: "Helvetica Ref"; font-weight: 700; font-size: 35.5px;
          letter-spacing: -0.02em; line-height: 1; }}
    .painel {{ position: absolute; left: 0; top: 0; width: 1080px; height: {CORTE}px; overflow: hidden; opacity: 0;
              transform-origin: 50% 50%;
              -webkit-mask-image: linear-gradient(to bottom, #000 65%, transparent 100%);
              mask-image: linear-gradient(to bottom, #000 65%, transparent 100%); }}
    .painel video {{ position: absolute; left: 0; top: 0; width: 1080px; height: {CORTE}px; object-fit: cover; }}"""
comp = f"""<template>
  <style>{FONTES}
{css}
  </style>
  <div id="root" data-composition-id="amostras" data-width="1080" data-height="1920">
    {(chr(10) + "    ").join(html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: {n(DUR)} }}, 0);
    {(chr(10) + "    ").join(js)}
    window.__timelines["amostras"] = tl;
  </script>
</template>
"""


def main():
    if "--so-plano" not in sys.argv:
        montar_video()
    (AQUI / "compositions" / "amostras.html").write_text(comp)
    plano = {
        "video": "assets/video/base.mp4",
        "video_original": "assets/video/voz.wav",
        "video_tem_audio": True,
        "duracao": DUR,
        "cores": {"texto": "#FFFFFF", "destaque": "#FFFFFF", "destaque_escuro": "#FFFFFF", "brilho": False,
                  "vazamento": "#FF7A2E"},
        "legendas": [], "fotos": [], "transicoes": [],
        "extras": [{"id": "amostras", "src": "compositions/amostras.html", "z": 7}],
        "js_raiz": js_raiz,
        "sfx_extra": sorted(({**s_, "t": round(s_["t"], 3)} for s_ in sons), key=lambda s_: s_["t"]),
        "volume_efeitos": 0.5,
    }
    (AQUI / "plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1))
    subprocess.run(["python3", str(SCRIPTS / "gerar.py"), str(AQUI)], check=True)
    print(f"ok: {N} estilos, {QUADROS} quadros ({DUR} s), {len(sons)} sons")


if __name__ == "__main__":
    main()
