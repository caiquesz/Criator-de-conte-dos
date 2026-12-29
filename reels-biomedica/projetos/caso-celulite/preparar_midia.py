"""Prepara o que entra por cima do vídeo dela no "Caso celulite": os recortes das fotos, o trecho do vídeo do
procedimento, o cartão de fim e os sons que faltam.

Uso: python3 preparar_midia.py [--conferir]   (na pasta do projeto, depois do novo_projeto.sh)

Entradas (fora do git: fotos de paciente ficam só aqui e na página de envio):
  - fotos-originais/antes.jpg (IMG_2514, o antes, top vinho), marcacao.jpg (IMG_2512, a marcação da subcisão a lápis
    branco, top vermelho) e depois.jpg (IMG_2515, o depois, fundo cinza): do iPhone, em Display P3;
  - assets/broll-orig/procedimento.mp4: o vídeo do procedimento (1280x720 girado, 28 s; as mãos de luva preta com a
    seringa junto da marcação, sem rosto nenhum);
  - MOTION_FONTE: a entrega do "Flacidez" v2 (o cartão de fim dela está nos últimos 5,5 s, a partir de 72,55 s).
Saídas:
  - assets/fotos/*.jpg: em sRGB, cada recorte no tamanho (2x) do lugar em que entra, o glúteo inteiro com folga dos
    quatro lados; o par e as metades do gancho na mesma escala de corpo (a largura do quadril igual nos dois lados);
  - assets/broll/proc-*.mp4: três trechos do vídeo (PROCS), em 1080x1920 a 30 quadros/s;
  - assets/video/motion-final.mp4: o cartão já inteiro (do 0,417 s dele em diante; antes disso ele está entrando por
    cima do vídeo do Flacidez), sem som; os sons dele entram como efeitos no plano;
  - assets/sfx/: impacto e brilho (sintetizados), o lápis do cartão, sparkle e click-soft da biblioteca.
Com --conferir, uma folha com cada recorte em renders/conferir-fotos.jpg.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageOps

AQUI = Path(__file__).parent
SCRIPTS = AQUI.parent.parent.parent / "reels-imobiliaria" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from preparar_fotos import para_srgb  # noqa: E402

ORIG = AQUI / "fotos-originais"
FOTOS = AQUI / "assets" / "fotos"
SFX = AQUI / "assets" / "sfx"
BIB = Path.home() / ".claude" / "skills" / "media-use" / "audio" / "assets" / "sfx"
MOTION_FONTE = Path("/tmp/claude-0/s/207164010701/scratchpad/motion/flacidez-v2-esparso.mp4")
COR_TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]

# o corpo em cada foto (px da foto já em pé): o quadril (x0, x1) e o glúteo (y0, y1), medidos na foto
CORPO = {"antes": ((216, 1412), (560, 1450)), "marcacao": ((239, 1527), (1178, 2171)),
         "depois": ((214, 1635), (327, 1229))}
# os lugares: (largura, altura) na tela
UNICA = (700, 560)                   # retrato largo: o antes (foto em pé) cabe com folga embaixo e dos lados
PAR_L, PAR_A = 498, 540
CHEIA = (1080, 1920)
# o gancho (2ª versão): o antes em cima, o depois embaixo, o fio entre os dois. A divisão fica abaixo do meio para a
# legenda (Y_TEXTO 1240) cair nas costas do depois, acima da calcinha e da logo dela
PILHA_A, PILHA_D = (1080, 1096), (1080, 820)
# a escala do corpo no par: o depois no menor zoom que cobre o lado; o antes com o quadril da mesma largura na tela
S_PAR_D = max(PAR_L / 1856, PAR_A / 1831)
QUADRIL = {k: v[0][1] - v[0][0] for k, v in CORPO.items()}
S_PAR_A = S_PAR_D * QUADRIL["depois"] / QUADRIL["antes"]
# no gancho, o antes no menor zoom que cobre a metade (a foto em pé é a mais justa na largura) e o depois na mesma escala
S_PILHA_A = max(PILHA_A[0] / 1512, PILHA_A[1] / 2016)
S_PILHA_D = S_PILHA_A * QUADRIL["antes"] / QUADRIL["depois"]
# (saída, foto, lugar, escala foto→tela ou None para o menor zoom que cobre o lugar, deslocamento do centro (fração))
RECORTES = [
    ("unica-antes", "antes", UNICA, None, (0, 0)),
    ("unica-depois", "depois", UNICA, None, (0, 0.02)),
    ("par-antes", "antes", (PAR_L, PAR_A), S_PAR_A, (0, 0)),
    ("par-depois", "depois", (PAR_L, PAR_A), S_PAR_D, (0, 0)),
    ("cheia-marcacao", "marcacao", CHEIA, None, (0, 0)),
    ("pilha-antes", "antes", PILHA_A, S_PILHA_A, (0, 0)),
    ("pilha-depois", "depois", PILHA_D, S_PILHA_D, (0, -0.06)),     # encostado no alto da foto (as costas)
]
# os trechos do vídeo do procedimento (s do arquivo): a mão com a seringa chegando perto da marcação em cada um
PROCS = {"proc-consultorio": (15.0, 16.9), "proc-subcisao": (8.5, 11.85), "proc-bio": (4.0, 7.0)}
PRE = 6                                      # quadros antes do trecho (o vídeo carrega a tempo)
MOTION_Q0, MOTION_N = 2189, 153              # quadros do cartão já inteiro na entrega do Flacidez v2 (72,967 s em diante)


def foto(nome):
    with Image.open(ORIG / f"{nome}.jpg") as im:
        return para_srgb(ImageOps.exif_transpose(im)).convert("RGB")


def recortar(saida, nome, lugar, escala, desloca):
    im = foto(nome)
    lw, la = lugar
    s = escala or max(lw / im.width, la / im.height)
    cw, ch = lw / s, la / s
    (x0, x1), (y0, y1) = CORPO[nome]
    cx = (x0 + x1) / 2 + desloca[0] * im.width
    cy = (y0 + y1) / 2 + desloca[1] * im.height
    x = min(max(cx - cw / 2, 0), im.width - cw)
    y = min(max(cy - ch / 2, 0), im.height - ch)
    folga = (round((x0 - x) * s), round((x + cw - x1) * s), round((y0 - y) * s), round((y + ch - y1) * s))
    assert cw <= im.width + 0.5 and ch <= im.height + 0.5, f"{saida}: o lugar pede mais foto do que há"
    assert min(folga) >= 10, f"{saida}: o glúteo encosta na borda (folga esq/dir/cima/baixo {folga} px)"
    im.crop((round(x), round(y), round(x + cw), round(y + ch))).resize((2 * lw, 2 * la), Image.LANCZOS).save(
        FOTOS / f"{saida}.jpg", "JPEG", quality=93)
    print(f"  {saida}: escala {s:.3f}, recorte {round(cw)}x{round(ch)} em ({round(x)}, {round(y)}); "
          f"folga do glúteo esq/dir/cima/baixo {folga} px")


def procedimento():
    destino = AQUI / "assets" / "broll"
    destino.mkdir(parents=True, exist_ok=True)
    for nome, (t0, t1) in PROCS.items():
        ini = t0 - PRE / 30
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ini:.4f}", "-i", str(AQUI / "assets" / "broll-orig" / "procedimento.mp4"),
                        "-t", f"{t1 - ini + 0.2:.4f}", "-vf", "fps=30,scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p",
                        "-an", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-g", "15", *COR_TAGS,
                        "-movflags", "+faststart", str(destino / f"{nome}.mp4")], check=True)


def motion():
    """O cartão de fim, quadro a quadro da entrega do Flacidez v2 (só os quadros em que ele já cobre a tela inteira)."""
    t0 = 72.0                                       # busca exata; o quadro 0 da saída é o 2160 da entrega
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0}", "-i", str(MOTION_FONTE), "-vf",
                    f"select='between(n,{MOTION_Q0 - 2160},{MOTION_Q0 - 2160 + MOTION_N - 1})',setpts=N/30/TB",
                    "-an", "-r", "30", "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-g", "30",
                    "-pix_fmt", "yuv420p", *COR_TAGS, "-movflags", "+faststart",
                    str(AQUI / "assets" / "video" / "motion-final.mp4")], check=True)


def sons():
    for nome in ("impacto", "brilho"):
        subprocess.run(["python3", str(SCRIPTS / "sfx_sintetizar.py"), nome, str(SFX / f"{nome}.mp3")], check=True)
    subprocess.run(["python3", str(SCRIPTS / "som_lapis.py"), str(AQUI)], check=True)
    for nome in ("sparkle", "click-soft"):
        subprocess.run(["cp", str(BIB / f"{nome}.mp3"), str(SFX / f"{nome}.mp3")], check=True)


def conferir():
    ims = [Image.open(FOTOS / f"{r[0]}.jpg") for r in RECORTES]
    a = 600
    ims = [im.resize((round(im.width * a / im.height), a)) for im in ims]
    folha = Image.new("RGB", (sum(i.width for i in ims) + 20 * len(ims), a), "black")
    x = 0
    for im in ims:
        folha.paste(im, (x, 0))
        x += im.width + 20
    (AQUI / "renders").mkdir(exist_ok=True)
    folha.save(AQUI / "renders" / "conferir-fotos.jpg", quality=85)


def main():
    FOTOS.mkdir(parents=True, exist_ok=True)
    for r in RECORTES:
        recortar(*r)
    if "--conferir" in sys.argv:
        conferir()
        return
    procedimento()
    motion()
    sons()
    print("ok: fotos em assets/fotos, procedimento em assets/broll, cartão em assets/video/motion-final.mp4, sons")


if __name__ == "__main__":
    main()
