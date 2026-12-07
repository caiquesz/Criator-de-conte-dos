"""Motion final da Dra. Nádia Resende (cartão de fim dos vídeos dela, 07/12): refaz os arquivos que o index.html usa.

Uso: python3 preparar.py   (na pasta do projeto)

Entradas (fora do git, ficam em assets/):
  - assets/marca/logo-original.png: a logo que o Caique mandou (PNG 6250x6250, fundo transparente, dourada);
  - assets/video/higgsfield-original.mp4: a foto dela (blazer vinho andando entre os quadros) animada no Higgsfield
    (Seedance 2.5, 5 s, 9:16, 1080p, partindo de assets/fotos/foto-9x16.jpg: ela termina o passo, vira para a câmera e
    sorri). Para gerar de novo: o prompt está no fim deste arquivo.
Saídas:
  - assets/marca/logo.png, logo-nr.png, logo-nome.png, logo-sub.png: a logo cortada (monograma, nome, subtítulo), na
    mesma largura, para entrarem em tempos diferentes;
  - assets/papel.jpg: o papel off-white com grão e fibras (o fundo dos posts dela);
  - assets/video/nadia.mp4: o clipe em 30 quadros/s, 10% mais lento (5,5 s, o tempo do cartão), com interpolação de
    movimento, em 8 bits (o Chrome não abre H.264 de 10 bits, que é o que o Higgsfield entrega);
  - assets/sfx/lapis.mp3: o risco da caneta no manuscrito (sintetizado, ../../../reels-imobiliaria/scripts/som_lapis.py).

Fontes: a Dra. usa Perandory (o título) e Biro Script Plus (o manuscrito), as duas pagas; aqui entram as livres mais
parecidas: Playfair Display 400 comprimida a 86% no título e Nothing You Could Do no manuscrito (Montserrat nos
contatos, como o "DRA. NÁDIA RESENDE" dos posts). Com os arquivos licenciados, troque os @font-face do index.html.
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

AQUI = Path(__file__).parent
A = AQUI / "assets"
ESCALA_LOGO = 0.38
DURACAO = 5.5


def logo():
    im = Image.open(A / "marca" / "logo-original.png")
    al = np.array(im)[:, :, 3]
    xs = np.where(al.max(0) > 10)[0]
    linhas = (al > 10).any(1)
    faixas, ini = [], None
    for y, v in enumerate(linhas):
        if v and ini is None:
            ini = y
        if not v and ini is not None:
            faixas.append((ini, y - 1))
            ini = None
    (y_nr, _), (y_nome, _), (y_sub, _) = faixas[:3]
    x0, x1 = xs[0], xs[-1] + 1
    y_fim = faixas[2][1]

    def peca(a, b, nome):
        p = im.crop((x0 - 20, a - 20, x1 + 20, b + 21))
        p = p.resize((round(p.width * ESCALA_LOGO), round(p.height * ESCALA_LOGO)), Image.LANCZOS)
        p.save(A / "marca" / nome)
        print(f"  {nome}: {p.size}, topo {round((a - y_nr) * ESCALA_LOGO)} px abaixo do monograma")

    peca(y_nr, y_fim, "logo.png")
    peca(y_nr, faixas[0][1], "logo-nr.png")
    peca(y_nome, faixas[1][1], "logo-nome.png")
    peca(y_sub, y_fim, "logo-sub.png")


def papel():
    rng = np.random.default_rng(7)
    W, H = 1080, 1920
    base = np.array([244, 240, 234], float)

    def ruido(passo, amp):
        n = rng.normal(0, 1, (H // passo + 2, W // passo + 2))
        img = Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
        return (np.array(img, float) / 255 - 0.5) * amp

    t = ruido(1, 7) + ruido(3, 5) + ruido(24, 6) + ruido(140, 7)
    f = np.zeros((H, W))
    for _ in range(500):
        x, y = rng.integers(0, W), rng.integers(0, H)
        L, ang = rng.integers(8, 40), rng.uniform(0, np.pi)
        for k in range(L):
            xx, yy = int(x + k * np.cos(ang)), int(y + k * np.sin(ang))
            if 0 <= xx < W and 0 <= yy < H:
                f[yy, xx] += 1
    f = np.array(Image.fromarray((f * 60).clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.8)), float) / 255
    arr = (base[None, None, :] + t[:, :, None] - f[:, :, None] * 6).clip(0, 255).astype("uint8")
    Image.fromarray(arr).save(A / "papel.jpg", quality=92)
    print("  papel.jpg")


def video():
    ent = A / "video" / "higgsfield-original.mp4"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ent)],
                               capture_output=True, text=True).stdout)
    fator = DURACAO / dur * 1.02          # 2% a mais: a interpolação perde um ou dois quadros no fim
    saida = A / "video" / "nadia.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ent), "-vf",
                    f"setpts=PTS*{fator:.4f},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,format=yuv420p",
                    "-an", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-movflags", "+faststart", str(saida)], check=True)
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_frames", "-of", "csv=p=0", str(saida)], capture_output=True, text=True).stdout)
    if n < round(DURACAO * 30):
        raise SystemExit(f"o clipe saiu com {n} quadros, o cartão pede {round(DURACAO * 30)}")
    print(f"  nadia.mp4: {n} quadros")


def lapis():
    subprocess.run(["python3", str(AQUI / ".." / ".." / ".." / "reels-imobiliaria" / "scripts" / "som_lapis.py"),
                    str(AQUI), "0.9"], check=True)


if __name__ == "__main__":
    logo()
    papel()
    video()
    lapis()

# Prompt do Higgsfield (generate_video, model auto -> seedance_2_5, mode omni_reference, 9:16, 5 s, 1080p, sem áudio,
# a foto como start_image; 80 créditos):
# "Subtle, realistic cinematic motion starting exactly from this photo. Static locked-off camera, no zoom, no pan. The
# woman in the burgundy suit stays in the same place in the frame: she slowly finishes her step, then turns her head a
# little more toward the camera with a soft, confident smile; her hair moves gently. Keep her face, identity, body,
# outfit, the white tablet in her hand, the two abstract paintings and the soft editorial photo look exactly the same.
# Natural light, no new objects, no text, no logos."
