"""Vídeo-base do "Preenchimento glúteo" (Dra. Nádia, 07/12), no estilo do "Verão" (6ª versão), que o Caique escolheu.

Uso: python3 montar_video.py   (na pasta do projeto; lê o 4K de assets/video/original.mov)
Escreve assets/video/base.mp4 (2362 quadros, o som do original junto: o HyperFrames pede som no vídeo).

O vídeo já chegou montado por ela, com música e vários ângulos: frontal (a maior parte), de lado, de perto e closes
da seringa e da bandeja (o último, de 74,83 s até o fim, fica para a assinatura). Medido: os takes frontais têm a
mesma luz e o mesmo tom (parede e mármore com menos de 5 de diferença), então nada de cor muda aqui.
Do "Verão": dentro dos takes frontais, planos aberto e fechado alternando por frase (recorte fixo de 1,3x do 4K,
rosto no meio), cada corte numa pausa medida na voz, e o P&B só em "100 ml é muito", fechado no rosto. Os takes de
outros ângulos e os closes ficam como ela mandou.
"""
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np

AQUI = Path(__file__).parent
V = AQUI / "assets" / "video"
FPS = 30
QUADROS = 2362
# trocas de ângulo do vídeo dela (analisar.py, quadro a quadro)
TAKES = [0, 230, 287, 304, 592, 667, 817, 850, 1048, 1115, 1304, 1351, 1671, 1698, 1731, 2245, QUADROS]
FRONTAIS = {0, 3, 5, 7, 9, 11, 14}   # os takes de frente, os únicos que ganham recorte
# (quadro inicial, plano); o trecho vai até o início do seguinte. Cortes dentro dos takes, nas pausas da voz:
# 157 "mais comum | é 50 ml é pouco", 352 "o porquê. | Primeiro", 482 "área extensa. | Por isso", 767 "indicada |
# sempre depende de vários fatores", 937 "já tem, | as regiões", 997 "tratar, | a proporção", 1178 "pensar que |
# 100 ml é muito" (P&B), 1232 "muito, | lembre-se", 1425 "referência, | uma prótese", 1605 "mama. | E o que está
# nessa bandeja", 1770 "glúteo todo. | Por isso, não existe", 1917 "pacientes. | O importante", 2026 "produto, |
# é indicar", 2160 "segurança. | E tudo isso"
SEGMENTOS = [(0, "aberto"), (157, "fechado"), (230, "aberto"), (287, "aberto"), (304, "aberto"), (352, "fechado"),
             (482, "aberto"), (592, "aberto"), (667, "aberto"), (767, "fechado"), (817, "aberto"), (850, "aberto"),
             (937, "fechado"), (997, "aberto"), (1048, "aberto"), (1115, "aberto"), (1178, "fechado"),
             (1232, "aberto"), (1304, "aberto"), (1351, "aberto"), (1425, "fechado"), (1605, "aberto"),
             (1671, "aberto"), (1698, "aberto"), (1731, "aberto"), (1770, "fechado"), (1917, "aberto"),
             (2026, "fechado"), (2160, "aberto"), (2245, "aberto")]
PB = (1178, 1232)                    # "100 ml é muito,"
FILTRO_PB = "hue=s=0,eq=contrast=1.06"
ZOOM = 1.30
ROSTO_ALVO = (0.50, 0.34)            # onde fica o rosto no plano fechado (fração da largura e da altura)
W4, H4 = 2160, 3840
MODELO = AQUI.parent.parent.parent / "reels-imobiliaria" / "scripts" / "modelos" / "face_detection_yunet_2023mar.onnx"


def quadros(arq):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


def amostras(passo=5, w=270, h=480):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(V / "video.mp4"), "-vf",
                        f"select='not(mod(n\\,{passo}))',scale={w}:{h}", "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-"], capture_output=True, check=True).stdout
    f = np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)
    return f, np.arange(len(f)) * passo


