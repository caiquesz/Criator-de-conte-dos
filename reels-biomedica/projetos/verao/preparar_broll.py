"""Os vídeos de verão da tela dividida (3ª versão do "Verão"): cada trecho cortado na hora, no tamanho do painel de
cima (1080×CORTE), a 30 quadros/s e com o número exato de quadros da janela em que aparece.

Uso: python3 preparar_broll.py   (na pasta do projeto; lê assets/broll-orig/, escreve assets/broll/, os dois fora do git)

Origem: Mixkit (mixkit.co), "Stock Video Free License": uso comercial livre, crédito não obrigatório. Baixe de novo com
  curl -o assets/broll-orig/ID.mp4 https://assets.mixkit.co/videos/ID/ID-1080.mp4
Só cenas sem rosto reconhecível (paisagem, piscina, mulher de costas ou contra a luz): é anúncio de clínica estética e
nenhuma pessoa de banco de imagem pode parecer paciente ou "antes".
"""
import subprocess
from pathlib import Path

AQUI = Path(__file__).parent
ORIG = AQUI / "assets" / "broll-orig"
SAIDA = AQUI / "assets" / "broll"
FPS = 30
CORTE = 880                      # altura do painel de cima (montar_plano.py usa a mesma)
# cada vídeo começa a tocar PRE quadros antes de aparecer (o painel ainda invisível): no 1º render da 3ª versão o
# primeiro quadro de dois deles não carregou a tempo e saiu uma faixa preta no alto (13,57 e 24,37 s)
PRE = 3

# nome: (id no Mixkit, o que é, início no original (s), centro do recorte (fração da largura), quadros na tela)
# os quadros saem das janelas do montar_plano.py (DIVIDIDAS): [0,133), [407,536), [731,871), [871,905), [1545,1711)
CLIPES = {
    "praia-abertura": (1564, "praia de areia branca com coqueiros", 0.5, 0.50, 133),
    "saida-de-praia": (1012, "mulher de saída de praia branca, de costas, andando para as pedras", 3.0, 0.52, 129),
    "dia-de-praia": (44378, "voo baixo sobre as ondas, chegando na praia", 1.2, 0.50, 140),
    "dia-de-piscina": (4434, "piscina azul num dia de sol", 3.0, 0.50, 34),
    "verao-vivido": (1114, "mulher entrando no mar contra a luz, de costas, cabelo ao vento", 6.0, 0.48, 166),
}


def quadros(arq):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    for nome, (mid, desc, ini, cx, n) in CLIPES.items():
        orig = ORIG / f"{mid}.mp4"
        cw = round(1080 * 1080 / CORTE / 2) * 2                 # recorte do 1920×1080 com a proporção do painel
        x = min(max(round(cx * 1920 - cw / 2), 0), 1920 - cw)
        arq = SAIDA / f"{nome}.mp4"
        n += PRE
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ini - PRE / FPS:.4f}", "-i", str(orig), "-an",
                        "-vf", f"fps={FPS},crop={cw}:1080:{x}:0,scale=1080:{CORTE}:flags=lanczos,setsar=1,format=yuv420p",
                        "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-g", "15",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                        "-movflags", "+faststart", str(arq)], check=True)
        q = quadros(arq)
        assert q == n, f"{nome}: {q} quadros, esperava {n}"
        print(f"ok: {arq.name} ({n} quadros, Mixkit {mid}: {desc})")


if __name__ == "__main__":
    main()
