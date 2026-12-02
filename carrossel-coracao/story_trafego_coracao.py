"""Story motion para TRÁFEGO — Anel Coração (1080x1920, 15 s, 3 cenas com as 3 fotos da Eliz).
Fotos 1086x1448: recorte nativo 1080 de largura, encostadas embaixo (anel a partir de y~1150); topo = a própria foto desfocada
+ véu marfim suave. Logo oficial (só reduzida) fixa no alto. Texto entre y~300 e ~1080, nunca no anel.
Dados: moissanite coração · 20 pedras de 1,25 mm · ouro 18k · aprox. 2,7 g · R$ 2.999 (PIX R$ 2.699,10 · 10x R$ 299,90)."""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *

D = '/home/user/print/carrossel-coracao/'
W, H, FPS, DUR = 1080, 1920, 30, 15.0
INK = (58, 45, 34); BR = (118, 88, 38)
IV = np.array([250, 247, 241], np.float32)
yy = np.arange(H, dtype=np.float32)[:, None, None]


def bg(name):
    ph = Image.open(D + f'fotos/coracao-{name}.png').convert('RGB').crop((3, 0, 1083, 1448))
    top = H - ph.height
    blur = ph.resize((int(1080 * 1.4), int(1448 * 1.4)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30)).crop((216, 0, 1296, 1920))
    bga = np.asarray(blur, np.float32) * 0.85 + IV * 0.15
    full = bga.copy(); full[top:] = np.asarray(ph, np.float32)
    mm = np.clip((yy - top) / 260, 0, 1); mm = mm * mm * (3 - 2 * mm)
    b = bga * (1 - mm) + full * mm
    veil = np.clip(1 - (yy - 200) / 1000, 0, 1) ** 1.3 * 0.6
    return b * (1 - veil) + IV * veil


BG = [bg('capa'), bg('detalhe'), bg('oferta')]
CUTS = [5.0, 10.0]


def L(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]
def sh(lay_bb, blur=6, alpha=0.25):
    lay, bb = lay_bb; a = lay.getchannel('A'); s = Image.new('RGBA', lay.size, (70, 50, 20, 0)); s.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(s, (0, 3)); o.alpha_composite(lay); return o, bb
def pill(im, text, y):
    t = solid_text(text, caps_font(38, 700), BR, 5); tw, th = ink_size(t)
    box = [W / 2 - tw / 2 - 54, y, W / 2 + tw / 2 + 54, y + th + 50]
    mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).rounded_rectangle(box, radius=(th + 50) // 2, fill=255)
    pl = Image.new('RGBA', (W, H), (255, 253, 249, 0)); pl.putalpha(mk.point(lambda v: int(v * 0.96))); im.alpha_composite(pl)
    fr = Image.new('L', (W, H), 0); ImageDraw.Draw(fr).rounded_rectangle(box, radius=(th + 50) // 2, outline=255, width=3); im.alpha_composite(gold_fill(fr))
    paste(im, t, W / 2, y + 25, anchor='center'); return box[3]


LOGO = Image.open('/home/user/print/marca/logo-oficial.png').convert('RGBA')
LOGO = LOGO.resize((340, round(LOGO.height * 340 / LOGO.width)), Image.LANCZOS)
LG = L(); LG.alpha_composite(LOGO, ((W - LOGO.width) // 2, 170))
Y0 = 170 + LOGO.height + 80

# cena 1
S1 = []
a = L(); y = C(a, solid_text('ERA O QUE FALTAVA', caps_font(48, 600), INK, 8), Y0)
y = C(a, sh(gold_text('No dedo dela', script_font(190))), y + 4); S1.append((a, 0.3))
b = L(); y = C(b, solid_text('ANEL CORAÇÃO · OURO 18K', caps_font(36, 600), BR, 6), y + 60); S1.append((b, 1.3))
print('cena 1 até', y)
# cena 2
S2 = []
a = L(); an = solid_text('ANEL', caps_font(48, 600), INK, 10); co = sh(gold_text('Coração', script_font(200)))
ys = Y0 + ink_size(an)[1] + 4
C(a, an, ys + int(ink_size(co)[1] * 0.30) - ink_size(an)[1] - 12)
y = C(a, co, ys); S2.append((a, 5.3))
b = L(); y += 40
for txt in ['PEDRA CENTRAL MOISSANITE CORAÇÃO', '20 PEDRAS DE 1,25 MM NAS LATERAIS', 'OURO 18K · APROX. 2,7 G', 'GARANTIA VITALÍCIA']:
    y = C(b, solid_text(txt, caps_font(34, 600), INK, 4), y) + 24
S2.append((b, 6.1)); print('cena 2 até', y)
# cena 3
S3 = []
a = L(); y = price_block(a, W / 2, Y0 + 10, '10x de R$ 299,90', 'sem juros · ou R$ 2.699,10 no PIX (10% off)', size=96, anchor='center', label='EM ATÉ'); S3.append((a, 10.3))
b = L(); y = C(b, solid_text('OURO 18K · GARANTIA VITALÍCIA', caps_font(32, 600), BR, 5), y + 34); S3.append((b, 11.0))
c = L(); y = pill(c, 'CHAME NO WHATSAPP', y + 44); S3.append((c, 11.7))
print('cena 3 até', y)

SCN = [([(np.asarray(l, np.float32), t) for l, t in s], t_out) for s, t_out in ((S1, CUTS[0] - 0.4), (S2, CUTS[1] - 0.4), (S3, 99))]
LGA = np.asarray(LG, np.float32)


def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


def frame(t):
    i = 0 if t < CUTS[0] else 1 if t < CUTS[1] else 2
    start = 0 if i == 0 else CUTS[i - 1]
    z = 1.0 + 0.035 * (t - start) / 5.0
    f = BG[i]
    if z > 1.0005:
        cw, ch = W / z, H / z
        f = np.asarray(Image.fromarray(f.astype(np.uint8)).crop(((W - cw) / 2, H - ch, (W + cw) / 2, H)).resize((W, H), Image.LANCZOS), np.float32)
    if i > 0 and t - start < 0.5:                                   # crossfade da foto anterior
        k = ease((t - start) / 0.5); f = BG[i - 1] * (1 - k) + f * k
    al = LGA[..., 3:4] / 255; f = f * (1 - al) + LGA[..., :3] * al
    for layers, t_out in SCN:
        ko = 1 - ease((t - t_out) / 0.4)
        for arr, t0 in layers:
            k = ease((t - t0) / 0.7) * ko
            if k <= 0: continue
            lay = np.roll(arr, int(round((1 - ease((t - t0) / 0.7)) * 18)), axis=0); a_ = lay[..., 3:4] / 255 * k
            f = f * (1 - a_) + lay[..., :3] * a_
    return np.clip(f, 0, 255).astype(np.uint8)


for tt, nm in [(4.6, 'cena1'), (9.6, 'cena2'), (14.9, 'cena3')]:
    Image.fromarray(frame(tt)).save(D + f'trafego/story-{nm}.jpg', quality=100, subsampling=0)
if '--prev' in sys.argv: sys.exit()
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', D + 'trafego/story-trafego-coracao.mp4'], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)): enc.stdin.write(frame(n / FPS).tobytes())
enc.stdin.close(); enc.wait(); print('ok')
