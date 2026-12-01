"""Vídeo-base do "Verão" (2ª versão): takes com a mesma luz e o mesmo tom, planos aberto e fechado alternando em corte
seco, o trecho de drama em preto e branco, sem o quadro preto do meio, sem a tela do CapCut no fim e com o último
quadro parado por CAUDA quadros para a assinatura.

Uso: python3 montar_video.py   (na pasta do projeto; lê o 4K de assets/video/original.mov)
Escreve assets/video/base.mp4 com QUADROS + CAUDA quadros e o som do original junto (o HyperFrames pede som no vídeo)
e assets/video/voz.wav: o som do original amostra por amostra até o fim da fala, mais silêncio (a mixagem lê a voz
dali, depois do reduzir_ruido.py).

2ª versão, 27/11: "não gostei do zoom no começo, ficou muito parecido com o pesar o clima, a ideia desse não é
isso"; "você mexeu na luz, não é para mexer na luz; todos os takes têm que ficar bem uniformes"; "tudo que você vê
em outras referências que for ficar interessante, pode colocar". Então:
  - sem zoom na abertura e sem luz quente nas trocas (na 1ª o recorte fechado escureceu a abertura em 19 de brilho e
    as luzes quentes clareavam até +43);
  - takes iguais: o vídeo dela já veio com takes de tom diferente (o balanço de branco do celular mudou): medidos na
    cortina branca e no quadro da parede, que não mudam entre takes, os de 17,9–35,6 s e 51,5–65,4 s são neutros
    (cortina R≈G≈B) e os de 0–17,9 s e 35,6–51,5 s, amarelados (o azul até 20 abaixo). Cada take ganha um ganho por
    canal (média das duas regiões) que leva o fundo ao tom dos neutros; os neutros ficam como vieram;
  - planos aberto e fechado alternando em corte seco a cada troca de take (a referência da moça de blazer marrom, a
    mesma do Caso de paciente): o primeiro aberto, como veio; o fechado é um recorte fixo do 4K (1,3x, sem perder
    nitidez), com o rosto no meio. A troca de plano ainda esconde o salto entre os takes;
  - P&B em "ou um dia de piscina acaba virando motivo de preocupação." (29,00 s até o corte do take em 31,90 s),
    entrando seco, como na referência, e saindo no corte para o take seguinte, já em cor;
  - em 22,77 s o vídeo dela tem um quadro todo preto (o corte do CapCut): vira uma cópia do quadro anterior.

3ª versão, 27/11: "ficou uma edição normal; pega algumas coisas das referências, eu queria uma edição diferenciada";
"o preto e branco pode ser só no 'acaba virando motivo de preocupação'"; "pode acrescentar os efeitos sonoros, as
transições". Aqui, no vídeo-base:
  - os planos trocam por frase, não só a cada take (SEGMENTOS): na lista "separa o biquíni, / experimenta, / olha
    no espelho / e troca por outro" um corte a cada item, aberto e fechado (o zoom in, zoom out da referência de
    blazer marrom); o "acaba virando motivo de preocupação" fecha no rosto, junto com o P&B; "que essas inseguranças
    ocupem o espaço" e "agende a sua avaliação" também fecham. Cada corte cai numa pausa entre palavras (medida na
    voz) e nunca atravessa um take, então cada trecho leva o ganho de cor do seu take;
  - P&B só de "acaba" (30,17 s) até o corte do take (31,90 s).
As transições de movimento e a tela dividida com os vídeos de verão ficam no montar_plano.py (GSAP), por cima disto.

Versão sem imagens (28/11: "faça sem essas imagens, vou mandar os dois para ela ver qual quer; mesmo assim, dê uma
diferencializada"): VARIANTE=sem-imagens python3 montar_video.py. Onde ficavam os vídeos de verão, mais um corte de
plano: "um dia de praia" fechado | "ou um dia de piscina" aberto | "acaba virando motivo de preocupação" fechado em P&B.

6ª versão (01/12: "mantenha o primeiro take com as imagens, o segundo da moça também; só tire o drone passando por
cima da praia e a piscina, no 'deveria ser simples como aproveitar um dia de praia ou um dia de piscina'"): é o padrão
(VARIANTE=imagens). Sem a tela dividida ali, o trecho ganha o mesmo corte de plano da versão sem imagens.
A 5ª (com as cinco imagens) sai com VARIANTE=imagens-5a.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

AQUI = Path(__file__).parent
V = AQUI / "assets" / "video"
sys.path.insert(0, str(AQUI.parent.parent.parent / "reels-imobiliaria" / "scripts"))
from mixar import TAXA, pcm  # noqa: E402

FPS = 30
QUADROS = 1961                       # 65,367 s: depois disso, a tela do CapCut
CAUDA = 33                           # o último quadro parado, para a assinatura (total 1994 quadros, 66,467 s)
# trocas de take (saltos na imagem, quadro a quadro); o quadro 683 é o preto do CapCut
TAKES = [0, 250, 407, 536, 684, 731, 957, 1067, 1392, 1545, 1790, QUADROS]
PRETO = 683
# (quadro inicial, plano) de cada trecho; o trecho vai até o início do seguinte (o último, até QUADROS). Os cortes
# que não são troca de take caem nas pausas medidas na voz: 133 "verão | e quando", 309 "biquíni, | experimenta",
# 343 "experimenta, | olha", 377 "espelho | e troca", 905 "piscina | acaba", 1246 "corporal. | Porque",
# 1711 "sem deixar | que essas", 1925 "confortável, | agende"
SEGMENTOS = [(0, "aberto"), (133, "fechado"), (250, "aberto"), (309, "fechado"), (343, "aberto"), (377, "fechado"),
             (407, "aberto"), (536, "fechado"), (684, "aberto"), (731, "aberto"), (905, "fechado"), (957, "aberto"),
             (1067, "fechado"), (1246, "aberto"), (1392, "fechado"), (1545, "aberto"), (1711, "fechado"),
             (1790, "aberto"), (1925, "fechado")]
VARIANTE = os.environ.get("VARIANTE", "imagens")
if VARIANTE in ("imagens", "sem-imagens"):
    # 872 "praia | ou um dia de piscina" (pausa de 29,04 a 29,12 s)
    SEGMENTOS = [(q, "fechado" if q == 731 else p) for q, p in SEGMENTOS]
    SEGMENTOS.insert(next(i for i, (q, _) in enumerate(SEGMENTOS) if q == 905), (872, "aberto"))
ZOOM = 1.30
ROSTO_ALVO = (0.50, 0.34)            # onde fica o rosto no plano fechado (fração da largura e da altura)
PB = (905, 957)                      # quadros do P&B: "acaba virando motivo de preocupação" (30,17 s) até o corte do take
FILTRO_PB = "hue=s=0,eq=contrast=1.06"
W4, H4 = 2160, 3840
FIM_VOZ = 65.367                     # o som do original até aqui (a tela do CapCut é muda)
# regiões de fundo que não mudam entre takes (fração: y0, y1, x0, x1): a cortina à direita e o quadro no alto
FUNDOS = [(0.20, 0.50, 0.76, 0.97), (0.02, 0.18, 0.05, 0.60)]
NEUTROS = {3, 4, 5, 6, 9, 10}        # os takes de tom neutro (cortina R≈G≈B): o alvo
MODELO = AQUI.parent.parent.parent / "reels-imobiliaria" / "scripts" / "modelos" / "face_detection_yunet_2023mar.onnx"


def quadros(arq):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


def amostras(passo=5, w=270, h=480):
    """Quadros pequenos (RGB) de passo em passo, do vídeo 1080p (o mesmo do original, já em 30 quadros/s)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(V / "video.mp4"), "-vf",
                        f"select='not(mod(n\\,{passo}))',scale={w}:{h}", "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-"], capture_output=True, check=True).stdout
    f = np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)
    return f, np.arange(len(f)) * passo


