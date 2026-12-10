"""Story 'Não seja o Grinch deste Natal' — só texto, sem a imagem do personagem (direitos autorais).
Fundo verde-noite + pattern da logo (mesmo dos trios), bolas desenhadas + PNG dos presentes na base, neve caindo.
Saídas: story-nao-seja-grinch.jpg (estático) e .mp4 (10 s, textos entram subindo, neve animada)."""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/print'); sys.path.insert(0, '/home/user/print/feed')
from shimmer_style import *
from story_nativo_lib import emoji
from natal_deco import hang, png

D = '/home/user/print/stories/natal-grinch/'
W, H, FPS, DUR = 1080, 1920, 30, 10.0
IVO = (246, 238, 222); SOFT = (214, 200, 176); GOLDC = (201, 168, 106)

yy = np.arange(H, dtype=np.float32)[:, None, None]; xx = np.arange(W, dtype=np.float32)[None, :, None]
k = np.clip(np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2) / 0.75, 0, 1) ** 1.2
base = np.array([22, 66, 52], np.float32) * (1 - k) + np.array([6, 26, 20], np.float32) * k
P = Image.open('/home/user/print/assets/pattern-logo.jpg').convert('L')
P = P.resize((round(P.width * H / P.height), H), Image.LANCZOS); P = P.crop(((P.width - W) // 2, 0, (P.width - W) // 2 + W, H))
pm = np.asarray(P, np.float32) / 255.0; pm = np.clip((pm.mean() - pm) * 3.0, 0, 1)[..., None]
base = base * (1 - pm * 0.10) + np.array(GOLDC, np.float32) * pm * 0.10
base = np.clip(base + np.random.default_rng(7).normal(0, 2.2, (H, W, 1)).astype(np.float32), 0, 255)
BGI = Image.fromarray(base.astype(np.uint8)).convert('RGBA')
# enfeites fixos (topo: bolas; base: pinheiro dos dois lados)
for x, l, r, kd in ((110, 330, 52, 'gold'), (230, 250, 38, 'red'), (335, 200, 28, 'gold'),
                    (W - 110, 340, 52, 'gold'), (W - 230, 245, 38, 'red'), (W - 335, 195, 28, 'gold')):
    hang(BGI, x, l, r, kd)
png(BGI, 'presentes', 470, W / 2, 1800)   # presentes na base, longe do texto
BG = np.asarray(BGI, np.float32)[..., :3]


def L(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]
def halo(lay_bb, blur=16, alpha=0.38):
    lay, bb = lay_bb; a = lay.getchannel('A'); g = Image.new('RGBA', lay.size, (*GOLDC, 0))
    g.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(g); o.alpha_composite(lay); return o, bb
def Cem(im, lay, y, em, esz):
    w, h = ink_size(lay); e = emoji(em, esz); x = W / 2 - (e.width + 16) / 2
    paste(im, lay, x, y, anchor='center'); im.alpha_composite(e, (int(x + w / 2 + 16), int(y + h / 2 - e.height / 2))); return y + h

LAY = []; y = 430
a = L(); y = C(a, solid_text('NÃO SEJA O', caps_font(56, 600), GOLDC, 10), y); LAY.append((a, 0.3))
b = L(); y = C(b, halo(gold_text('Grinch', script_font(270))), y + 6); LAY.append((b, 0.8))
c = L(); y = Cem(c, solid_text('DESTE NATAL', caps_font(56, 600), GOLDC, 10), y + 10, '💚', 58); LAY.append((c, 1.3))
y += 110
d = L(); y = C(d, solid_text('Ainda dá tempo de pedir', sans(50, 600), IVO), y) + 14
y = C(d, solid_text('a joia perfeita para quem você ama', sans(42, 500), SOFT), y); LAY.append((d, 2.2))
y += 80
e = L(); y = C(e, solid_text('10x sem juros · 10% off no PIX', sans(38, 500), SOFT), y) + 40
y = C(e, solid_text('WHATSAPP (41) 99944-1433', caps_font(34, 700), GOLDC, 6), y); LAY.append((e, 3.2))
print('texto termina em y', y)
LA = [(np.asarray(l, np.float32), t) for l, t in LAY]

rng = np.random.default_rng(5); NF = 140
FL = np.c_[rng.uniform(0, W, NF), rng.uniform(0, H, NF), rng.uniform(1.6, 4.6, NF), rng.uniform(40, 110, NF), rng.uniform(0, 6.28, NF)]
def snow(t):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for x0, y0, r, v, ph in FL:
        y_ = (y0 + v * t) % H; x_ = x0 + 14 * np.sin(t * 0.8 + ph)
        if 340 < y_ < 1820 and 120 < x_ < 960: continue          # sem neve sobre texto e presentes
        d.ellipse((x_ - r, y_ - r, x_ + r, y_ + r), fill=200)
    return (np.asarray(m.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255 * 0.4)[..., None]
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def frame(t):
    f = BG.copy(); s = snow(t); f = f * (1 - s) + np.array([250, 248, 240], np.float32) * s
    for arr, t0 in LA:
        k = ease((t - t0) / 0.8)
        if k <= 0: continue
        lay = np.roll(arr, int(round((1 - k) * 20)), axis=0); al = lay[..., 3:4] / 255 * k
        f = f * (1 - al) + lay[..., :3] * al
    return np.clip(f, 0, 255).astype(np.uint8)

Image.fromarray(frame(DUR)).save(D + 'story-nao-seja-grinch.jpg', quality=100, subsampling=0)
if len(sys.argv) > 1 and sys.argv[1] == 'so-imagem': sys.exit()
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
    '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '128k', D + 'story-nao-seja-grinch.mp4'], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)): enc.stdin.write(frame(n / FPS).tobytes())
enc.stdin.close(); enc.wait(); print('ok')
