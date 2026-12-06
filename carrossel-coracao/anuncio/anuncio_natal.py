"""Anúncio Coração · versão NATAL (06/12/2026). Mesmos vídeos de antes, chamada nova ACIMA da área do botão do WhatsApp
(regra 10 do padrão): Story y~880-1040 (entre o texto e o anel) · Reels y~760-920 (some no cartão final)."""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/user/print')
from shimmer_style import sans

D = '/home/user/print/carrossel-coracao/'
W, H, FPS = 1080, 1920, 30
EMO = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)


def emoji(ch, size):
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((round(im.width * size / im.height), size), Image.LANCZOS)


def pill(base, text, emo, y, size, color):
    f = sans(size, 700); d = ImageDraw.Draw(base)
    bb = d.textbbox((0, 0), text, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    e = emoji(emo, int(th * 1.15)); gap = 12; total = tw + gap + e.width
    padx, pady = 34, 20; x0 = (W - total) / 2
    box = [x0 - padx, y, x0 + total + padx, y + th + 2 * pady]
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(box, radius=26, fill=(255, 255, 255, 240))
    base.alpha_composite(sh)
    d.text((x0 - bb[0], y + pady - bb[1]), text, font=f, fill=color)
    base.alpha_composite(e, (int(x0 + tw + gap), int(y + pady + th / 2 - e.height / 2)))
    return box[3]


def overlay(y):
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    y = pill(o, 'Pedido de casamento no Natal?', '🎄', y, 50, (20, 20, 20))
    pill(o, 'Clique no botão abaixo', '👇', y + 10, 40, (110, 82, 34))
    return o


def render(src, out, y, t_on, t_off):
    ov = overlay(y); ov.save(out.replace('.mp4', '-overlay.png'))
    A = np.asarray(ov, np.float32); al = A[..., 3:4] / 255; rgb = A[..., :3]
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src]))
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p',
                            '-c:a', 'copy', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
        k = min(max((t - t_on) / 0.4, 0), 1) * min(max((t_off - t) / 0.3, 0), 1)
        if k > 0: f = f * (1 - al * k) + rgb * al * k
        enc.stdin.write(f.astype(np.uint8).tobytes())
        if n in (int(12 * FPS),): Image.fromarray(f.astype(np.uint8)).save(out.replace('.mp4', '-previa.jpg'), quality=92)
        n += 1
    enc.stdin.close(); enc.wait(); print(out, n / FPS, dur)


render(D + 'trafego/story-trafego-coracao.mp4', D + 'anuncio/story-anuncio-coracao-natal.mp4', 885, 0.6, 99)
render('/home/user/print/reels/coracao/reels-anel-coracao.mp4', D + 'anuncio/reels-anuncio-coracao-natal.mp4', 770, 0.6, 15.7)
