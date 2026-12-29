"""Amostra "como eu faria" (07/12): o começo do "Preenchimento glúteo" (0–16,07 s, até "o glúteo é uma área extensa")
editado do meu jeito, depois da amostra dos sete estilos das referências ("crie uma amostra de como você faria").

Uso: python3 montar.py   (na pasta do projeto; lê ../preenchimento-gluteo). Depois: check, render e mixar.py.

A ideia: o vídeo é sobre quantidade (50 ml, 100 ml), então os números são as estrelas e o texto ilustra o sentido.
  - os closes da seringa que ela mesma gravou entram no meio da frase "é 50 ml é pouco" (dois cortes rápidos), em vez
    de imagem de banco; o "50 ml" aparece contando de 0 a 50 em cima da blusa escura dela, no alto do close;
  - no "e 100 ml é muito" o número conta até 100 e é maior que o 50 (o "muito" fica grande), no P&B do mito;
  - "preenchimento glúteo" e "porquê" sobem de uma máscara, palavra por palavra; "ÁREA EXTENSA" estica (as letras se
    afastam enquanto ela fala);
  - do que ela já aprovou: Poppins (fala branca fina itálica, o que pesa em bege #EED6A4), planos aberto e fechado,
    zoom com desfoque e chicote (sem luz), P&B no mito, só sons de edição; voz, música e cor dela intactas.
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
CARTAO = 45
TRECHO = 482                     # quadros 0–481 do vídeo dela (16,07 s), até a pausa depois de "extensa."
QUADROS = CARTAO + TRECHO
DUR = round(QUADROS / FPS, 4)
O = CARTAO / FPS                 # onde começa o trecho
W4, H4 = 2160, 3840
MODELO = SCRIPTS / "modelos" / "face_detection_yunet_2023mar.onnx"
V = AQUI / "assets" / "video"
# (quadro de saída, quadro de origem, plano): cada trecho vai até o seguinte
#   109 "glúteo, | a dúvida" fecha; 157–216 os closes da seringa dela (1671–1697 e 817–849) no "é 50 ml é pouco";
#   217 volta nela, fechada; 230 o corte dela para o take de perto; 245 P&B no "e 100 ml é muito"; 287 o close dela
#   da seringa; 304 abre em cor ("vamos entender o porquê"); 352 fecha ("Primeiro, ... área extensa")
MONTAGEM = [(0, 0, "aberto"), (109, 109, "fechado0"), (157, 1671, "close"), (184, 817, "close"), (217, 217, "fechado0"),
            (230, 230, "aberto"), (287, 287, "aberto"), (304, 304, "aberto"), (352, 352, "fechado3")]
PB = (245, 298)
BEGE = "#EED6A4"

ws = [w for s in json.loads((SRC / "transcricao.json").read_text()) for w in s["palavras"]]
trechos = trechos_de_fala(SRC / "assets" / "video" / "original.mov")
ant = -1.0
for w in ws:
    w["s"] = round(max(inicio_corrigido(w["s"], trechos), ant + 0.06), 3)
    ant = w["s"]
T = [O + w["s"] for w in ws]      # início de cada palavra, no tempo da amostra


def n(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def rosto(a, b):
    det = cv2.FaceDetectorYN.create(str(MODELO), "", (270, 480), 0.6)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SRC / "assets" / "video" / "video.mp4"), "-vf",
                        f"select='between(n\\,{a}\\,{b})*not(mod(n\\,6))',scale=270:480", "-vsync", "0", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    cs = []
    for q in np.frombuffer(r, np.uint8).reshape(-1, 480, 270, 3):
        _, fc = det.detect(np.ascontiguousarray(q[:, :, ::-1]))
        if fc is not None:
            x, y, w, h = max(fc, key=lambda z: z[2] * z[3])[:4]
            cs.append(((x + w / 2) / 270, (y + h / 2) / 480))
    return tuple(np.median(cs, axis=0))


def recorte(face, zoom=1.30, alvo=(0.50, 0.34)):
    cw, ch = round(W4 / zoom / 2) * 2, round(H4 / zoom / 2) * 2
    x = min(max(face[0] * W4 - alvo[0] * cw, 0), W4 - cw)
    y = min(max(face[1] * H4 - alvo[1] * ch, 0), H4 - ch)
    return f"crop={cw}:{ch}:{round(x / 2) * 2}:{round(y / 2) * 2},"


def montar_video():
    rec = {"aberto": "", "close": "", "fechado0": recorte(rosto(0, 229)), "fechado3": recorte(rosto(304, 591))}
    bordas = [s for s, _, _ in MONTAGEM] + [TRECHO]
    ramos = []
    for k, ((s, o, p), b) in enumerate(zip(MONTAGEM, bordas[1:])):
        ramos.append(f"[s{k}]trim=start_frame={o}:end_frame={o + b - s},setpts=PTS-STARTPTS,{rec[p]}"
                     f"scale=1080:1920:flags=lanczos,setsar=1[o{k}]")
    m = len(MONTAGEM)
    grafo = (f"[0:v]fps={FPS},split={m}" + "".join(f"[s{k}]" for k in range(m)) + ";" + ";".join(ramos) + ";"
             + "".join(f"[o{k}]" for k in range(m)) + f"concat=n={m}:v=1:a=0,format=yuv420p[c];"
             f"[c]split[c1][c2];[c2]hue=s=0,eq=contrast=1.06[p];[c1][p]overlay=enable='between(n,{PB[0]},{PB[1] - 1})',"
             f"format=yuv420p,tpad=start_mode=add:start={CARTAO}:color=black[v]")
    tmp = Path(tempfile.mkdtemp(prefix="claude-", dir=str(V)))
    video = tmp / "v.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "58", "-i", str(SRC / "assets" / "video" / "original.mov"),
                    "-filter_complex", grafo, "-map", "[v]", "-frames:v", str(QUADROS), "-c:v", "libx264", "-crf", "14",
                    "-preset", "medium", "-g", "30", "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
                    "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", str(video)], check=True)
    # a voz e a música dela, sem mudar nada, depois de 1,5 s de silêncio do cartão (40 ms de saída no fim do trecho)
    orig = pcm(SRC / "assets" / "video" / "original.mov")
    pedaco = orig[: round(TRECHO / FPS * TAXA)].copy()
    r = int(0.04 * TAXA)
    pedaco[-r:] *= np.linspace(1, 0, r)[:, None]
    voz = np.concatenate([np.zeros((round(CARTAO / FPS * TAXA), 2), np.float32), pedaco])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(TAXA), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le",
                    str(V / "voz.wav")], input=voz.astype(np.float32).tobytes(), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(V / "voz.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(V / "base.mp4")], check=True)
    video.unlink()
    tmp.rmdir()


# ── os textos ────────────────────────────────────────────────────────────────────────────────────────────────
SOMBRA = "0 1px 3px rgba(20, 12, 8, 0.45), 0 2px 16px rgba(20, 12, 8, 0.4)"
SOMBRA_BEGE = "0 1px 3px rgba(61, 44, 13, 0.55), 0 2px 18px rgba(61, 44, 13, 0.5)"
FINA = "font-style:italic; font-weight:300; font-size:48px; letter-spacing:-0.045em"
html, js, sons = [], [], []


def mostra(el, a, b):
    js.extend([f'tl.set("{el}", {{opacity:1}}, {n(a)});', f'tl.set("{el}", {{opacity:0}}, {n(b)});'])


def legenda(gid, texto, a, b, top=1340):
    html.append(f'<div class="bl" id="{gid}" style="top:{top}px; transform:translateY(-100%)"><div class="ln" style="{FINA}">'
                f'{texto}</div></div>')
    mostra(f"#{gid}", a, b)


def sobe(gid, palavras, tempos, estilo):
    """Palavras que sobem de uma máscara, cada uma quando ela fala."""
    spans = []
    for k, (p, t) in enumerate(zip(palavras, tempos)):
        spans.append(f'<span class="mk"><span class="up" id="{gid}w{k}" style="{estilo}">{p}</span></span>')
        js.append(f'tl.fromTo("#{gid}w{k}", {{yPercent:105, filter:"blur(6px)"}}, {{yPercent:0, filter:"blur(0px)", '
                  f'duration:0.42, ease:"expo.out", immediateRender:false}}, {n(t)});')
        js.append(f'tl.set("#{gid}w{k}", {{yPercent:105}}, {n(O)});')
    return " ".join(spans)


# cartão
html.append('<div class="cartao" id="c0"><div class="cn">Estilo 8</div><div class="ct">Como eu faria</div>'
            '<div class="cs">os closes dela no meio da frase, números que contam e a palavra que estica</div></div>')
mostra("#c0", 0, O)
js.append('tl.fromTo("#c0 .ct", {y:24, opacity:0}, {y:0, opacity:1, duration:0.35, ease:"power2.out"}, 0.05);')

# 1 "Quando o assunto é / preenchimento glúteo" (aberto): o tema sobe da máscara, em bege
GRANDE = f"font-weight:800; font-size:84px; letter-spacing:-0.045em; color:{BEGE}; text-shadow:{SOMBRA_BEGE}"
html.append(f'<div class="bl" id="a1" style="top:1340px; transform:translateY(-100%)">'
            f'<div class="ln" style="{FINA}">Quando o assunto é</div>'
            f'<div class="ln">{sobe("a1", ["preenchimento", "glúteo"], [T[4], T[5]], GRANDE)}</div></div>')
mostra("#a1", T[0], T[6])
# 2 "a dúvida mais comum é:" (fechado)
legenda("a2", "a dúvida mais comum é:", T[6], O + 157 / FPS)
# 3 "50 ml" contando, no alto dos closes (a blusa escura dela), e "é pouco?"
NUM = f"font-weight:800; letter-spacing:-0.05em; color:{BEGE}; text-shadow:{SOMBRA_BEGE}"
html.append(f'<div class="bl" id="a3" style="top:560px; transform:translateY(-50%)">'
            f'<div class="ln" style="{NUM}; font-size:210px; line-height:0.95"><span id="n50">0</span>'
            f'<span style="font-size:96px"> ml</span></div>'
            f'<div class="ln" id="a3b" style="{FINA}; font-size:58px">é pouco?</div></div>')
mostra("#a3", T[11], O + 217 / FPS)
js += [f'tl.fromTo("#n50", {{innerText:0}}, {{innerText:50, snap:{{innerText:1}}, duration:0.45, ease:"power2.out", '
       f'immediateRender:false}}, {n(T[11])});', f'tl.set("#n50", {{innerText:0}}, {n(O)});',
       f'tl.set("#a3b", {{opacity:0}}, {n(T[11])});', f'tl.set("#a3b", {{opacity:1}}, {n(T[13])});']
# 4 "e 100 ml é muito?" no P&B: o 100 conta e é maior que o 50
html.append(f'<div class="bl" id="a4" style="top:1180px; transform:translateY(-50%)">'
            f'<div class="ln" style="{FINA}">e</div>'
            f'<div class="ln" style="{NUM}; font-size:270px; line-height:0.92"><span id="n100">0</span>'
            f'<span style="font-size:110px"> ml</span></div>'
            f'<div class="ln" id="a4b" style="{FINA}; font-size:58px">é muito?</div></div>')
mostra("#a4", T[15], T[20])
js += [f'tl.fromTo("#n100", {{innerText:0}}, {{innerText:100, snap:{{innerText:1}}, duration:0.55, ease:"power2.out", '
       f'immediateRender:false}}, {n(T[16])});', f'tl.set("#n100", {{innerText:0}}, {n(O)});',
       f'tl.fromTo("#a4 .ln:nth-child(2)", {{scale:0.85}}, {{scale:1, duration:0.55, ease:"back.out(1.6)", '
       f'immediateRender:false}}, {n(T[16])});',
       f'tl.set("#a4b", {{opacity:0}}, {n(T[15])});', f'tl.set("#a4b", {{opacity:1}}, {n(T[18])});']
# 5 "vamos entender o / porquê"
html.append(f'<div class="bl" id="a5" style="top:1340px; transform:translateY(-100%)">'
            f'<div class="ln" style="{FINA}">vamos entender o</div>'
            f'<div class="ln">{sobe("a5", ["porquê"], [T[23]], GRANDE)}</div></div>')
mostra("#a5", T[20], T[24])
# 6 "Primeiro, é importante entender que o glúteo é uma / ÁREA EXTENSA" (fechado): a palavra estica
legenda("a6", "Primeiro,", T[24], T[25])
legenda("a7", "é importante entender", T[25], T[28])
legenda("a8", "que o glúteo é uma", T[28], T[33])
# cada letra num span, já no espaçamento final (0,16em); elas partem juntas (deslocadas para o meio) e se afastam:
# só transform (o letter-spacing animado trava quadro a quadro no render)
LETRAS = "ÁREA EXTENSA"
PASSO = 0.22 * 92                # o quanto cada letra anda, em px, por posição a partir do meio
meio = (len(LETRAS) - 1) / 2
spans_ext = "".join(f'<span class="lt" id="lt{k}">{c if c != " " else "&nbsp;"}</span>' for k, c in enumerate(LETRAS))
html.append(f'<div class="bl" id="a9" style="top:1330px; transform:translateY(-50%)">'
            f'<div class="ln" style="font-weight:800; font-size:92px; color:{BEGE}; text-shadow:{SOMBRA_BEGE}; '
            f'letter-spacing:0.16em">{spans_ext}</div></div>')
mostra("#a9", T[33], DUR - 0.03)
for k in range(len(LETRAS)):
    js.append(f'tl.fromTo("#lt{k}", {{x:{-(k - meio) * PASSO:.1f}}}, {{x:0, duration:0.75, ease:"power2.out", '
              f'immediateRender:false}}, {n(T[33] + 0.1)});')
    js.append(f'tl.set("#lt{k}", {{x:{-(k - meio) * PASSO:.1f}}}, {n(T[33])});')

# ── transições no vídeo (".cam"), sem luz ────────────────────────────────────────────────────────────────────
TRANSICOES = {109: "zoom", 157: "chicote", 184: "seco", 217: "chicote", 230: "seco", 245: "seco", 287: "seco",
              304: "zoom", 352: "zoom"}


def sai(tipo, t):
    if tipo == "zoom":
        return [f'tl.fromTo(".cam", {{scale:1, filter:"blur(0px)"}}, {{scale:1.15, filter:"blur(10px)", duration:0.14, '
                f'ease:"power2.in", immediateRender:false}}, {n(t - 0.14)});']
    if tipo == "chicote":
        return [f'tl.fromTo(".cam", {{x:0, scale:1, filter:"blur(0px)"}}, {{x:-90, scale:1.18, filter:"blur(16px)", '
                f'duration:0.12, ease:"power2.in", immediateRender:false}}, {n(t - 0.12)});']
    return []


def entra(tipo, t):
    if tipo == "zoom":
        return [f'tl.fromTo(".cam", {{scale:1.15, filter:"blur(10px)"}}, {{scale:1, filter:"blur(0px)", duration:0.34, '
                f'ease:"expo.out", immediateRender:false}}, {n(t)});']
    if tipo == "chicote":
        return [f'tl.fromTo(".cam", {{x:90, scale:1.18, filter:"blur(16px)"}}, {{x:0, scale:1, filter:"blur(0px)", '
                f'duration:0.3, ease:"power3.out", immediateRender:false}}, {n(t)});']
    return []


js_raiz = []
for q, tipo in TRANSICOES.items():
    js_raiz += sai(tipo, O + q / FPS) + entra(tipo, O + q / FPS)
SOM = {"zoom": ("whoosh-rapido", 0.55), "chicote": ("whoosh", 0.5)}
for q, tipo in TRANSICOES.items():
    if tipo in SOM:
        sons.append({"t": O + q / FPS - 0.06, "som": SOM[tipo][0], "vol": SOM[tipo][1]})
sons += [{"t": O + 184 / FPS, "som": "click-tecla", "vol": 0.5},              # o segundo close
         {"t": O + PB[0] / FPS, "som": "impacto", "vol": 0.6},                 # o P&B do mito
         {"t": T[11] + 0.45, "som": "click-agudo", "vol": 0.6},                # o 50 chega
         {"t": T[16] + 0.55, "som": "click-agudo", "vol": 0.6},                # o 100 chega
         {"t": T[4], "som": "pop", "vol": 0.45}, {"t": T[23], "som": "pop", "vol": 0.45},
         {"t": T[33] + 0.1, "som": "whoosh-rapido", "vol": 0.45}]              # a palavra estica

FONTES = "".join(
    f'\n    @font-face {{ font-family: "Poppins Ref"; font-weight: {p}; font-style: normal; src: url("assets/fonts/Poppins-{p}.ttf"); }}'
    for p in (400, 700, 800)) + """
    @font-face { font-family: "Poppins Ref"; font-weight: 300; font-style: italic; src: url("assets/fonts/Poppins-300i.ttf"); }"""
css = f"""    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    .cartao {{ position: absolute; inset: 0; opacity: 0; background: #000; display: flex; flex-direction: column;
              align-items: center; justify-content: center; color: #FFFFFF; font-family: "Poppins Ref"; text-align: center; }}
    .cn {{ font-weight: 400; font-size: 34px; letter-spacing: 0.3em; text-transform: uppercase; color: {BEGE}; }}
    .ct {{ font-weight: 700; font-size: 78px; letter-spacing: -0.03em; margin: 18px 40px 14px; line-height: 1.05; }}
    .cs {{ font-weight: 400; font-size: 34px; color: rgba(255,255,255,0.8); margin: 0 80px; }}
    .bl {{ position: absolute; left: 20px; width: 1040px; opacity: 0; text-align: center; color: #FFFFFF;
          font-family: "Poppins Ref"; text-shadow: {SOMBRA}; }}
    .ln {{ white-space: nowrap; line-height: 1.1; }}
    .mk {{ display: inline-block; overflow: hidden; vertical-align: bottom; padding: 0 4px 10px; margin-bottom: -10px; }}
    .up {{ display: inline-block; }}
    .lt {{ display: inline-block; }}"""
comp = f"""<template>
  <style>{FONTES}
{css}
  </style>
  <div id="root" data-composition-id="claude" data-width="1080" data-height="1920">
    {(chr(10) + "    ").join(html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: {n(DUR)} }}, 0);
    {(chr(10) + "    ").join(js)}
    window.__timelines["claude"] = tl;
  </script>
</template>
"""


def main():
    if "--so-plano" not in sys.argv:
        montar_video()
    (AQUI / "compositions" / "claude.html").write_text(comp)
    plano = {
        "video": "assets/video/base.mp4", "video_original": "assets/video/voz.wav", "video_tem_audio": True,
        "duracao": DUR,
        "cores": {"texto": "#FFFFFF", "destaque": "#FFFFFF", "destaque_escuro": "#FFFFFF", "brilho": False,
                  "vazamento": "#FF7A2E"},
        "legendas": [], "fotos": [], "transicoes": [],
        "extras": [{"id": "claude", "src": "compositions/claude.html", "z": 7}],
        "js_raiz": js_raiz,
        "sfx_extra": sorted(({**s_, "t": round(s_["t"], 3)} for s_ in sons), key=lambda s_: s_["t"]),
        "volume_efeitos": 0.5,
    }
    (AQUI / "plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1))
    subprocess.run(["python3", str(SCRIPTS / "gerar.py"), str(AQUI)], check=True)
    print(f"ok: {QUADROS} quadros ({DUR} s), {len(sons)} sons")


if __name__ == "__main__":
    main()
