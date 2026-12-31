"""Transcreve takes com faster-whisper (palavra a palavra).
uso: python3 -I transcribe.py <pasta_dos_takes> <saida.json> [padrao_glob] [modelo]
saida: {"IMG_0001": [{"w": "palavra", "s": 0.12, "e": 0.40}, ...], ...}
"""
import sys, os, glob, json, subprocess
import numpy as np
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
pat = sys.argv[3] if len(sys.argv) > 3 else "*.MOV"
model_name = sys.argv[4] if len(sys.argv) > 4 else "large-v3"
model = WhisperModel(model_name, device="cpu", compute_type="int8")
res = json.load(open(out)) if os.path.exists(out) else {}
for f in sorted(glob.glob(os.path.join(src, pat))):
    take = os.path.splitext(os.path.basename(f))[0]
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    segs, info = model.transcribe(np.frombuffer(pcm, np.float32), language="pt", word_timestamps=True, vad_filter=False, beam_size=5)
    words = []
    for sg in segs:
        for w in sg.words or []:
            words.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)})
    res[take] = words
    print(take, f"{info.duration:.2f}s |", " ".join(f"{i}:{w['w']}" for i, w in enumerate(words)), flush=True)
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=0)
