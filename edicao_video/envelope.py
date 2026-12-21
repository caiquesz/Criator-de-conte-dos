"""Envelope RMS (dB) + espectrograma com as palavras do whisper, para achar inicio/fim reais de fala e respiracoes.
uso: python3 -I envelope.py <take.MOV> <words.json> <saida.png> [t0 t1]"""
import sys, os, json, subprocess
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
p, wj, out = sys.argv[1:4]
take = os.path.splitext(os.path.basename(p))[0]
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                 capture_output=True).stdout, np.float32)
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0; t1 = float(sys.argv[5]) if len(sys.argv) > 5 else len(x) / 16000
x = x[int(t0 * 16000):int(t1 * 16000)]
hop = 160; n = len(x) // hop
rms = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-6)
fig, ax = plt.subplots(2, 1, figsize=(max(10, (t1 - t0) * 3.2), 6), sharex=True)
ax[0].specgram(x, NFFT=512, Fs=16000, noverlap=384, cmap="magma", xextent=(t0, t1), vmin=-120)
ax[0].set_ylim(0, 8000)
ax[1].plot(t0 + np.arange(n) * hop / 16000, rms, lw=0.8); ax[1].set_ylim(-80, -5); ax[1].grid(alpha=.3)
ax[1].set_xticks(np.arange(np.floor(t0 * 10) / 10, t1, 0.1), minor=True); ax[1].grid(which="minor", alpha=.12)
for i, w in enumerate(json.load(open(wj)).get(take, [])):
    if w["e"] < t0 or w["s"] > t1: continue
    for a in ax: a.axvline(w["s"], color="lime", lw=.6)
    ax[1].text(w["s"], -10 - 6 * (i % 3), f"{i}:{w['w']}", fontsize=8, color="green")
plt.tight_layout(); plt.savefig(out, dpi=70)
