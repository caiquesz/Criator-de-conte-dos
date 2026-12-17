"""Vídeo-base do "Menos é mais" (Dra. Nádia, 17/12): 2026, a virada da harmonização corporal.

Uso: python3 montar_video.py   (na pasta do projeto; lê o 4K de assets/video/original.mov)
Escreve assets/video/base.mp4 (2151 quadros dela e o último repetido até TOTAL, escondido debaixo do cartão de fim; o
som do original junto: o HyperFrames pede som no vídeo) e assets/video/voz.wav (o som do original amostra por amostra,
mais silêncio até o fim do cartão: a mixagem lê a voz dali), e copia o motion final (projetos/motion-final) para
assets/video/motion-final.mp4, com o som dele em assets/sfx/motion-final.mp3.

Chegou sem tema, sem observação e sem música: ela sentada na poltrona branca, em 11 takes com corte seco (os cortes
dela, medidos quadro a quadro), exportado do CapCut/Dreamina a 16,7 quadros/s (42% dos quadros repetidos ao passar
para 30; o movimento fica como ela mandou).

2ª versão (17/12: "na hora que ela fala o que a paciente quer, firmeza onde a pele perdeu, contorno, pode dar um zoom
mais no rosto dela"; "achei que a cor, o balanço que você deu ficou bem feio"):
  - **a cor é a do vídeo dela**, sem ganho nenhum por take (na 1ª eu igualei o balanço de branco pela parede e ele
    achou feio). Só a conversão de 4K para 1080 e o P&B;
  - P&B de "exagero" (26,48 s) até o corte dela para o take seguinte (30,13 s), entrando seco e saindo no corte.

3ª versão (17/12: "não gostei da forma que você deu o zoom, o zoom pode ser tipo zoom in mesmo; ficou bem feio, bem
brega"; "se você achar que tem alguma coisa para incrementar, pode colocar"): a aproximação lenta da 2ª (1x a 1,85x em
0,65 s e depois chegando devagar) saiu. Agora o zoom é **um corte seco para o plano fechado**, parado, na palavra, e
volta ao plano aberto no corte seguinte dela (a referência de blazer marrom: aberto e fechado alternando em corte seco):
  - "2026 foi o ano..." (7,80 s, 1,45x), a virada do gancho, com o número contando;
  - "ela quer firmeza onde a pele perdeu, contorno..." (30,77 s, 2,1x), o close no rosto que ele pediu;
  - "menos é mais" (67,40 s, 2,1x), o fecho, até o cartão.
  No plano fechado, o rosto a 31% da altura deixa o cabelo dela (escuro) na altura do texto: o texto todo é branco
  e o fundo do vídeo é claro (blazer bege, camiseta branca, poltrona branca). Recorte parado direto do 4K (sem
  movimento, nada treme), reduzido com lanczos; 2,1x amplia só 5%.
"""
import subprocess
import tempfile
from pathlib import Path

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
W4, H4, W, H = 2160, 3840, 1080, 1920
# zoom in em corte seco (3ª versão): (primeiro quadro, quadro depois do último, k, centro do rosto, altura do rosto no
# quadro). O recorte do 4K tem 18k × 32k px (9:16 exato); o rosto, medido com o YuNet no take (mediana), fica no meio
# da largura e na altura pedida. O corte cai 1 quadro antes da palavra.
ZOOMS = [
    (234, 351, 83, (0.4819, 0.4358), 0.36),   # "2026" (7,84 s), até o corte dela: 1,45x
    (923, 1118, 57, (0.5356, 0.4390), 0.31),  # "firmeza" (30,80 s) até o corte dela em 37,27 s: 2,1x
    (2022, QUADROS, 57, (0.4725, 0.4424), 0.31),  # "menos é mais" (67,42 s) até o fim: 2,1x
]
COR_TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
CODIFICAR = ["-c:v", "libx264", "-crf", "12", "-preset", "medium", "-g", "30", "-pix_fmt", "yuv420p", *COR_TAGS]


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
    tmp = Path(tempfile.mkdtemp(prefix="menos-trechos-", dir=str(V)))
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
    vf = (f"split[c][p];[p]{FILTRO_PB}[pb];[c][pb]overlay=enable='between(n,{a},{b - 1})',"
          f"tpad=stop_mode=clone:stop={TOTAL - QUADROS},format=yuv420p")
    saida = V / "base.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(juntos), "-i", str(V / "original.mov"),
                    "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "14",
                    "-preset", "slow", "-g", "30", "-pix_fmt", "yuv420p", *COR_TAGS, "-af", "apad", "-c:a", "aac",
                    "-b:a", "256k", "-t", f"{TOTAL / FPS:.4f}", "-movflags", "+faststart", str(saida)], check=True)
    for s in partes + [lista, juntos]:
        s.unlink()
    tmp.rmdir()
    nq = quadros(saida)
    if nq != TOTAL:
        raise SystemExit(f"o vídeo saiu com {nq} quadros, esperava {TOTAL}")
    voz_e_motion()
    print(f"ok: {saida} ({nq} quadros; P&B nos quadros {a}–{b - 1}; {len(ZOOMS)} zooms; "
          f"o último dela é o {QUADROS - 1})")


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
