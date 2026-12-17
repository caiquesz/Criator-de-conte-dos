"""Vídeo-base do "Menos é mais" (Dra. Nádia, 17/12): 2026, a virada da harmonização corporal.

Uso: python3 montar_video.py   (na pasta do projeto; lê o 4K de assets/video/original.mov)
Escreve assets/video/base.mp4 (2151 quadros dela e o último repetido até TOTAL, escondido debaixo do cartão de fim; o
som do original junto: o HyperFrames pede som no vídeo) e assets/video/voz.wav (o som do original amostra por amostra,
mais silêncio até o fim do cartão: a mixagem lê a voz dali), e copia o motion final (projetos/motion-final) para
assets/video/motion-final.mp4, com o som dele em assets/sfx/motion-final.mp3.

Chegou sem tema, sem observação e sem música: ela sentada na poltrona branca, em 11 takes com corte seco (os cortes
dela, medidos quadro a quadro), exportado do CapCut/Dreamina a 16,7 quadros/s (42% dos quadros repetidos ao passar
para 30; o movimento fica como ela mandou).
Padrão dela (Preenchimento glúteo, 3ª versão): o vídeo como veio, sem plano fechando por frase, sem zoom e sem chicote,
mais o P&B numa frase dramática. E do "Verão" (2ª versão: "todos os takes têm que ficar bem uniformes"):
  - takes iguais: medido na parede da direita (o mesmo plano em todos os takes), o celular mudou o balanço de branco
    entre takes (azul − vermelho de −0,2 a +18,6) e a luz (brilho de 166 a 180). Cada take ganha um ganho por canal
    que leva a parede ao tom mediano dos takes; nada de saturação nem de contraste;
  - no fim, o motion final (o cartão com a logo, "agende sua avaliação" e os contatos, feito para fechar os vídeos
    dela), entrando por cima do último take em 0,4 s, depois que ela termina de falar (montar_plano.py);
  - P&B de "exagero" (26,48 s, "do que o exagero causa no corpo de várias mulheres. E elas não querem isso") até o
    corte dela para o take seguinte (30,13 s), entrando seco e saindo no corte, já em cor.
"""
import subprocess
import tempfile
from pathlib import Path

import numpy as np

AQUI = Path(__file__).parent
V = AQUI / "assets" / "video"
FPS = 30
QUADROS = 2151
MOTION_INI = 71.0                    # o cartão de fim entra aqui (ela termina "desde o início" em 70,72 s)
MOTION = AQUI.parent / "motion-final" / "renders" / "motion-final.mp4"
MOTION_DUR = 5.5
TOTAL = round((MOTION_INI + MOTION_DUR) * FPS)      # 2295 quadros, 76,5 s
# trocas de take do vídeo dela (saltos na imagem do video.mp4, quadro a quadro)
TAKES = [0, 131, 351, 477, 643, 904, 1118, 1233, 1489, 1649, 1962, QUADROS]
PB = (794, 904)                      # "exagero" (26,48 s) até o corte dela em 30,13 s
FILTRO_PB = "hue=s=0,eq=contrast=1.06"
# a parede da direita (fração: y0, y1, x0, x1): acima da cabeça dela e à direita da quina, em todos os takes
PAREDE = (0.03, 0.33, 0.68, 0.92)


def quadros(arq):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


def amostras(arq, passo=5, w=270, h=480):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-vf",
                        f"select='not(mod(n\\,{passo}))',scale={w}:{h}", "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-"], capture_output=True, check=True).stdout
    f = np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)
    return f, np.arange(len(f)) * passo


def parede_por_take(arq):
    f, idx = amostras(arq)
    h, w = f.shape[1:3]
    y0, y1, x0, x1 = PAREDE
    medias = []
    for a, b in zip(TAKES, TAKES[1:]):
        m = (idx >= a + 3) & (idx < b - 3)
        reg = f[m][:, int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].reshape(-1, 3).astype(float)
        medias.append(np.median(reg, 0))
    return np.array(medias)


def main():
    medias = parede_por_take(V / "video.mp4")
    alvo = np.median(medias, 0)
    ganhos = alvo[None] / medias
    tmp = Path(tempfile.mkdtemp(prefix="menos-takes-", dir=str(V)))
    ramos, saidas = [], []
    for k, (a, b) in enumerate(zip(TAKES, TAKES[1:])):
        g = ganhos[k]
        ramos.append(f"[s{k}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,"
                     "scale=1080:1920:flags=lanczos,setsar=1,"
                     "zscale=matrixin=709:transferin=709:primariesin=709:rangein=limited,format=gbrpf32le,"
                     f"colorchannelmixer=rr={g[0]:.4f}:gg={g[1]:.4f}:bb={g[2]:.4f},"
                     f"zscale=matrix=709:transfer=709:primaries=709:range=limited,format=yuv420p[o{k}]")
        saidas.append(tmp / f"take{k:02d}.mp4")
        print(f"  take {k:2d} ({a / FPS:5.2f}–{b / FPS:5.2f} s): parede {np.round(medias[k], 1)}  "
              f"ganhos R {g[0]:.3f} G {g[1]:.3f} B {g[2]:.3f}")
    print(f"  alvo (mediana dos takes): {np.round(alvo, 1)}")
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
    vf = (f"split[c][p];[p]{FILTRO_PB}[pb];[c][pb]overlay=enable='between(n,{a},{b - 1})',"
          f"tpad=stop_mode=clone:stop={TOTAL - QUADROS},format=yuv420p")
    saida = V / "base.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(juntos), "-i", str(V / "original.mov"),
                    "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "14",
                    "-preset", "slow", "-g", "30", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-colorspace", "bt709", "-color_range", "tv", "-af", "apad", "-c:a", "aac", "-b:a", "256k",
                    "-t", f"{TOTAL / FPS:.4f}", "-movflags", "+faststart", str(saida)], check=True)
    for s in saidas + [lista, juntos]:
        s.unlink()
    tmp.rmdir()
    nq = quadros(saida)
    if nq != TOTAL:
        raise SystemExit(f"o vídeo saiu com {nq} quadros, esperava {TOTAL}")
    depois = parede_por_take(saida)
    for k, m in enumerate(depois):
        print(f"  depois, take {k:2d}: parede {np.round(m, 1)}")
    voz_e_motion()
    print(f"ok: {saida} ({nq} quadros; P&B nos quadros {a}–{b - 1}; o último dela é o {QUADROS - 1})")


def voz_e_motion():
    """A voz: o som do original sem mudar uma amostra, e silêncio até o fim do cartão. E o cartão de fim, com o som
    dele à parte (entra na mixagem como um efeito, no instante em que o cartão começa)."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(V / "original.mov"), "-vn", "-af", "apad",
                    "-t", f"{TOTAL / FPS:.4f}", "-c:a", "pcm_f32le", str(V / "voz.wav")], check=True)
    subprocess.run(["cp", str(MOTION), str(V / "motion-final.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(MOTION), "-vn", "-c:a", "libmp3lame", "-b:a", "320k",
                    str(AQUI / "assets" / "sfx" / "motion-final.mp3")], check=True)


if __name__ == "__main__":
    main()
