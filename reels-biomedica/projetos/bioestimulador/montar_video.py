"""Vídeo-base do "Bioestimulador de colágeno" (Dra. Nádia, 21/12).

Uso: python3 montar_video.py   (na pasta do projeto; lê o 4K de assets/video/original.mov)
Escreve assets/video/base.mp4 (1219 quadros dela e o último repetido até TOTAL, escondido debaixo do cartão de fim; o
som do original junto: o HyperFrames pede som no vídeo) e assets/video/voz.wav (o som do original amostra por amostra,
mais silêncio até o fim do cartão: a mixagem lê a voz dali), e copia o motion final (projetos/motion-final) para
assets/video/motion-final.mp4, com o som dele em assets/sfx/motion-final.mp3.

Chegou com o tema e sem destaque, observação nem música: ela **em pé** na clínica, na frente da estante iluminada,
blazer bege, blusa branca e um iPad na mão, em 3 takes (0–8,50 s de frente; 8,50–11,33 s de lado, no corredor do
espelho; 11,33–40,63 s de frente, um take só). Exportado do CapCut/Dreamina a 16,2 quadros/s (46% dos quadros
repetidos a 30; o movimento fica como ela mandou). A cor é a do vídeo dela (regra do "Menos é mais" v2).

No padrão do "Menos é mais" (3ª versão): zoom in em **corte seco para o plano fechado, parado**, 1 quadro antes da
palavra, voltando ao aberto num corte meu ou dela. Com um take de 29 s, os planos aberto e fechado alternam por frase
(a referência de blazer marrom):
  - "e nada resolveu" (1,45x), até o corte dela;
  - "25 anos, o corpo para de produzir colágeno..." (1,45x), volta no "É gradual";
  - "frustração" (2,1x, já no P&B), volta no "Não existe";
  - "que vai devolver o que seu corpo parou de produzir..." (1,45x, P&B), volta com a cor no "O que existe";
  - "O bioestimulador de colágeno entra como um grande aliado..." (1,45x);
  - "Ele devolve toda a firmeza e sustentação..." (2,1x) até o fim.
P&B de "frustração" (22,24 s) até o fim do "na mesma intensidade" (29,83 s): o problema em P&B, e a cor volta com a
solução ("O que existe é o estímulo").

2ª versão ("use muito sua criatividade, todos estão ficando muito iguais"): os planos acompanham o gráfico do
colágeno que entra por cima dela (montar_plano.py), que fica no plano aberto (no fechado ele encostaria no queixo):
  - abre **fechado no rosto** no "Quando o assunto é colágeno" (2,1x) e abre no "eu já sei";
  - aberto de "Por volta dos 25 anos" até "na mesma intensidade" (a 1ª vez do gráfico) e fechado (1,45x) no "É gradual,
    silencioso";
  - aberto em "Ele devolve toda a firmeza e sustentação" (a 2ª vez do gráfico) e fechado (2,1x) no "que você vem
    perdendo ao longo dos anos" até o fim.

3ª versão ("o zoom ficou muito agressivo, ficou muito focado no rosto dela"; o gráfico saiu): abre no plano aberto,
e os zooms são leves (1,2x; 1,35x no "frustração" e no fecho), com o rosto na altura em que já estava.
"""
import subprocess
import tempfile
from pathlib import Path

AQUI = Path(__file__).parent
V = AQUI / "assets" / "video"
FPS = 30
QUADROS = 1219
MOTION_INI = 40.5                    # o cartão de fim entra aqui (ela termina "ao longo dos anos" em 40,42 s)
MOTION = AQUI.parent / "motion-final" / "renders" / "motion-final.mp4"
MOTION_DUR = 5.5
TOTAL = round((MOTION_INI + MOTION_DUR) * FPS)      # 1380 quadros, 46 s
# trocas de take do vídeo dela (saltos na imagem do video.mp4, quadro a quadro)
TAKES = [0, 255, 340, QUADROS]
PB = (666, 895)                      # "frustração" (22,24 s) até o "O que existe" (29,89 s)
FILTRO_PB = "hue=s=0,eq=contrast=1.06"
W4, H4, W, H = 2160, 3840, 1080, 1920
# zoom in em corte seco (3ª versão): (primeiro quadro, quadro depois do último, k, centro do rosto, altura do rosto no
# quadro). O recorte do 4K tem 18k × 32k px (9:16 exato); o rosto, medido com o YuNet no take (mediana), fica no meio
# da largura e na altura pedida. O corte cai 1 quadro antes da palavra.
ZOOMS = [
    # 3ª versão ("o zoom ficou muito agressivo, muito focado no rosto"): 1,2x e 1,35x (eram 1,45x e 2,1x), com o rosto
    # na mesma altura do plano aberto (35%): o quadro só chega um pouco mais perto, sem caçar o rosto
    (218, 255, 100, (0.4886, 0.3551), 0.35),   # "e nada resolveu" (7,32 s) até o corte dela: 1,2x
    (368, 500, 100, (0.5207, 0.3403), 0.35),   # "25 anos..." (12,32 s) até o "É gradual" (16,72 s): 1,2x
    (666, 694, 89, (0.5107, 0.3514), 0.35),    # "frustração" (22,24 s, P&B) até o "Não existe": 1,35x
    (770, 895, 100, (0.5023, 0.3467), 0.35),   # "que vai devolver..." (25,70 s, P&B) até o "O que existe": 1,2x
    (958, 1078, 100, (0.5016, 0.3397), 0.35),  # "O bioestimulador..." (31,97 s) até o "Ele devolve": 1,2x
    (1155, QUADROS, 89, (0.4973, 0.3432), 0.35),   # "que você vem perdendo ao longo dos anos" (38,56 s) até o fim: 1,35x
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
    tmp = Path(tempfile.mkdtemp(prefix="bio-trechos-", dir=str(V)))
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
