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

- **Planos (2ª versão: "no outro take, antes de voltar para o ângulo, preciso que você enquadre ele melhor"; "dá para
  aperfeiçoar ainda mais essa edição"):** cada trecho entre dois cortes tem o seu enquadramento, recortado do 4K com o
  rosto no meio da largura. O 2º take de lado (8,87–14,63 s) vinha com ela à direita, o espelho grande à esquerda e
  muito teto: agora 1,2x com ela no meio e o rosto a 37% da altura, e 1,35x no "mas aqui no consultório". O resto nos
  níveis da 1ª versão (os da regra dela: aberto como veio, fechado 1,2x, 1,35x no P&B), sempre com o rosto na altura
  em que ela estava.
- **Os cortes secos dela escondidos:** dentro do take longo de frente ela emendou trechos (cortes em 20,03, 23,10,
  27,93, 30,33, 32,33, 36,10, 42,93, 47,97 e 54,23 s; no de perto, 67,0 s). Cada um agora cai numa troca de plano
  (aberto ↔ fechado), e as histórias alternam o plano a cada uma.
- **P&B** em dois momentos: o 1º take de lado inteiro ("Não é cedo demais e talvez a idade nem seja um motivo",
  5,47–8,87 s: pedido dele, 2ª versão) e o "E todas têm flacidez" (36,10–38,13 s).
"""
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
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
# os cortes secos dela dentro dos takes (diferença entre quadros > 4x a mediana em volta)
CORTES = sorted(set(TAKES) | {601, 693, 838, 910, 970, 1083, 1288, 1439, 1627, 2010})
# o rosto (YuNet, mediana de cada trecho entre cortes): centro (fração da largura, fração da altura)
ROSTO = {0: (0.4656, 0.4662), 164: (0.4613, 0.3976), 266: (0.5496, 0.3956), 439: (0.4704, 0.4629),
         601: (0.4626, 0.4659), 693: (0.4634, 0.4642), 838: (0.4615, 0.4627), 910: (0.4592, 0.4625),
         970: (0.4604, 0.4639), 1083: (0.4587, 0.4759), 1288: (0.4671, 0.4762), 1439: (0.4534, 0.4765),
         1627: (0.4669, 0.4711), 1913: (0.5573, 0.3504), 2010: (0.5424, 0.3527)}
PBS = [(164, 266), (1083, 1144)]     # o 1º take de lado inteiro; "E todas têm flacidez" até o "É porque" (38,16 s)
PB = PBS[1]
FILTRO_PB = "hue=s=0,eq=contrast=1.06"
W4, H4, W, H = 2160, 3840, 1080, 1920
# os planos, um atrás do outro: (primeiro quadro, quadro depois do último, k, altura do rosto no quadro). Recorte do 4K
# de 18k × 32k px (k 120: o quadro inteiro; 100: 1,2x; 89: 1,35x), o rosto no meio da largura; None: como veio
AB, FE, A4 = 120, 100, 0.468         # o take longo de frente: aberto como veio, fechado 1,2x, o rosto a 46,8% da altura
PLANOS = [
    (0, 116, AB, None), (116, 164, FE, 0.466),       # gancho; "eu preciso te contar uma coisa" (3,90 s)
    (164, 266, AB, None),                            # 1º take de lado, como veio (em P&B)
    (266, 371, 100, 0.37), (371, 439, 89, 0.37),     # 2º take de lado, ela no meio; "mas aqui no consultório"
    (439, 601, AB, None),                            # "Vejo quem emagreceu bastante..." (1ª história)
    (601, 693, FE, A4),                              # "Vejo quem teve filho..." (2ª)
    (693, 838, AB, None),                            # "Vejo quem treinou pesado..." (3ª)
    (838, 910, FE, A4), (910, 970, AB, None),        # "Vejo quem pegou sol..." / "e não sabia que isso destrói..." (4ª)
    (970, 1083, FE, A4),                             # "E vejo também quem simplesmente herdou..." (5ª)
    (1083, 1144, 89, A4),                            # "E todas têm flacidez" (P&B)
    (1144, 1236, AB, None), (1236, 1288, FE, A4),    # "É porque a flacidez..." / "e sim sobre o que a pele viveu"
    (1288, 1439, AB, None), (1439, 1627, FE, A4),    # "E quando essa é a queixa..." / "Os bioestimuladores..."
    (1627, 1713, AB, None), (1713, 1820, FE, A4),    # "Mas a indicação..." / "Até porque nem toda flacidez..."
    (1820, 1913, AB, None),                          # "e nem toda flacidez depende da mesma abordagem"
    (1913, 2010, AB, None), (2010, QUADROS, FE, 0.3527),   # de perto; "o primeiro passo..." até o fim
]


def zoom(plano):
    return 1.0 if plano[3] is None else W4 / (18 * plano[2])


COR_TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
CODIFICAR = ["-c:v", "libx264", "-crf", "12", "-preset", "medium", "-g", "30", "-pix_fmt", "yuv420p", *COR_TAGS]


def quadros(arq):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


def recorte(a, k, alvo_y):
    """O recorte do 4K do plano que começa em a: largura 18k, altura 32k, o rosto do trecho no meio da largura e em
    alvo_y da altura."""
    if alvo_y is None:
        return ""
    rx, ry = ROSTO[max(c for c in ROSTO if c <= a)]
    cw, ch = 18 * k, 32 * k
    x = min(max(rx * W4 - cw / 2, 0), W4 - cw)
    y = min(max(ry * H4 - alvo_y * ch, 0), H4 - ch)
    return f"crop={cw}:{ch}:{round(x / 2) * 2}:{round(y / 2) * 2},"


def trecho(a, b, saida, corte=""):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(V / "original.mov"), "-vf",
                    f"fps={FPS},trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,{corte}scale={W}:{H}:flags=lanczos,"
                    "setsar=1,format=yuv420p", "-an", *CODIFICAR, str(saida)], check=True)


def main():
    assert PLANOS[0][0] == 0 and PLANOS[-1][1] == QUADROS
    assert all(p[1] == q[0] for p, q in zip(PLANOS, PLANOS[1:])), "os planos têm que ser seguidos"
    for a, b, _, _ in PLANOS:
        assert not any(a < c < b for c in CORTES), f"o plano {a}–{b} atravessa um corte dela"
    assert all(any(c == p[0] for p in PLANOS) for c in CORTES[:-1]), "todo corte dela tem que trocar de plano"
    tmp = Path(tempfile.mkdtemp(prefix="fl-trechos-", dir=str(V)))
    partes = [tmp / f"{i:02d}.mp4" for i in range(len(PLANOS))]
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda ip: trecho(ip[1][0], ip[1][1], partes[ip[0]], recorte(ip[1][0], ip[1][2], ip[1][3])),
                    enumerate(PLANOS)))
    for a, b, k, alvo in PLANOS:
        print(f"  quadros {a}–{b - 1}: {(W4 / (18 * k)) if alvo else 1:.2f}x {recorte(a, k, alvo)[:-1] or '(como veio)'}")
    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{s.name}'\n" for s in partes))
    juntos = tmp / "juntos.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(juntos)],
                   check=True)
    if quadros(juntos) != QUADROS:
        raise SystemExit(f"os trechos juntos deram {quadros(juntos)} quadros, esperava {QUADROS}")
    # P&B; o último quadro dela repetido até o fim do cartão (debaixo dele)
    quando = "+".join(f"between(n,{a},{b - 1})" for a, b in PBS)
    vf = (f"[0:v]split[c][p];[p]{FILTRO_PB}[pb];[c][pb]overlay=enable='{quando}',"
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
    print(f"ok: {saida} ({nq} quadros; P&B nos quadros {PBS}; {len(PLANOS)} planos; o último dela é o {QUADROS - 1})")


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
