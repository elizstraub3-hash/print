"""Versões em vídeo (8 s) dos Stories de Natal: a arte pronta + neve caindo suave por cima.
A neve não passa sobre o texto nem sobre o anel (só nas laterais e nas faixas livres)."""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = '/home/user/print/stories/natal-dez/'
W, H, FPS, DUR = 1080, 1920, 30, 8.0
# (arquivo, zonas proibidas para a neve: (x0,y0,x1,y1))
JOBS = [('story-1-presente-de-natal', [(120, 380, 960, 1780)]),
        ('story-2-presenteie-com-facilidade', [(120, 380, 960, 1780)]),
        ('story-3-serena-foto', [(150, 200, 930, 1750)]),
        ('story-4-serena-ainda-da-tempo', [(80, 380, 1000, 1780)]),
        ('story-5-obrigada', [(120, 380, 960, 1780)]),
        ('story-6-feliz-natal', [(100, 380, 980, 1780)])]


def run(name, avoid, seed):
    base = np.asarray(Image.open(D + name + '.jpg').convert('RGB'), np.float32)
    rng = np.random.default_rng(seed); N = 170
    F = np.c_[rng.uniform(0, W, N), rng.uniform(0, H, N), rng.uniform(1.8, 5.0, N), rng.uniform(45, 120, N), rng.uniform(0, 6.28, N)]
    def frame(t):
        m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
        for x0, y0, r, v, ph in F:
            y = (y0 + v * t) % H; x = x0 + 16 * np.sin(t * 0.8 + ph)
            if any(a <= x <= c and b <= y <= e for a, b, c, e in avoid): continue
            d.ellipse((x - r, y - r, x + r, y + r), fill=210)
        s = (np.asarray(m.filter(ImageFilter.GaussianBlur(1.3)), np.float32) / 255 * 0.55)[..., None]
        f = base * (1 - s) + np.array([252, 250, 244], np.float32) * s
        k = min(1, t / 0.6); f = f * k + base.mean() * 0 * (1 - k) if False else f * (0.15 + 0.85 * (1 - (1 - k) ** 3))
        return np.clip(f, 0, 255).astype(np.uint8)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '128k', D + name + '.mp4'], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)): enc.stdin.write(frame(n / FPS).tobytes())
    enc.stdin.close(); enc.wait(); print(name)

for i, (n, av) in enumerate(JOBS):
    if len(sys.argv) > 1 and sys.argv[1] not in n: continue
    run(n, av, 20 + i)