def rostos(f, idx):
    det = cv2.FaceDetectorYN.create(str(MODELO), "", (f.shape[2], f.shape[1]), 0.6)
    por_take = {}
    for k, (a, b) in enumerate(zip(TAKES, TAKES[1:])):
        if k not in FRONTAIS:
            continue
        cs = []
        for q in f[(idx >= a) & (idx < b)][::3]:
            _, fc = det.detect(np.ascontiguousarray(q[:, :, ::-1]))
            if fc is not None:
                x, y, ww, hh = max(fc, key=lambda z: z[2] * z[3])[:4]
                cs.append(((x + ww / 2) / f.shape[2], (y + hh / 2) / f.shape[1]))
        por_take[k] = tuple(np.median(cs, axis=0)) if cs else (0.5, 0.3)
    return por_take


def recorte(fx, fy):
    cw, ch = round(W4 / ZOOM / 2) * 2, round(H4 / ZOOM / 2) * 2
    x = min(max(fx * W4 - ROSTO_ALVO[0] * cw, 0), W4 - cw)
    y = min(max(fy * H4 - ROSTO_ALVO[1] * ch, 0), H4 - ch)
    return cw, ch, round(x / 2) * 2, round(y / 2) * 2


def main():
    f, idx = amostras()
    caras = rostos(f, idx)
    tmp = Path(tempfile.mkdtemp(prefix="preench-trechos-", dir=str(V)))
    inicios = [q for q, _ in SEGMENTOS] + [QUADROS]
    ramos, saidas = [], []
    for k, ((a, plano), b) in enumerate(zip(SEGMENTOS, inicios[1:])):
        t = max(i for i, q in enumerate(TAKES[:-1]) if q <= a)
        assert b <= TAKES[t + 1], f"o trecho {a}–{b} atravessa a troca de ângulo em {TAKES[t + 1]}"
        cadeia = f"trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS"
        desc = "aberto (como veio)"
        if plano == "fechado":
            assert t in FRONTAIS, f"o trecho {a} não é de um take frontal"
            cw, ch, x, y = recorte(*caras[t])
            cadeia += f",crop={cw}:{ch}:{x}:{y}"
            desc = f"fechado {ZOOM}x, rosto {np.round(caras[t], 2)}"
        cadeia += ",scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p"
        ramos.append(f"[s{k}]{cadeia}[o{k}]")
        saidas.append(tmp / f"trecho{k:02d}.mp4")
        print(f"  trecho {k:2d} ({a / FPS:5.2f}–{b / FPS:5.2f} s, take {t:2d}): {desc}")
    n = len(ramos)
    grafo = f"[0:v]fps={FPS},split={n}" + "".join(f"[s{k}]" for k in range(n)) + ";" + ";".join(ramos)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(V / "original.mov"), "-filter_complex", grafo]
    for k, s in enumerate(saidas):
        cmd += ["-map", f"[o{k}]", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-g", "30", "-pix_fmt", "yuv420p",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", str(s)]
    subprocess.run(cmd, check=True)
    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{s.name}'\n" for s in saidas))
    juntos = tmp / "juntos.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(juntos)],
                   check=True)
    if quadros(juntos) != QUADROS:
        raise SystemExit(f"os trechos juntos deram {quadros(juntos)} quadros, esperava {QUADROS}")
    a, b = PB
    vf = f"split[c][p];[p]{FILTRO_PB}[pb];[c][pb]overlay=enable='between(n,{a},{b - 1})',format=yuv420p"
    saida = V / "base.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(juntos), "-i", str(V / "original.mov"),
                    "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "14",
                    "-preset", "slow", "-g", "30", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-colorspace", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "256k",
                    "-t", f"{QUADROS / FPS:.4f}", "-movflags", "+faststart", str(saida)], check=True)
    for s in saidas + [lista, juntos]:
        s.unlink()
    tmp.rmdir()
    nq = quadros(saida)
    if nq != QUADROS:
        raise SystemExit(f"o vídeo saiu com {nq} quadros, esperava {QUADROS}")
    print(f"ok: {saida} ({nq} quadros; P&B nos quadros {a}–{b - 1})")


if __name__ == "__main__":
    main()
