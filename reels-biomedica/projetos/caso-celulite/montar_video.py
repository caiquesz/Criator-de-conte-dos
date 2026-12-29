"""Vídeo-base do "Caso celulite" (Dra. Nádia, 29/12: a paciente de 21 anos, com as fotos e o vídeo do procedimento).

Uso: python3 montar_video.py   (na pasta do projeto; lê o 4K de assets/video/original.mov)
Escreve assets/video/base.mp4 (os 1406 quadros dela, o último repetido até TOTAL, escondido debaixo do cartão de fim;
o som do original junto: o HyperFrames pede som no vídeo) e assets/video/voz.wav (o som do original amostra por
amostra, com silêncio até o fim do cartão: a mixagem lê a voz dali).

Chegou pela página com o tema "Caso de paciente", sem destaque, observação nem música; as três fotos (o antes, a
marcação e o depois) e o vídeo do procedimento vieram pelo chat ("essas são as fotos para você adicionar"). Ela
**sentada** no sofá claro (blusa creme sem manga, calça florida, iPad), de frente, em 8 trechos emendados com corte
seco (medidos quadro a quadro: diferença entre quadros > 4x a mediana em volta). Exportado a 16,67 quadros/s (o
`novo_projeto.sh` passa para 30). A cor é a do vídeo dela.

- **2ª versão ("no começo, até lá pelos 20 segundos, faltou algo pra chamar a atenção, alguma imagem do paciente"; "pra
  prender a pessoa do começo até o final"):** as imagens da paciente entram já no começo (montar_plano.py; na 3ª, o
  gancho é o par no alto, com ela embaixo: a foto em tela cheia sem ela ficou "muito exposto"); os planos de baixo das imagens ficam abertos, e o "o que somou muito no
  resultado" fecha a 1,35x na pausa da música, abrindo no "Olha esse depois".
- **Planos** (o padrão do "Flacidez" v2): cada trecho entre dois cortes tem o seu enquadramento, recortado do 4K com o
  rosto no meio da largura e na mesma altura do plano aberto (aberto como veio, fechado 1,2x, 1,35x só no P&B); todo
  corte dela abre um plano novo. Onde entra uma foto no alto, o plano é o aberto (a cabeça dela fica abaixo da faixa).
- **P&B na fala da paciente** ("Nádia, eu sei que eu sou nova, mas as celulites me incomodam muito"), como uma
  lembrança: entra seco no "Nádia" com o plano a 1,35x e sai no corte para o "E eu já entendi na hora".
- O cartão de fim (motion final) é o mesmo dos outros vídeos dela: `preparar_midia.py` o tira da entrega do
  "Flacidez" v2 (o render do projeto motion-final se perdeu no reinício do ambiente, e a foto dele também).
"""
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).parent
V = AQUI / "assets" / "video"
FPS = 30
QUADROS = 1406                       # os quadros dela (46,87 s)
MOTION_Q = 1394                      # o cartão começa a entrar aqui (46,47 s; ela termina "sua" em 46,32 s)
MOTION_QUADROS = 153                 # o cartão já inteiro (do 0,417 s dele até o fim: 5,1 s)
MOTION_INI = MOTION_Q / FPS
MOTION_DUR = MOTION_QUADROS / FPS
TOTAL = MOTION_Q + MOTION_QUADROS    # 1547 quadros, 51,57 s
TAKES = [0, 286, 522, 587, 754, 842, 1057, 1172, QUADROS]   # os cortes secos dela (medidos quadro a quadro)
CORTES = TAKES
# o rosto (YuNet, mediana de cada trecho): centro (fração da largura, fração da altura)
ROSTO = {0: (0.4748, 0.459), 286: (0.4843, 0.457), 522: (0.4822, 0.4679), 587: (0.4804, 0.4547),
         754: (0.4739, 0.4569), 842: (0.473, 0.4582), 1057: (0.4832, 0.4587), 1172: (0.488, 0.4602)}
