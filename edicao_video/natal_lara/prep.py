"""Junta os 5 takes do Drive (4K 120 fps, iPhone) cortando as sobras -> base.mov 1080x1920, 30 fps.
uso: python3 prep.py <pasta_dos_MOV> <saida.mov>"""
import os, subprocess, sys
src, out = sys.argv[1], sys.argv[2]
CLIPS = [("IMG_7515", 0.70, 5.15),   # gancho: "e se o seu presente de Natal..."
         ("IMG_7531", 1.30, 7.60),   # "não é sorteio... pacote de 5 aulas..."
         ("IMG_7535", 0.55, 4.70),   # "pacote de 10 aulas... mais 3"
         ("IMG_7542", 1.65, 9.40),   # "repetir o exame dia 15... marcação até dia 7"
         ("IMG_7545", 1.10, 5.72)]   # "entre em contato..."
inputs, fc, vl = [], [], []
for k, (n, a, b) in enumerate(CLIPS):
    inputs += ["-i", os.path.join(src, n + ".MOV")]
    d = b - a
    fc.append(f"[{k}:v:0]trim=start={a}:end={b},setpts=PTS-STARTPTS,fps=30,scale=1080:1920:flags=lanczos,format=yuv420p[v{k}]")
    fc.append(f"[{k}:a:0]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,aresample=48000,"
              f"afade=t=in:d=0.015,afade=t=out:st={d - 0.015:.3f}:d=0.015[a{k}]")
    vl.append(f"[v{k}][a{k}]")
fc.append("".join(vl) + f"concat=n={len(CLIPS)}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "pcm_s16le", out], check=True)
print("ok", out)
