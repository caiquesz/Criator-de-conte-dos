"""Vídeo-base do "Caso Boca Rosa" (Dra. Nádia, 22/12; quadro de famosas, como o "Caso Virgínia").

Uso: python3 montar_video.py   (na pasta do projeto; lê o 4K de assets/video/original.mov)
Escreve assets/video/base.mp4 (os 1930 quadros dela, com a pausa da abertura no meio e o último repetido até TOTAL,
escondido debaixo do cartão de fim; o som do original junto: o HyperFrames pede som no vídeo) e assets/video/voz.wav
(o som do original amostra por amostra, com o silêncio da pausa e silêncio até o fim do cartão: a mixagem lê a voz
dali), e copia o motion final (projetos/motion-final) para assets/video/motion-final.mp4, com o som dele em
assets/sfx/motion-final.mp3.

Chegou com o tema ("Caso da Boca Rosa") e os vídeos da Boca Rosa pelo chat; sem música. Ela **sentada** no sofá
branco, blusa branca sem manga, calça clara florida, iPad no colo, na frente de dois quadros claros, em 3 takes:
0–8,33 s aberto (o sofá inteiro), 8,33–39,73 s e 39,73–64,32 s de perto (o rosto a 42% da altura). Exportado do
CapCut a 16,7 quadros/s (o movimento fica como ela mandou). A cor é a do vídeo dela.

- **A pausa da abertura do quadro** (como na Virgínia): 2,90 s no corte do 1º para o 2º take (8,333 s, no silêncio
  entre "mencionado" e "Em agosto"), com a imagem parada debaixo da abertura em tela cheia e silêncio na voz.
- **Zoom in em corte seco, leve** (1,2x; 1,35x no P&B e no fecho), com o rosto na altura em que já estava, alternando
  com o plano aberto por frase (a referência de blazer marrom), como no "Bioestimulador" v3/v4.
- **P&B** só no "1 litro até assusta" (16,44–17,50 s): o susto; a cor volta no "Mas repara no que vem junto".
"""
import subprocess
import tempfile
from pathlib import Path

AQUI = Path(__file__).parent
V = AQUI / "assets" / "video"
FPS = 30
QUADROS = 1930                       # os quadros dela (64,33 s)
PAUSA_Q, PAUSA_N = 250, 87           # a pausa da abertura: no quadro 250 (8,333 s), 87 quadros (2,90 s: seis tempos
#                                       da música, "World of Magic", a 123,94 batidas por minuto)
PAUSA_EM, PAUSA_DUR = PAUSA_Q / FPS, PAUSA_N / FPS
MOTION = AQUI.parent / "motion-final" / "renders" / "motion-final.mp4"
MOTION_DUR = 5.5
MOTION_INI = round(63.95 + PAUSA_DUR, 3)   # ela termina "avaliação" em 63,84 s
TOTAL = round((MOTION_INI + MOTION_DUR) * FPS)      # 2170 quadros, 72,3 s
TAKES = [0, 250, 1192, QUADROS]      # trocas de take do vídeo dela (quadros do original)
PB = (493, 525)                      # "1 litro até assusta" (16,44 s) até o "Mas repara" (17,50 s)
FILTRO_PB = "hue=s=0,eq=contrast=1.06"
W4, H4, W, H = 2160, 3840, 1080, 1920
# zoom in em corte seco: (primeiro quadro, quadro depois do último, k, centro do rosto, altura do rosto no quadro), em
# quadros do original (sem a pausa). Recorte do 4K de 18k × 32k px; o rosto (YuNet, mediana do take) no meio da largura
# e na altura em que já estava (42–43%): o quadro só chega um pouco mais perto, sem caçar o rosto.
ROSTO_T2, ROSTO_T3 = (0.4888, 0.4202), (0.5295, 0.432)
ZOOMS = [
    (333, 458, 100, ROSTO_T2, 0.42),     # "o protocolo totalizava 1 litro..." (11,12 s) até o "E falando assim": 1,2x
    (493, 525, 89, ROSTO_T2, 0.42),      # "1 litro até assusta" (P&B) até o "Mas repara": 1,35x
    (634, 723, 100, ROSTO_T2, 0.42),     # "várias sessões e agora só um pequeno retoque" até o "Mas é importante": 1,2x
    (1021, 1192, 100, ROSTO_T2, 0.42),   # "Na harmonização glútea, essa é a combinação perfeita..." até o corte dela: 1,2x
    (1377, 1555, 100, ROSTO_T3, 0.432),  # "E ela voltou para retocar... construção e não um evento": 1,2x
    (1783, QUADROS, 89, ROSTO_T3, 0.432),  # "O volume dela é o volume dela..." até o fim: 1,35x
]
COR_TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
CODIFICAR = ["-c:v", "libx264", "-crf", "12", "-preset", "medium", "-g", "30", "-pix_fmt", "yuv420p", *COR_TAGS]


