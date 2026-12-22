"""Os vídeos da Boca Rosa no "Caso Boca Rosa": cada trecho cortado no tamanho da caixa em que aparece, a 30 quadros/s e
com o número exato de quadros que fica na tela (mais PRE no começo).

Uso: python3 preparar_clipes.py [--conferir]   (na pasta do projeto; lê assets/broll-orig/, escreve assets/broll/, os
dois fora do git; --conferir faz uma folha com o 1º, o do meio e o último quadro de cada um no rascunho)

Os três vídeos vieram pelo chat (22/12), 720×1280: "tela" (gravação de tela: ela na piscina de biquíni de onça, 60
quadros/s, sem texto), "insta-1" (de biquíni branco num quarto claro; do 3 s em diante tem a marca de outro
profissional no alto, que fica fora do recorte) e "insta-2" (o post de outro médico: na praia, a aplicação e o
resultado, com legendas queimadas a ~980–1010 px de altura). Regra dele: **só trechos mostrando o glúteo dela**; nada
do outro médico, da aplicação, da marca d'água nem das legendas queimadas (os recortes param acima delas).
"""
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).parent
ORIG = AQUI / "assets" / "broll-orig"
SAIDA = AQUI / "assets" / "broll"
FPS = 30
PRE = 3                          # quadros a mais no começo (o vídeo começa a tocar antes de aparecer)

# nome: (arquivo, início (s), velocidade, centro do recorte (x, y em px do 720×1280), largura do recorte,
#        tamanho de saída (l, a), quadros na tela, o que é)
CLIPES = {
    # tela dividida do gancho (o painel de cima, 1080×840, esfumando no vídeo dela)
    "div-praia": ("insta-2", 2.30, 1.0, (360, 690), 720, (1080, 840), 100, "na praia, de costas (acima da legenda)"),
    "div-piscina": ("tela", 2.20, 1.0, (360, 950), 720, (1080, 840), 65, "na piscina, andando de costas"),
    "div-quarto": ("insta-1", 4.00, 1.0, (400, 1000), 720, (1080, 840), 93, "no quarto, de costas"),
    # a abertura do quadro, em tela cheia (3ª versão): seis planos, um por tempo da música, alternando a piscina e o
    # quarto, em velocidade normal (os da 2ª, em câmera lenta, deixavam a entrada parada). No quarto, o recorte começa
    # abaixo da marca d'água; na piscina, nada da mão de outra pessoa (12,6–14,5 s) nem de frente
    "ab-1": ("tela", 10.95, 1.0, (360, 640), 720, (1080, 1920), 26, "na piscina, de lado, de perto"),
    "ab-2": ("insta-1", 12.20, 1.0, (400, 756), 590, (1080, 1920), 18, "no quarto, de costas"),
    "ab-3": ("tela", 11.95, 1.0, (360, 640), 720, (1080, 1920), 18, "na piscina, de costas, de perto"),
    "ab-4": ("insta-1", 14.30, 1.0, (400, 756), 590, (1080, 1920), 18, "no quarto, de costas, virando"),
    "ab-5": ("tela", 14.60, 1.0, (360, 640), 720, (1080, 1920), 18, "na piscina, de costas (a mão de outra pessoa sai em 14,55 s)"),
    "ab-6": ("insta-1", 16.20, 1.0, (400, 756), 590, (1080, 1920), 28, "no quarto, de lado"),
    # o par, lado a lado com um fio branco: o que projeta e o que sustenta; 3ª versão: no alto, acima da cabeça dela.
    # 4ª versão ("um está pegando uma bordinha branca; o que vem depois deu um corte no glúteo"): no quarto, de 11,6 s em
    # diante, quando ela já se afastou do batente branco da porta (até 11,3 s o glúteo encosta nele, x ~600) e o
    # recorte não pega a quina do armário; o resultado na clínica é o plano de longe (56–58 s), em que o glúteo inteiro
    # fica acima da legenda queimada (no de perto, 50–55 s, a legenda passa por cima da parte de baixo dele) e o médico
    # fica fora, à esquerda
    "par-projeta": ("insta-1", 11.60, 1.0, (300, 1040), 520, (438, 390), 121, "no quarto, de costas e virando"),
    "par-sustenta": ("insta-2", 56.00, 1.0, (375, 660), 360, (438, 390), 60, "na clínica, de costas, o resultado"),
    # a foto única de cantos arredondados, saindo do desfoque, devagar: de lado, com o glúteo inteiro na faixa
    "unica": ("insta-1", 17.90, 0.8, (360, 1030), 720, (660, 400), 118, "no quarto, de lado, virando"),
    # tela cheia esmaecendo: ela apertando o glúteo, inteiro no quadro (na faixa da 1ª versão ele ficava cortado ao meio)
    "cheia": ("tela", 14.98, 0.4, (360, 640), 720, (1080, 1920), 83, "na piscina, de costas, a mão dela no glúteo"),
}


def quadros(arq):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    for nome, (arq, ini, vel, (cx, cy), cw, (ow, oh), n, desc) in CLIPES.items():
        ch = round(cw * oh / ow / 2) * 2
        cw = round(cw / 2) * 2
        x = min(max(round(cx - cw / 2), 0), 720 - cw)
        y = min(max(round(cy - ch / 2), 0), 1280 - ch)
        n += PRE
        ss = max(ini - PRE / FPS * vel, 0)
        # a velocidade: os quadros do original espaçados por 1/vel (a 60 quadros/s, 0,5x ainda tem quadro novo a cada
        # quadro de saída); depois, 30 quadros/s
        vf = (f"setpts=(PTS-STARTPTS)/{vel},fps={FPS},crop={cw}:{ch}:{x}:{y},scale={ow}:{oh}:flags=lanczos,setsar=1,"
              "format=yuv420p")
        saida = SAIDA / f"{nome}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.4f}", "-i", str(ORIG / f"{arq}.mp4"), "-an", "-vf", vf,
                        "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-g", "15",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                        "-movflags", "+faststart", str(saida)], check=True)
        q = quadros(saida)
        assert q == n, f"{nome}: {q} quadros, esperava {n}"
        print(f"ok: {saida.name} ({n} quadros, {arq} {ini:.2f} s, {vel}x, recorte {cw}×{ch} em {x},{y}: {desc})")
    if "--conferir" in sys.argv:
        conferir()


def conferir():
    S = Path("/tmp/claude-0/-home-user-Criator-de-conte-dos/b4710c26-f76e-548d-a433-062b4c5d2969/scratchpad/br")
    imgs = []
    for nome, c in CLIPES.items():
        n = c[6] + PRE
        for k, q in enumerate((PRE, PRE + n // 2, n - 1)):
            png = S / f"cf-{nome}-{k}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SAIDA / f"{nome}.mp4"), "-vf",
                            f"select=eq(n\\,{q}),scale=-2:300", "-frames:v", "1", str(png)], check=True)
            imgs.append(png)
    from PIL import Image
    ims = [Image.open(p) for p in imgs]
    larg = max(sum(im.width for im in ims[i:i + 3]) for i in range(0, len(ims), 3))
    out = Image.new("RGB", (larg * 2 + 20, (len(ims) // 3 + 1) // 2 * 310), "white")
    for i in range(0, len(ims), 3):
        r = i // 3
        x0 = (r % 2) * (larg + 20)
        y0 = (r // 2) * 310
        x = x0
        for im in ims[i:i + 3]:
            out.paste(im, (x, y0))
            x += im.width + 4
    out.save(S / "clipes.jpg")
    print("folha:", S / "clipes.jpg")


if __name__ == "__main__":
    main()
