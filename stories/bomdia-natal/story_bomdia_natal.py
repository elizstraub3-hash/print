"""Story motion de bom dia: 'Corre, ainda dá tempo de planejar e impressionar ela no Natal ou na virada'
+ 'Solitários a partir de R$ 999 no PIX'. Foto do ensaio no cetim (anel-04, Drive, pixels nativos, só recorte).
Texto no alto, sobre o cetim, nunca encostando no anel (anel a partir de y~1250)."""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *

D = '/home/user/print/stories/bomdia-natal/'
W, H, FPS, DUR = 1080, 1920, 30, 10.0
INK = (58, 45, 34); BR = (118, 88, 38)
IV = np.array([246, 242, 234], np.float32)
PREV = sys.argv[1:]

ph = Image.open('/home/user/print/serena-classico/fotos/anel-04.png').convert('RGB').crop((3, 0, 1083, 1448))
TOP = H - ph.height
blur = ph.resize((int(1080 * 1.4), int(1448 * 1.4)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30)).crop((216, 0, 1296, 1920))
bga = np.asarray(blur, np.float32) * 0.85 + IV * 0.15
full = bga.copy(); full[TOP:] = np.asarray(ph, np.float32)
yy = np.arange(H, dtype=np.float32)[:, None, None]
mm = np.clip((yy - TOP) / 220, 0, 1); mm = mm * mm * (3 - 2 * mm)
base = bga * (1 - mm) + full * mm
veil = np.clip(1 - (yy - 200) / 1000, 0, 1) ** 1.3 * 0.55          # véu claro atrás do texto
base = base * (1 - veil) + IV * veil
SRC = Image.fromarray(base.astype(np.uint8))


def L(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]
def sh(lay_bb, blur=6, alpha=0.25):
    lay, bb = lay_bb; a = lay.getchannel('A'); s = Image.new('RGBA', lay.size, (70, 50, 20, 0)); s.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(s, (0, 3)); o.alpha_composite(lay); return o, bb


LAY = []
a = L(); y = C(a, solid_text('BOM DIA! CORRE,', caps_font(48, 600), INK, 8), 250); LAY.append((a, 0.3))
b = L(); y = C(b, sh(gold_text('ainda dá tempo', script_font(162))), y + 6); LAY.append((b, 0.9))
c = L(); y = C(c, solid_text('DE PLANEJAR E IMPRESSIONAR ELA', caps_font(40, 600), INK, 4), y + 20)
y = C(c, solid_text('NO NATAL OU NA VIRADA', caps_font(40, 600), INK, 4), y + 14); LAY.append((c, 1.8))
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).line([(W / 2 - 55, y + 34), (W / 2 + 55, y + 34)], fill=255, width=3); c.alpha_composite(gold_fill(m))
d = L(); y2 = C(d, solid_text('Solitários a partir de', sans(38, 500), PARCEL_COLOR), y + 70)
y2 = C(d, solid_text('R$ 999 no PIX', sans(78, 700), PRICE_COLOR), y2 + 10)
y2 = C(d, solid_text('OURO 18K · GARANTIA VITALÍCIA', caps_font(30, 600), BR, 4), y2 + 18); LAY.append((d, 2.8))
e = L(); t = solid_text('CHAME NO DIRECT', caps_font(36, 700), BR, 5); w, h = ink_size(t)
box = [W / 2 - w / 2 - 50, y2 + 34, W / 2 + w / 2 + 50, y2 + 34 + h + 46]
mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).rounded_rectangle(box, radius=(h + 46) // 2, fill=255)
pl = Image.new('RGBA', (W, H), (255, 253, 249, 0)); pl.putalpha(mk.point(lambda v: int(v * 0.95))); e.alpha_composite(pl)
fr = Image.new('L', (W, H), 0); ImageDraw.Draw(fr).rounded_rectangle(box, radius=(h + 46) // 2, outline=255, width=3); e.alpha_composite(gold_fill(fr))
paste(e, t, W / 2, y2 + 34 + 23, anchor='center'); LAY.append((e, 3.6))
print('texto termina em y', box[3], '| foto começa em y', TOP)
LA = [(np.asarray(l, np.float32), t0) for l, t0 in LAY]


def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


def frame(t):
    z = 1.0 + 0.04 * t / DUR; cw, ch = W / z, H / z
    f = np.asarray(SRC.crop(((W - cw) / 2, H - ch, (W + cw) / 2, H)).resize((W, H), Image.LANCZOS), np.float32) if z > 1.0005 else base.copy()
    for arr, t0 in LA:
        k = ease((t - t0) / 0.8)
        if k <= 0: continue
        lay = np.roll(arr, int(round((1 - k) * 18)), axis=0); al = lay[..., 3:4] / 255 * k
        f = f * (1 - al) + lay[..., :3] * al
    return np.clip(f, 0, 255).astype(np.uint8)


Image.fromarray(frame(DUR - 0.1)).save(D + 'story-bom-dia-natal-virada.jpg', quality=100, subsampling=0)
if PREV: sys.exit()
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', D + 'story-bom-dia-natal-virada.mp4'], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)): enc.stdin.write(frame(n / FPS).tobytes())
enc.stdin.close(); enc.wait(); print('ok')