def ganhos_por_take(f, idx):
    h, w = f.shape[1:3]
    medias = []
    for a, b in zip(TAKES, TAKES[1:]):
        m = (idx >= a) & (idx < b) & (idx != PRETO)
        por_regiao = []
        for y0, y1, x0, x1 in FUNDOS:
            reg = f[m][:, int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].reshape(-1, 3).astype(float)
            por_regiao.append(reg.mean(0))
        medias.append(np.array(por_regiao))                 # (regiões, 3)
    medias = np.array(medias)                               # (takes, regiões, 3)
    alvo = medias[sorted(NEUTROS)].mean(0)                  # (regiões, 3)
    return (alvo[None] / medias).mean(1), medias            # (takes, 3): média das duas regiões


def rostos(f, idx):
    det = cv2.FaceDetectorYN.create(str(MODELO), "", (f.shape[2], f.shape[1]), 0.6)
    por_take = []
    for a, b in zip(TAKES, TAKES[1:]):
        cs = []
        for q in f[(idx >= a) & (idx < b) & (idx != PRETO)][::3]:
            _, fc = det.detect(np.ascontiguousarray(q[:, :, ::-1]))
            if fc is not None:
                x, y, ww, hh = max(fc, key=lambda z: z[2] * z[3])[:4]
                cs.append(((x + ww / 2) / f.shape[2], (y + hh / 2) / f.shape[1]))
        por_take.append(tuple(np.median(cs, axis=0)) if cs else (0.45, 0.40))
    return por_take


