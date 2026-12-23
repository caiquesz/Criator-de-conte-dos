"""Vídeo-base do "Flacidez" (Dra. Nádia, 23/12).

Uso: python3 montar_video.py   (na pasta do projeto; lê o 4K de assets/video/original.mov)
Escreve assets/video/base.mp4 (os 2186 quadros dela, o último repetido até TOTAL, escondido debaixo do cartão de fim;
o som do original junto: o HyperFrames pede som no vídeo) e assets/video/voz.wav (o som do original amostra por
amostra, com silêncio até o fim do cartão: a mixagem lê a voz dali), e copia o motion final (projetos/motion-final)
para assets/video/motion-final.mp4, com o som dele em assets/sfx/motion-final.mp3.

Chegou com o tema ("Flacidez"), sem destaque, observação nem música. Ela **sentada** numa cadeira clara do consultório
(blusa creme sem manga, saia branca florida, iPad, o espelho de mesa dourado), em 5 takes: 0–5,47 s aberto, de frente;
5,47–8,87 e 8,87–14,63 s de lado (o espelho à esquerda); 14,63–63,77 s aberto, de frente (as cinco histórias e a
explicação); 63,77–72,87 s de perto. Do 72,87 s em diante, a tela preta do CapCut (cortada). A cor é a do vídeo dela.

- **Zoom in em corte seco, leve** (1,2x; 1,35x no P&B), com o rosto na altura em que já estava, alternando com o plano
  aberto por frase (a referência de blazer marrom), como no "Boca Rosa". Nas cinco histórias ("Vejo quem...") o plano
  alterna a cada uma: aberta, fechada, aberta, fechada, aberta.
- **P&B** só no "E todas têm flacidez" (36,17–38,13 s): o fecho das histórias; a cor volta no "É porque a flacidez".
"""
import subprocess
import tempfile
from pathlib import Path

AQUI = Path(__file__).parent
V = AQUI / "assets" / "video"
FPS = 30
QUADROS = 2186                       # os quadros dela (72,87 s); depois vem a tela preta do CapCut
MOTION = AQUI.parent / "motion-final" / "renders" / "motion-final.mp4"
MOTION_DUR = 5.5
MOTION_INI = 72.55                   # ela termina "pele" em 72,55 s (o som já a −64 dB)
TOTAL = round((MOTION_INI + MOTION_DUR) * FPS)      # 2342 quadros, 78,07 s
TAKES = [0, 164, 266, 439, 1913, QUADROS]           # trocas de take do vídeo dela (medidas quadro a quadro)
PB = (1085, 1144)                    # "E todas têm flacidez" (36,18 s) até o "É porque" (38,16 s)
FILTRO_PB = "hue=s=0,eq=contrast=1.06"
W4, H4, W, H = 2160, 3840, 1080, 1920
# o rosto (YuNet, mediana do take): centro (fração da largura, fração da altura)
ROSTO = {1: (0.4652, 0.4664), 2: (0.4616, 0.3982), 3: (0.5497, 0.3960), 4: (0.4629, 0.4686), 5: (0.5497, 0.3518)}
# zoom in em corte seco: (primeiro quadro, quadro depois do último, k, take). Recorte do 4K de 18k × 32k px (k 100:
# 1,2x; 89: 1,35x); o rosto no meio da largura e na altura em que já estava: o quadro só chega um pouco mais perto
ZOOMS = [
    (116, 164, 100, 1),      # "eu preciso te contar uma coisa" (3,90 s) até o corte dela
    (371, 439, 100, 3),      # "mas aqui no consultório eu vejo outra história" (12,38 s) até o corte dela
    (602, 693, 100, 4),      # 2ª história: "Vejo quem teve filho..." (20,10 s)
    (834, 976, 100, 4),      # 4ª história: "Vejo quem pegou sol em excesso..." (27,82 s)
    (PB[0], PB[1], 89, 4),   # "E todas têm flacidez" (P&B): 1,35x
    (1236, 1298, 100, 4),    # "e sim sobre o que a pele viveu" (41,25 s)
    (1440, 1625, 100, 4),    # "Os bioestimuladores de colágeno... em casos selecionados" (48,04 s; a batida volta junto)
    (1713, 1820, 100, 4),    # "Até porque nem toda flacidez tem a mesma causa" (57,12 s)
    (2112, QUADROS, 100, 5),  # "E sim o que aconteceu com a sua pele" (70,42 s) até o cartão
]
COR_TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
CODIFICAR = ["-c:v", "libx264", "-crf", "12", "-preset", "medium", "-g", "30", "-pix_fmt", "yuv420p", *COR_TAGS]