def T(t):
    """O instante do original no vídeo final (depois da pausa, anda PAUSA_DUR)."""
    return t + (PAUSA_DUR if t >= PAUSA_EM - 1e-6 else 0.0)


def Q(q):
    """O quadro do original no vídeo final."""
    return q + (PAUSA_N if q >= PAUSA_Q else 0)


def quadros(arq):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


def recorte(k, rosto, alvo_y):
    """O recorte do 4K para o zoom k: largura 18k, altura 32k, rosto no meio da largura e em alvo_y da altura."""
    cw, ch = 18 * k, 32 * k
    x = min(max(rosto[0] * W4 - cw / 2, 0), W4 - cw)
    y = min(max(rosto[1] * H4 - alvo_y * ch, 0), H4 - ch)
    return f"crop={cw}:{ch}:{round(x / 2) * 2}:{round(y / 2) * 2},"


def trecho(a, b, saida, corte=""):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(V / "original.mov"), "-vf",
                    f"fps={FPS},trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,{corte}scale={W}:{H}:flags=lanczos,"
                    "setsar=1,format=yuv420p", "-an", *CODIFICAR, str(saida)], check=True)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="br-trechos-", dir=str(V)))
    partes, q = [], 0
    for a, b, k, rosto, alvo in ZOOMS + [(QUADROS, QUADROS, 0, None, 0)]:
        if a > q:
            partes.append(tmp / f"{len(partes):02d}.mp4")
            trecho(q, a, partes[-1])
        if b > a:
            partes.append(tmp / f"{len(partes):02d}.mp4")
            trecho(a, b, partes[-1], recorte(k, rosto, alvo))
            print(f"  zoom in: quadros {a}–{b - 1}, {W4 / (18 * k):.2f}x ({recorte(k, rosto, alvo)[:-1]})")
        q = b
    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{s.name}'\n" for s in partes))
    juntos = tmp / "juntos.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(juntos)],
                   check=True)
    if quadros(juntos) != QUADROS:
        raise SystemExit(f"os trechos juntos deram {quadros(juntos)} quadros, esperava {QUADROS}")
    a, b = PB
    p = PAUSA_Q
    # P&B; depois a pausa: o quadro p-1 repetido PAUSA_N vezes entre p-1 e p; e o último repetido até o fim do cartão
    vf = (f"[0:v]split[c][p];[p]{FILTRO_PB}[pb];[c][pb]overlay=enable='between(n,{a},{b - 1})',split=3[x][y][z];"
          f"[x]trim=end_frame={p},setpts=PTS-STARTPTS[x1];"
          f"[y]trim=start_frame={p - 1}:end_frame={p},setpts=PTS-STARTPTS,loop=loop={PAUSA_N - 1}:size=1:start=0,"
          f"setpts=N/{FPS}/TB[y1];"
          f"[z]trim=start_frame={p},setpts=PTS-STARTPTS[z1];"
          f"[x1][y1][z1]concat=n=3:v=1:a=0,setpts=N/{FPS}/TB,"
          f"tpad=stop_mode=clone:stop={TOTAL - QUADROS - PAUSA_N},format=yuv420p[v]")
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
    print(f"ok: {saida} ({nq} quadros; pausa nos quadros {p}–{p + PAUSA_N - 1}; P&B nos quadros {Q(a)}–{Q(b) - 1}; "
          f"{len(ZOOMS)} zooms; o último dela é o {QUADROS + PAUSA_N - 1})")


def voz():
    """A voz: o som do original sem mudar uma amostra, com o silêncio da pausa no meio (o corte cai no silêncio entre
    "mencionado" e "Em agosto") e silêncio até o fim do cartão."""
    sr = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate",
                             "-of", "csv=p=0", str(V / "original.mov")], capture_output=True, text=True).stdout)
    em = round(PAUSA_EM * sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(V / "original.mov"), "-filter_complex",
                    f"[0:a]asplit[a][b];[a]atrim=end_sample={em},asetpts=PTS-STARTPTS,apad=pad_len={round(PAUSA_DUR * sr)}[a1];"
                    f"[b]atrim=start_sample={em},asetpts=PTS-STARTPTS[b1];[a1][b1]concat=n=2:v=0:a=1,apad",
                    "-t", f"{TOTAL / FPS:.4f}", "-c:a", "pcm_f32le", str(V / "voz.wav")], check=True)


def motion():
    """O cartão de fim, com o som dele à parte (entra na mixagem como um efeito, no instante em que o cartão começa)."""
    subprocess.run(["cp", str(MOTION), str(V / "motion-final.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(MOTION), "-vn", "-c:a", "libmp3lame", "-b:a", "320k",
                    str(AQUI / "assets" / "sfx" / "motion-final.mp3")], check=True)


if __name__ == "__main__":
    main()
