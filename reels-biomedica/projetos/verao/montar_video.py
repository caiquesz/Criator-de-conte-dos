"""Vídeo-base do "Verão": o vídeo como veio (cor original, sem color grade), com o zoom só na abertura, o trecho de
drama em preto e branco, sem a tela do CapCut no fim e com o último quadro parado por CAUDA quadros para a assinatura.

Uso: python3 montar_video.py   (na pasta do projeto; lê o 4K de assets/video/original.mov)
Escreve assets/video/base.mp4 com QUADROS + CAUDA quadros e o som do original junto (o HyperFrames pede som no vídeo)
e assets/video/voz.wav: o som do original amostra por amostra até o fim da fala, mais silêncio (a mixagem lê a voz dali).

27/11: a cliente pediu a estética do "Posso pesar o clima?" (projetos/pesar-o-clima, o último aprovado). Como lá:
  - zoom só na abertura, enquanto o título está na tela (até 4,33 s, na pausa depois de "esperando pelo verão"): um
    recorte fixo do 4K com o rosto à direita (centro a 70% da largura e 31% da altura, 27% da largura) e o título à
    esquerda; a luz quente cobre a volta para o enquadramento original;
  - P&B numa frase de peso, entrando e saindo por luz quente: "ou um dia de piscina acaba virando motivo de
    preocupação." (29,00–31,93 s);
  - a assinatura entra sozinha depois da última palavra e fica 1,1 s: o vídeo acaba 0,18 s depois da fala (65,18 s) e
    em seguida vem a tela preta do CapCut (65,37 s, muda), que sai; o último quadro fica parado mais CAUDA quadros.
O rosto foi medido com o YuNet a 2 quadros/s: estável no vídeo todo (centro x 0,45, y 0,40, largura 0,155; sem zooms
da própria cliente); na abertura ela anda um pouco de lado (x de 0,39 a 0,45, média 0,431).
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).parent
V = AQUI / "assets" / "video"
sys.path.insert(0, str(AQUI.parent.parent.parent / "reels-imobiliaria" / "scripts"))
from mixar import TAXA, pcm  # noqa: E402

FPS = 30
QUADROS = 1961                       # 65,367 s: depois disso, a tela do CapCut
CAUDA = 33                           # o último quadro parado, para a assinatura (total 1994 quadros, 66,467 s)
PB = (870, 958)                      # quadros do P&B (29,00 a 31,93 s)
FILTRO_PB = "hue=s=0,eq=contrast=1.06"
W4, H4 = 2160, 3840
ABERTURA = 130                       # quadros 0–129: até 4,33 s
ROSTO = (0.431, 0.395, 0.150)        # rosto dela na abertura (centro x, y e largura, fração), média de 0–4,3 s
ALVO = (0.70, 0.31, 0.27)            # onde fica no recorte (o "pesar" usou o da referência: 0,69 / 0,31 / 0,28)
FIM_VOZ = 65.367                     # o som do original até aqui (a tela do CapCut é muda)


def janela_abertura():
    fx, fy, fw = ROSTO
    ax, ay, aw = ALVO
    z = aw / fw
    cw, ch = round(W4 / z / 2) * 2, round(H4 / z / 2) * 2
    x = min(max(fx * W4 - ax * cw, 0), W4 - cw)
    y = min(max(fy * H4 - ay * ch, 0), H4 - ch)
    return z, cw, ch, round(x / 2) * 2, round(y / 2) * 2


def quadros(arq):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


def main():
    z, cw, ch, x, y = janela_abertura()
    print(f"  abertura (quadros 0–{ABERTURA - 1}): zoom {z:.2f}x, recorte {cw}×{ch} em ({x}, {y}) do 4K")
    a, b = PB
    vf = (f"fps={FPS},split[f][z];[f]scale=1080:1920:flags=lanczos,setsar=1[base];"
          f"[z]crop={cw}:{ch}:{x}:{y},scale=1080:1920:flags=lanczos,setsar=1[zoom];"
          f"[base][zoom]overlay=enable='lt(n,{ABERTURA})',trim=end_frame={QUADROS},setpts=PTS-STARTPTS,"
          f"split[c][p];[p]{FILTRO_PB}[pb];[c][pb]overlay=enable='between(n,{a},{b - 1})',"
          f"tpad=stop_mode=clone:stop={CAUDA},format=yuv420p")
    total = QUADROS + CAUDA
    saida = V / "base.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(V / "original.mov"),
                    "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "14",
                    "-preset", "slow", "-g", "30", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-colorspace", "bt709", "-color_range", "tv", "-af", "apad", "-c:a", "aac", "-b:a", "256k",
                    "-t", f"{total / FPS:.4f}", "-movflags", "+faststart", str(saida)], check=True)
    n = quadros(saida)
    if n != total:
        raise SystemExit(f"o vídeo saiu com {n} quadros, esperava {total}")
    # a voz: o som do original sem tocar em nada até o fim da fala, e silêncio depois (a tela do CapCut é muda)
    orig = pcm(V / "original.mov")
    corte = int(FIM_VOZ * TAXA)
    voz = np.zeros((round(total / FPS * TAXA), 2), np.float32)
    voz[:corte] = orig[:corte]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(TAXA), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le",
                    str(V / "voz.wav")], input=voz.tobytes(), check=True)
    assert np.array_equal(pcm(V / "voz.wav")[:corte], orig[:corte]), "a voz tem que sair idêntica ao original"
    print(f"ok: {saida} ({n} quadros; zoom só na abertura; P&B nos quadros {a}–{b - 1}; "
          f"último quadro parado nos {CAUDA} do fim) e voz.wav (o original até {FIM_VOZ} s + silêncio)")


if __name__ == "__main__":
    main()
