"""Junta os 5 takes do Drive (4K 120 fps, iPhone) cortando as sobras -> base.mov 1080x1920, 30 fps, já na velocidade SPEED.
Cada take vira um número inteiro de quadros (vídeo e áudio com a mesma duração), então os cortes caem em quadros exatos.
uso: python3 prep.py <pasta_dos_MOV> <saida.mov>"""
import os, subprocess, sys

FPS = 30
SPEED = 1.1          # cliente pediu o vídeo em 1.1x (imagem e fala; o tom da voz não muda)
CLIPS = [("IMG_7515", 0.70, 5.15),   # gancho: "e se o seu presente de Natal..."
         ("IMG_7531", 1.30, 7.60),   # "não é sorteio... pacote de 5 aulas..."
         ("IMG_7535", 0.55, 4.70),   # "pacote de 10 aulas... mais 3"
         ("IMG_7542", 1.65, 9.40),   # "repetir o exame dia 15... marcação até dia 7"
         ("IMG_7545", 1.10, 5.72)]   # "entre em contato..."


def clip_frames():
    """quadros de cada take na base (usado também pelo timeline.py)"""
    return [round((b - a) / SPEED * FPS) for _, a, b in CLIPS]


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    inputs, fc, vl = [], [], []
    for k, ((n, a, b), nf) in enumerate(zip(CLIPS, clip_frames())):
        inputs += ["-i", os.path.join(src, n + ".MOV")]
        d = nf / FPS
        # acelera a partir dos 120 fps do bruto (imagem continua fluida) e fecha em nf quadros
        fc.append(f"[{k}:v:0]trim=start={a}:end={b},setpts=(PTS-STARTPTS)/{SPEED},fps={FPS},tpad=stop_mode=clone:stop=3,"
                  f"trim=end_frame={nf},scale=1080:1920:flags=lanczos,format=yuv420p[v{k}]")
        fc.append(f"[{k}:a:0]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,atempo={SPEED},aresample=48000,apad,atrim=end={d:.6f},"
                  f"afade=t=in:d=0.015,afade=t=out:st={d - 0.015:.4f}:d=0.015[a{k}]")
        vl.append(f"[v{k}][a{k}]")
    fc.append("".join(vl) + f"concat=n={len(CLIPS)}:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "pcm_s16le", out],
                   check=True)
    print("ok", out, clip_frames(), sum(clip_frames()), "quadros")
