"""Vídeo-base do "Preenchimento glúteo" (Dra. Nádia, 07/12), no estilo do "Verão" (6ª versão), que o Caique escolheu.

Uso: python3 montar_video.py   (na pasta do projeto; lê o 4K de assets/video/original.mov)
Escreve assets/video/base.mp4 (2362 quadros, o som do original junto: o HyperFrames pede som no vídeo).

O vídeo já chegou montado por ela, com música e vários ângulos: frontal (a maior parte), de lado, de perto e closes
da seringa e da bandeja (o último, de 74,83 s até o fim, fica para a assinatura). Medido: os takes frontais têm a
mesma luz e o mesmo tom (parede e mármore com menos de 5 de diferença), então nada de cor muda aqui.
Do "Verão": dentro dos takes frontais, planos aberto e fechado alternando por frase (recorte fixo de 1,3x do 4K,
rosto no meio), cada corte numa pausa medida na voz, e o P&B só em "100 ml é muito", fechado no rosto. Os takes de
outros ângulos e os closes ficam como ela mandou.

2ª versão (07/12, depois da amostra de estilos: "gostei muito dos números que contam; a estética pode manter a do Verão;
a única coisa que eu não gosto no Verão é o plano fechando por frase, o zoom e o chicote"; "o P&B pode ir numa frase
mais dramática, no 100 ml é muito ficou estranho"; "gostei muito da amostra de como você faria, só trocar as fontes"):
  - nenhum recorte: o vídeo fica com os cortes e enquadramentos dela; a única montagem é a da amostra, os closes da
    seringa dela (1671–1697 e 817–847) no lugar dos quadros 172–229, enquanto ela diz "é 50 ml é pouco";
  - P&B em "não conta a história toda" (43,47–45,03 s), que é o take de lado dela: entra e sai nos cortes dela.
3ª versão (07/12: "fixe as legendas em um lugar só, não quero que fiquem sambando"): com o texto sempre na mesma altura
(no peito dela), o "50 ML" ficaria em cima do mármore claro dos closes que eu tinha posto no "é 50 ml é pouco". Esses
closes meus saíram: o vídeo é o dela, inteiro, com os cortes e closes que ela montou, mais o P&B.
"""
import subprocess
import tempfile
from pathlib import Path


AQUI = Path(__file__).parent
V = AQUI / "assets" / "video"
FPS = 30
QUADROS = 2362
# trocas de ângulo do vídeo dela (analisar.py, quadro a quadro)
TAKES = [0, 230, 287, 304, 592, 667, 817, 850, 1048, 1115, 1304, 1351, 1671, 1698, 1731, 2245, QUADROS]
# (quadro de saída, quadro de origem): cada trecho vai até o seguinte. Os closes da seringa dela entram no "é 50 ml é
# pouco" (172–229, até o corte dela para o take de perto em 230), dois cortes secos, como na amostra "como eu faria"
MONTAGEM = [(0, 0)]                  # 3ª versão: o vídeo dela como veio (na 2ª: (172, 1671), (199, 817), (230, 230))
PB = (1304, 1351)                    # "não conta a história toda", o take de lado dela, de corte a corte
FILTRO_PB = "hue=s=0,eq=contrast=1.06"


def quadros(arq):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="preench-trechos-", dir=str(V)))
    bordas = [q for q, _ in MONTAGEM] + [QUADROS]
    ramos, saidas = [], []
    for k, ((a, o), b) in enumerate(zip(MONTAGEM, bordas[1:])):
        ramos.append(f"[s{k}]trim=start_frame={o}:end_frame={o + b - a},setpts=PTS-STARTPTS,"
                     f"scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p[o{k}]")
        saidas.append(tmp / f"trecho{k:02d}.mp4")
        print(f"  trecho {k} ({a / FPS:5.2f}–{b / FPS:5.2f} s): quadros {o}–{o + b - a - 1} do vídeo dela")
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
