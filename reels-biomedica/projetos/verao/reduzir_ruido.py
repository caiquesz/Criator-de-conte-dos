"""Reduz o ruído da rua do "Verão" sem mexer na voz da Nádia.

Uso: python3 reduzir_ruido.py   (na pasta do projeto, depois do montar_video.py; lê assets/video/voz.wav e escreve
     assets/video/voz-limpa.wav, que o plano usa como "video_original": a mixagem lê a voz dali)

27/11: "você pode reduzir os ruídos da rua, mas sem alterar nada na voz da Nádia". Medido:
  - o ruído é grave: o ronco do trânsito abaixo de ~130 Hz, quase no nível da fala ali (a fala só 5–10 dB acima),
    crescendo de −61 para −40 dB entre 18 e 30 s (um carro passando); na faixa da voz (150–1200 Hz) a fala fica
    23–29 dB acima do ruído;
  - a voz dela nunca desce abaixo de ~176 Hz (altura medida no vídeo todo: 1% mais grave 176 Hz, 5% 195 Hz, mediana
    232 Hz): nada da voz fica abaixo de 150 Hz.
Então:
  1. um passa-altas de fase linear (zero abaixo de 90 Hz, transição suave até 140 Hz, plano acima de 150 Hz): tira o
     ronco e não encosta na voz (acima de 150 Hz o ganho é 1,0000);
  2. nos silêncios entre as falas (sem voz: a faixa de 150–4000 Hz a menos de 9 dB acima do fundo, com 60 ms de folga
     antes e 150 ms depois de cada trecho de voz), o que sobra do ruído desce 10 dB, com transições de 30 ms. Dentro
     das falas o ganho é 1: a voz sai exatamente como veio (só sem o ronco abaixo de 150 Hz).
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parent.parent.parent / "reels-imobiliaria" / "scripts"))
from mixar import TAXA, pcm  # noqa: E402

CORTE = (90.0, 140.0)          # zero abaixo, transição de cosseno, plano acima (Hz); verificado plano de 150 Hz para cima
N_FIR = 16383                  # ~2,9 Hz de resolução: transição limpa e fase linear
PAUSA_DB = -10.0
LIMIAR_DB = 9.0                # acima do fundo, na faixa da voz, é voz
ANTES, DEPOIS = 0.06, 0.15     # folga em volta de cada trecho de voz (s)
RAMPA = 0.03
QUADRO = 0.01


def passa_altas(x):
    n = N_FIR
    f = np.fft.rfftfreq(n, 1 / TAXA)
    a, b = CORTE
    g = np.clip((f - a) / (b - a), 0, 1)
    g = 0.5 - 0.5 * np.cos(np.pi * g)
    h = np.fft.irfft(g, n)
    h = np.roll(h, n // 2) * np.blackman(n)
    nfft = 1 << int(np.ceil(np.log2(len(x) + n)))
    H = np.fft.rfft(h, nfft)
    y = np.empty_like(x)
    for c in range(x.shape[1]):
        y[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], nfft) * H, nfft)[n // 2:n // 2 + len(x)]
    return y, h


def mascara_voz(x):
    """True onde há voz (quadros de 10 ms), com folga antes e depois."""
    m = x.mean(1)
    X = np.fft.rfft(m)
    f = np.fft.rfftfreq(len(m), 1 / TAXA)
    v = np.fft.irfft(X * ((f >= 150) & (f <= 4000)), len(m))
    J = int(QUADRO * TAXA)
    e = 10 * np.log10(np.array([(v[i:i + J] ** 2).mean() for i in range(0, len(v) - J + 1, J)]) + 1e-20)
    fundo = np.percentile(e[e > -150], 10)
    voz = e > fundo + LIMIAR_DB
    a, b = int(ANTES / QUADRO), int(DEPOIS / QUADRO)
    largo = voz.copy()
    for k in np.nonzero(voz)[0]:
        largo[max(0, k - a):k + b + 1] = True
    return np.repeat(largo, J)[:len(m)], fundo


def main():
    x = pcm(AQUI / "assets" / "video" / "voz.wav").astype(np.float64)
    y, h = passa_altas(x)
    voz, fundo = mascara_voz(y)
    voz = np.pad(voz, (0, len(y) - len(voz)), constant_values=False)
    alvo = np.where(voz, 1.0, 10 ** (PAUSA_DB / 20))
    # suaviza as viradas (rampas de 30 ms), sem nunca baixar dentro da voz
    k = int(RAMPA * TAXA)
    janela = np.hanning(2 * k + 1); janela /= janela.sum()
    ganho = np.convolve(np.pad(alvo, k, mode="edge"), janela, "valid")
    ganho = np.where(voz, 1.0, np.minimum(ganho, 1.0))
    z = y * ganho[:, None]
    # conferências: o filtro é plano (ganho 1) acima de 150 Hz, e dentro da voz só ele atuou
    resp = np.abs(np.fft.rfft(h, 1 << 18)); fr = np.fft.rfftfreq(1 << 18, 1 / TAXA)
    banda = (fr >= 150) & (fr <= 20000)
    desvio = 20 * np.log10(resp[banda].max()), 20 * np.log10(resp[banda].min())
    assert max(abs(desvio[0]), abs(desvio[1])) < 0.01, f"o filtro mexe na faixa da voz: {desvio}"
    assert np.array_equal(z[voz], y[voz]), "dentro da voz o ganho tem que ser 1"
    arq = AQUI / "assets" / "video" / "voz-limpa.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(TAXA), "-ac", str(x.shape[1]), "-i", "-",
                    "-c:a", "pcm_f32le", str(arq)], input=z.astype(np.float32).tobytes(), check=True)
    print(f"ok: {arq.name}: sem o ronco abaixo de {CORTE[1]:.0f} Hz (de 150 Hz para cima, ganho entre {desvio[1]:+.4f} e "
          f"{desvio[0]:+.4f} dB); {(~voz).mean() * 100:.0f}% do tempo sem voz, ali o ruído {PAUSA_DB:+.0f} dB "
          f"(fundo da faixa da voz {fundo:.1f} dB)")


if __name__ == "__main__":
    main()