def quadros(arq):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


def recorte(k, take):
    """O recorte do 4K para o zoom k: largura 18k, altura 32k, rosto no meio da largura e na altura em que já estava."""
    rx, ry = ROSTO[take]
    cw, ch = 18 * k, 32 * k
    x = min(max(rx * W4 - cw / 2, 0), W4 - cw)
    y = min(max(ry * H4 - ry * ch, 0), H4 - ch)
    return f"crop={cw}:{ch}:{round(x / 2) * 2}:{round(y / 2) * 2},"


def trecho(a, b, saida, corte=""):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(V / "original.mov"), "-vf",
                    f"fps={FPS},trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,{corte}scale={W}:{H}:flags=lanczos,"
                    "setsar=1,format=yuv420p", "-an", *CODIFICAR, str(saida)], check=True)


def main():
    for a, b, _, take in ZOOMS:
        assert TAKES[take - 1] <= a < b <= TAKES[take], f"zoom {a}–{b} fora do take {take}"
    tmp = Path(tempfile.mkdtemp(prefix="fl-trechos-", dir=str(V)))
    partes, q = [], 0
    for a, b, k, take in ZOOMS + [(QUADROS, QUADROS, 0, None)]:
        if a > q:
            partes.append(tmp / f"{len(partes):02d}.mp4")
            trecho(q, a, partes[-1])
        if b > a:
            partes.append(tmp / f"{len(partes):02d}.mp4")
            trecho(a, b, partes[-1], recorte(k, take))
            print(f"  zoom in: quadros {a}–{b - 1}, {W4 / (18 * k):.2f}x ({recorte(k, take)[:-1]})")
        q = b
    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{s.name}'\n" for s in partes))
    juntos = tmp / "juntos.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(juntos)],
                   check=True)
    if quadros(juntos) != QUADROS:
        raise SystemExit(f"os trechos juntos deram {quadros(juntos)} quadros, esperava {QUADROS}")
    a, b = PB
    # P&B; o último quadro dela repetido até o fim do cartão (debaixo dele)
    vf = (f"[0:v]split[c][p];[p]{FILTRO_PB}[pb];[c][pb]overlay=enable='between(n,{a},{b - 1})',"
          f"setpts=N/{FPS}/TB,tpad=stop_mode=clone:stop={TOTAL - QUADROS},format=yuv420p[v]")
    saida = V / "base.mp4"
    voz()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(juntos), "-i", str(V / "voz.wav"),
                    "-filter_complex", vf, "-map", "[v]", "-map", "1:a", "-r", str(FPS), "-c:v", "libx264", "-crf", "14",
                    "-preset", "slow", "-g", "30", "-pix_fmt", "yuv420p", *COR_TAGS, "-c:a", "aac",
                    "-b:a", "256k", "-t", f"{TOTAL / FPS:.4f}", "-movflags", "+faststart", str(saida)], check=True)
    for s in partes + [lista, juntos]:
        s.unlink()
    tmp.rmdir()
    nq = quadros(saida)
    if nq != TOTAL:
        raise SystemExit(f"o vídeo saiu com {nq} quadros, esperava {TOTAL}")
    motion()
    print(f"ok: {saida} ({nq} quadros; P&B nos quadros {a}–{b - 1}; {len(ZOOMS)} zooms; o último dela é o {QUADROS - 1})")


def voz():
    """A voz: o som do original sem mudar uma amostra até o corte da tela preta, e silêncio até o fim do cartão."""
    sr = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate",
                             "-of", "csv=p=0", str(V / "original.mov")], capture_output=True, text=True).stdout)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(V / "original.mov"), "-filter_complex",
                    f"[0:a]atrim=end_sample={round(QUADROS / FPS * sr)},asetpts=PTS-STARTPTS,apad",
                    "-t", f"{TOTAL / FPS:.4f}", "-c:a", "pcm_f32le", str(V / "voz.wav")], check=True)


def motion():
    """O cartão de fim, com o som dele à parte (entra na mixagem como um efeito, no instante em que o cartão começa)."""
    subprocess.run(["cp", str(MOTION), str(V / "motion-final.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(MOTION), "-vn", "-c:a", "libmp3lame", "-b:a", "320k",
                    str(AQUI / "assets" / "sfx" / "motion-final.mp3")], check=True)


if __name__ == "__main__":
    main()
