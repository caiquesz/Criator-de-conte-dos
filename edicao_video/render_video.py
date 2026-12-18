"""Monta o video LIMPO (sem legendas/SFX) a partir de um EDL.

uso: python3 -I render_video.py <edl.py> <base_dir> <saida_clean.mp4> <timeline.json>

EDL (arquivo python):
  SRC_DIR   pasta dos takes, relativa a base_dir
  SPEED     velocidade da narracao (1.0 ou 1.1); o tom da voz e mantido (atempo)
  FPS       30
  W, H      opcional, padrao 1080x1920
  AUDIO     [(take, entrada, saida, ganho_dB[, fade_s])]  trechos da narracao, em ordem (cortes de respiracao)
  SHOTS     {indice_do_trecho: [(offset_no_trecho_s, take, entrada_s, zoom, opts), ...]}
            trecho sem SHOTS -> usa o video do proprio take da narracao (A-roll).
            zoom: Z0 = (1.0, 1.0, 0.0, 1.0, "lin", (cx, cy)) -> so o 1o valor (zoom fixo) e usado.
            opts: {"speed": f} multiplica a velocidade do trecho; RT = {"speed": 1/SPEED} -> b-roll em tempo real.
  O b-roll e sempre mudo: o audio vem so da narracao.
"""
import sys, os, json, glob, subprocess, importlib.util, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np

SR = 48000


def load_edl(path):
    spec = importlib.util.spec_from_file_location("edl", os.path.abspath(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def find_src(base, src_dir, take):
    for ext in (".MOV", ".mov", ".MP4", ".mp4", ".m4v"):
        p = os.path.join(base, src_dir, take + ext)
        if os.path.exists(p):
            return p
    g = glob.glob(os.path.join(base, src_dir, take + ".*"))
    if g:
        return g[0]
    raise FileNotFoundError(take)


def duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


def read_audio(path, t0, dur, speed=1.0):
    """audio float32 estereo 48k de [t0, t0+dur] do take, acelerado por atempo (tom mantido)."""
    af = [f"atempo={speed}"] if abs(speed - 1.0) > 1e-6 else []
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{max(0, t0):.4f}", "-t", f"{dur:.4f}", "-i", path, "-vn"]
    if af:
        cmd += ["-af", ",".join(af)]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, 2).copy()


def piece(src, vin, n, factor, zoom, W, H, FPS, out):
    z = zoom[0] if zoom else 1.0
    cx, cy = (zoom[5] if zoom and len(zoom) > 5 else (0.5, 0.5))
    vf = [f"setpts=(PTS-STARTPTS)/{factor}", f"fps={FPS}",
          f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos", f"crop={W}:{H}"]
    if z > 1.0001:
        vf += [f"crop=iw/{z}:ih/{z}:(iw-ow)*{cx}:(ih-oh)*{cy}", f"scale={W}:{H}:flags=lanczos"]
    vf += ["setsar=1", "tpad=stop_mode=clone:stop_duration=10", "format=yuv420p"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{vin:.4f}", "-i", src, "-an", "-vf", ",".join(vf),
                    "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "10",
                    "-r", str(FPS), "-video_track_timescale", "15360", out], check=True)


def main():
    edl = load_edl(sys.argv[1]); base = sys.argv[2]; out = sys.argv[3]; tl_path = sys.argv[4]
    SPEED = getattr(edl, "SPEED", 1.0); FPS = getattr(edl, "FPS", 30)
    W, H = getattr(edl, "W", 1080), getattr(edl, "H", 1920)
    SHOTS = getattr(edl, "SHOTS", {}) or {}
    tmp = tempfile.mkdtemp(prefix="rv_", dir=os.path.dirname(os.path.abspath(out)) or ".")
    segs, jobs, t = [], [], 0
    for i, a in enumerate(edl.AUDIO):
        take, a_in, a_out = a[0], a[1], a[2]
        nf = int(round((a_out - a_in) / SPEED * FPS))
        segs.append(dict(take=take, a_in=a_in, a_out=a_out, gain=a[3], fade=a[4] if len(a) > 4 else 0.02,
                         start_f=t, nf=nf))
        shots = SHOTS.get(i) or [(0.0, take, None, None, None)]
        for k, (off, src, vin, zoom, opts) in enumerate(shots):
            f0 = int(round(off * FPS)); f1 = int(round(shots[k + 1][0] * FPS)) if k + 1 < len(shots) else nf
            f1 = min(f1, nf)
            if f1 <= f0:
                continue
            factor = SPEED * ((opts or {}).get("speed", 1.0))
            if vin is None:  # A-roll: video do proprio take, sincronizado com a voz
                vin = a_in + off * SPEED
            p = find_src(base, edl.SRC_DIR, src)
            need = vin + (f1 - f0) / FPS * factor
            warn = "  !! TAKE ACABA ANTES (congela) %.2f > %.2f" % (need, duration(p)) if need > duration(p) + 0.02 else ""
            print(f"seg{i} shot{k} {src}@{vin:.2f} frames={f1 - f0}{warn}", flush=True)
            jobs.append((len(jobs), p, vin, f1 - f0, factor, zoom, os.path.join(tmp, f"p{len(jobs):04d}.mp4")))
        t += nf
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda j: piece(j[1], j[2], j[3], j[4], j[5], W, H, FPS, j[6]), jobs))
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{j[6]}'\n" for j in jobs))
    vid = os.path.join(tmp, "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    # audio da narracao
    chunks = []
    for sg in segs:
        n = int(round(sg["nf"] / FPS * SR))
        x = read_audio(find_src(base, edl.SRC_DIR, sg["take"]), sg["a_in"], sg["a_out"] - sg["a_in"], SPEED)
        x = x[:n] if len(x) >= n else np.vstack([x, np.zeros((n - len(x), 2), np.float32)])
        x = x * (10 ** (sg["gain"] / 20))
        fd = int(sg["fade"] * SR)
        if fd > 0:
            r = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fd))[:, None]
            x[:fd] *= r; x[-fd:] *= r[::-1]
        chunks.append(x.astype(np.float32))
    aud = np.vstack(chunks)
    raw = os.path.join(tmp, "audio.f32")
    aud.tofile(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "pcm_s24le", out + ".mov"], check=True)
    # .mp4 limpo: video copiado + audio sem perdas guardado ao lado (.mov) para o finalize
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".mov", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", out],
                   check=True)
    total = t
    json.dump(dict(fps=FPS, speed=SPEED, total_f=total, segments=segs, master_audio=out + ".mov"),
              open(tl_path, "w"), indent=1)
    shutil.rmtree(tmp)
    print(f"VIDEO DONE {total / FPS:.1f} s")


if __name__ == "__main__":
    main()