PBS = [(132, 249)]                   # "Nádia, eu sei que eu sou nova, mas as celulites me incomodam muito" (4,40–8,30 s)
FILTRO_PB = "hue=s=0,eq=contrast=1.06"
W4, H4, W, H = 2160, 3840, 1080, 1920
# os planos, um atrás do outro: (primeiro quadro, quadro depois do último, k, altura do rosto no quadro). Recorte do 4K
# de 18k × 32k px (k 120: o quadro inteiro; 100: 1,2x; 89: 1,35x), o rosto no meio da largura; None: como veio
AB, FE, FORTE = 120, 100, 89
PLANOS = [
    (0, 132, AB, None),               # "Essa paciente tem 21 anos." (o par no alto) / "Ela chegou até o consultório e me disse"
    (132, 249, FORTE, "rosto"),       # a fala da paciente, em P&B
    (249, 286, AB, None),             # "E eu já entendi na hora."
    (286, 345, FE, "rosto"),          # "A queixa dela é uma das mais comuns"
    (345, 522, AB, None),             # (debaixo do procedimento e da marcação)
    (522, 587, AB, None),             # "Essa foto é o antes do procedimento." (a foto do antes no alto)
    (587, 656, FE, "rosto"),          # "O que a gente fez é simples de explicar."
    (656, 754, AB, None),             # (debaixo do procedimento: "Subcisão para soltar os septos...")
    (754, 842, AB, None),             # (debaixo do procedimento de perto: "e bioestimulador de colágeno...")
    (842, 963, FE, "rosto"),          # "Durante o tratamento, ela também passou por um processo de emagrecimento,"
    (963, 1029, FORTE, "rosto"),      # "o que somou muito no resultado." (a pausa da música; fecha mais)
    (1029, 1057, AB, None),           # "Olha esse depois." (abre com o depois no alto e a batida voltando)
    (1057, 1172, AB, None),           # "A diferença é gritante e ela tem apenas 21 anos." (o par no alto)
    (1172, 1249, FE, "rosto"),        # "Então, se você acha que é nova demais para isso,"
    (1249, 1314, AB, None),           # "não é. Me conta a sua queixa no Direct"
    (1314, QUADROS, FE, "rosto"),     # "e a próxima avaliação pode ser a sua." (o cartão entra por cima)
]


def zoom(plano):
    return 1.0 if plano[3] is None else W4 / (18 * plano[2])


COR_TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
CODIFICAR = ["-c:v", "libx264", "-crf", "12", "-preset", "medium", "-g", "30", "-pix_fmt", "yuv420p", *COR_TAGS]


def quadros(arq):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


def recorte(a, k, alvo):
    """O recorte do 4K do plano que começa em a: largura 18k, altura 32k, o rosto do trecho no meio da largura e na
    mesma altura em que ele está no plano aberto."""
    if alvo is None:
        return ""
    rx, ry = ROSTO[max(c for c in ROSTO if c <= a)]
    cw, ch = 18 * k, 32 * k
    x = min(max(rx * W4 - cw / 2, 0), W4 - cw)
    y = min(max(ry * H4 - ry * ch, 0), H4 - ch)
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
    tmp = Path(tempfile.mkdtemp(prefix="cc-trechos-", dir=str(V)))
    partes = [tmp / f"{i:02d}.mp4" for i in range(len(PLANOS))]
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda ip: trecho(ip[1][0], ip[1][1], partes[ip[0]], recorte(ip[1][0], ip[1][2], ip[1][3])),
                    enumerate(PLANOS)))
    for a, b, k, alvo in PLANOS:
        print(f"  quadros {a}–{b - 1}: {zoom((a, b, k, alvo)):.2f}x {recorte(a, k, alvo)[:-1] or '(como veio)'}")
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
    print(f"ok: {saida} ({nq} quadros; P&B nos quadros {PBS}; {len(PLANOS)} planos; o último dela é o {QUADROS - 1})")


def voz():
    """A voz: o som do original sem mudar uma amostra, e silêncio até o fim do cartão."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(V / "original.mov"), "-filter_complex",
                    "[0:a]apad", "-t", f"{TOTAL / FPS:.4f}", "-c:a", "pcm_f32le", str(V / "voz.wav")], check=True)


if __name__ == "__main__":
    main()
