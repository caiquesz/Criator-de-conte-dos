"""Motion final da Dra. Nádia Resende (cartão de fim dos vídeos dela, 07/12): refaz os arquivos que o index.html usa.

Uso: python3 preparar.py   (na pasta do projeto)

Entradas (fora do git, ficam em assets/):
  - assets/fotos/foto.jpg: a foto dela que o Caique mandou (blazer vinho andando entre os quadros, 1718x2576);
  - assets/marca/logo-original.png: a logo (PNG 6250x6250, fundo transparente, dourada).
Saídas:
  - assets/fotos/foto-9x16.jpg e foto-fundo.jpg: o recorte 9:16 da foto e o fundo do cartão, desfocado (menos no rosto,
    mais atrás do texto). A foto fica parada: na 1ª versão eu animei ela andando no Higgsfield e o Caique recusou ("não
    era pra mexer na Nádia"; "mantenha a imagem do jeito que tava e só anime os escritos");
  - assets/marca/logo.png, logo-nr.png, logo-nome.png, logo-sub.png: a logo cortada (monograma, nome, subtítulo), na
    mesma largura, para entrarem em tempos diferentes;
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


def foto():
    im = Image.open(A / "fotos" / "foto.jpg").convert("RGB")
    w, h = im.size
    cw = round(h * 9 / 16)
    x0 = 48                                   # ela no meio do quadro
    c = im.crop((x0, 0, x0 + cw, h)).resize((1080, 1920), Image.LANCZOS)
    c.save(A / "fotos" / "foto-9x16.jpg", quality=95)
    pad = 80

    def desfoque(r):
        grande = c.resize((1080 + 2 * pad, 1920 + 2 * pad))
        grande.paste(c, (pad, pad))
        return np.array(grande.filter(ImageFilter.GaussianBlur(r)).crop((pad, pad, pad + 1080, pad + 1920)), float)

    leve, forte = desfoque(5), desfoque(14)
    m = np.clip((np.arange(1920)[:, None, None] - 560) / 260, 0, 1)   # o rosto vai até ~560 px
    Image.fromarray((leve * (1 - m) + forte * m).clip(0, 255).astype("uint8")).save(A / "fotos" / "foto-fundo.jpg", quality=93)
    print("  foto-9x16.jpg, foto-fundo.jpg")


def lapis():
    subprocess.run(["python3", str(AQUI / ".." / ".." / ".." / "reels-imobiliaria" / "scripts" / "som_lapis.py"),
                    str(AQUI), "0.9"], check=True)


if __name__ == "__main__":
    foto()
    logo()
    lapis()