def recorte(fx, fy):
    cw, ch = round(W4 / ZOOM / 2) * 2, round(H4 / ZOOM / 2) * 2
    x = min(max(fx * W4 - ROSTO_ALVO[0] * cw, 0), W4 - cw)
    y = min(max(fy * H4 - ROSTO_ALVO[1] * ch, 0), H4 - ch)
    return cw, ch, round(x / 2) * 2, round(y / 2) * 2


def main():
    f, idx = amostras()
    ganhos, medias = ganhos_por_take(f, idx)
    caras = rostos(f, idx)
    ramos, saidas = [], []
    tmp = Path(tempfile.mkdtemp(prefix="verao-takes-", dir=str(V)))
    inicios = [q for q, _ in SEGMENTOS] + [QUADROS]
    for k, ((a, plano_seg), b) in enumerate(zip(SEGMENTOS, inicios[1:])):
        t = max(i for i, q in enumerate(TAKES[:-1]) if q <= a)          # o take deste trecho
        assert b <= TAKES[t + 1], f"o trecho {a}–{b} atravessa a troca de take em {TAKES[t + 1]}"
        g = ganhos[t]
        fx, fy = caras[t]
        plano = "aberto"
        cadeia = f"trim=start_frame={a}:end_frame={min(b, PRETO) if a < PRETO < b else b},setpts=PTS-STARTPTS"
        if a < PRETO < b:                                    # o quadro preto vira cópia do anterior
            cadeia += f",tpad=stop_mode=clone:stop={b - PRETO}"
        if plano_seg == "fechado":
            cw, ch, x, y = recorte(fx, fy)
            cadeia += f",crop={cw}:{ch}:{x}:{y}"
            plano = f"fechado {ZOOM}x"
        cadeia += (",scale=1080:1920:flags=lanczos,setsar=1,"
                   "zscale=matrixin=709:transferin=709:primariesin=709:rangein=limited,format=gbrpf32le,"
                   f"colorchannelmixer=rr={g[0]:.4f}:gg={g[1]:.4f}:bb={g[2]:.4f},"
                   "zscale=matrix=709:transfer=709:primaries=709:range=limited,format=yuv420p")
        ramos.append(f"[s{k}]{cadeia}[o{k}]")
        saidas.append(tmp / f"take{k:02d}.mp4")
        print(f"  trecho {k:2d} ({a / FPS:5.2f}–{b / FPS:5.2f} s, take {t:2d}): {plano:12s} rosto ({fx:.2f}, {fy:.2f})  "
              f"ganhos R {g[0]:.3f} G {g[1]:.3f} B {g[2]:.3f}  (cortina antes {np.round(medias[t][0], 1)})")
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
        raise SystemExit(f"os takes juntos deram {quadros(juntos)} quadros, esperava {QUADROS}")
    a, b = PB
    total = QUADROS + CAUDA
    vf = (f"split[c][p];[p]{FILTRO_PB}[pb];[c][pb]overlay=enable='between(n,{a},{b - 1})',"
          f"tpad=stop_mode=clone:stop={CAUDA},format=yuv420p")
    saida = V / "base.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(juntos), "-i", str(V / "original.mov"),
                    "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "14",
                    "-preset", "slow", "-g", "30", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-colorspace", "bt709", "-color_range", "tv", "-af", "apad", "-c:a", "aac", "-b:a", "256k",
                    "-t", f"{total / FPS:.4f}", "-movflags", "+faststart", str(saida)], check=True)
    for s in saidas + [lista, juntos]:
        s.unlink()
    tmp.rmdir()
    nq = quadros(saida)
    if nq != total:
        raise SystemExit(f"o vídeo saiu com {nq} quadros, esperava {total}")
    # a voz: o som do original sem tocar em nada até o fim da fala, e silêncio depois (a tela do CapCut é muda)
    orig = pcm(V / "original.mov")
    corte = int(FIM_VOZ * TAXA)
    voz = np.zeros((round(total / FPS * TAXA), 2), np.float32)
    voz[:corte] = orig[:corte]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(TAXA), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le",
                    str(V / "voz.wav")], input=voz.tobytes(), check=True)
    assert np.array_equal(pcm(V / "voz.wav")[:corte], orig[:corte]), "a voz tem que sair idêntica ao original"
    print(f"ok: {saida} ({nq} quadros; P&B nos quadros {a}–{b - 1}; último quadro parado nos {CAUDA} do fim) e voz.wav")


if __name__ == "__main__":
    main()
