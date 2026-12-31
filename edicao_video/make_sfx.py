"""Gera os SFX discretos usados nas legendas (click, pop, key1..4) em sfx/*.wav (48 kHz, estereo).
uso: python3 -I make_sfx.py"""
import os, wave
import numpy as np
SR = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")
rng = np.random.default_rng(7)


def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def env(n, a_ms, tau_ms):
    t = np.arange(n) / SR * 1000
    return np.minimum(1, t / max(a_ms, 1e-3)) * np.exp(-np.maximum(0, t - a_ms) / tau_ms)


def save(name, x, peak_db):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (peak_db / 20)
    fade = int(0.003 * SR); x[-fade:] *= np.linspace(1, 0, fade)
    y = (np.clip(np.stack([x, x], 1), -1, 1) * 32767).astype("<i2")
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())


os.makedirs(OUT, exist_ok=True)
# click: tique curto e seco (linha pequena)
n = int(0.035 * SR); t = np.arange(n) / SR
click = band(rng.standard_normal(n), 2500, 7000) * env(n, 0.3, 2.5) + 0.6 * np.sin(2 * np.pi * 1900 * t) * env(n, 0.2, 4)
save("click", click, -19)
# pop: bolha macia (palavra grande) - seno com queda rapida de tom
n = int(0.09 * SR); t = np.arange(n) / SR
f = 320 + 700 * np.exp(-t / 0.012)
pop = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 1.5, 22) + 0.15 * band(rng.standard_normal(n), 1500, 6000) * env(n, 0.2, 2)
save("pop", pop, -15)
# key1..4: tecla de teclado (texto digitado) - toque + batida, com variacao
for k in range(1, 5):
    n = int(0.06 * SR); t = np.arange(n) / SR
    hi = band(rng.standard_normal(n), 1800 + 300 * k, 7500) * env(n, 0.2, 3.5 + 0.5 * k)
    d2 = int((0.012 + 0.003 * k) * SR)
    hi2 = np.zeros(n); hi2[d2:] = 0.45 * band(rng.standard_normal(n - d2), 1200, 5000) * env(n - d2, 0.2, 3)
    thump = 0.5 * np.sin(2 * np.pi * (150 + 25 * k) * t) * env(n, 0.5, 9)
    save(f"key{k}", hi + hi2 + thump, -21 - 0.7 * k)
print("sfx ok:", sorted(os.listdir(OUT)))
