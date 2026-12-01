"""Story motion 'Bom dia, Dezembro!' — descontraído, clima natalino (emojis nativos, sem brilho artificial).
Foto: mão com 3 anéis + caneca + cartão Shimmer (Drive: Shimmer_Fundo_Story_Tres_Aneis, pixels nativos). Texto na parede, joias a partir de y~1210."""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *
from story_nativo_lib import emoji

D = '/home/user/print/stories/bomdia-dezembro/'
W, H, FPS, DUR = 1080, 1920, 30, 11.0
INK = (58, 45, 34); BR = (118, 88, 38)
IV = np.array([250, 247, 241], np.float32)

# Foto do Drive 'Shimmer_Fundo_Story_Tres_Aneis' (941x1672): pixels nativos, sem ampliar.
# Encostada à esquerda e embaixo (a mão continua para fora do quadro); a sobra à direita e no alto
# é a própria parede/mesa desfocada.
ph = Image.open(D + 'fotos/Shimmer_Fundo_Story_Tres_Aneis.png').convert('RGB')
TOP, OX = H - ph.height, 0
blur = ph.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
bga = np.asarray(blur, np.float32).copy()
a_ = np.asarray(ph, np.float32); h_, w_ = a_.shape[:2]
# faixa da direita: continua a parede/mesa da última borda da foto (média por linha, suavizada), sem esticar o cartão
edge = a_[:, w_ - 16:w_].mean(axis=1)                                  # (h_, 3)
k = np.exp(-np.linspace(-3, 3, 61) ** 2); k /= k.sum()
edge = np.stack([np.convolve(np.pad(edge[:, c], 30, mode='edge'), k, 'valid') for c in range(3)], 1)
bga[TOP:, w_ - 40:] = edge[:, None, :]
bga = np.asarray(Image.fromarray(bga.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32)
full = bga.copy()
ly = np.arange(h_, dtype=np.float32)[:, None, None]; lx = np.arange(w_, dtype=np.float32)[None, :, None]
mm = np.clip(ly / 260, 0, 1) * np.clip((w_ - 1 - lx) / 90, 0, 1); mm = mm * mm * (3 - 2 * mm)
full[TOP:, OX:OX + w_] = full[TOP:, OX:OX + w_] * (1 - mm) + a_ * mm
base = full
yy = np.arange(H, dtype=np.float32)[:, None, None]
veil = np.clip(1 - (yy - 200) / 1000, 0, 1) ** 1.3 * 0.35
base = base * (1 - veil) + IV * veil
SRC = Image.fromarray(base.astype(np.uint8))


def L(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def sh(lay_bb, blur=6, alpha=0.25):
    lay, bb = lay_bb; a = lay.getchannel('A'); s = Image.new('RGBA', lay.size, (70, 50, 20, 0)); s.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(s, (0, 3)); o.alpha_composite(lay); return o, bb
def C(im, lay, y, em=None, esz=56, ey=0.5):
    """centraliza texto (+ emoji à direita, o conjunto todo centrado)."""
    w, h = ink_size(lay); e = emoji(em, esz) if em else None; ew = (e.width + 16) if e else 0
    x = W / 2 - ew / 2
    paste(im, lay, x, y, anchor='center')
    if e: im.alpha_composite(e, (int(x + w / 2 + 16), int(y + h * ey - e.height / 2)))
    return y + h


LAY = []
a = L(); y = C(a, solid_text('BOM DIA,', caps_font(52, 600), INK, 10), 250); LAY.append((a, 0.3))
b = L(); y = C(b, sh(gold_text('Dezembro!', script_font(200))), y + 4, '🎄', 96, 0.45); LAY.append((b, 0.9))
c = L(); y = C(c, solid_text('QUE ELE TRAGA MUITAS BÊNÇÃOS', caps_font(40, 600), INK, 4), y + 26); LAY.append((c, 1.7))
d = L(); y = C(d, solid_text('E QUE VOCÊ PEÇA ELA', caps_font(46, 700), BR, 5), y + 74)
y = C(d, solid_text('EM CASAMENTO', caps_font(46, 700), BR, 5), y + 16, '💍', 60); LAY.append((d, 3.0))
e = L(); y = C(e, solid_text('(O PAPAI NOEL JÁ TÁ SABENDO)', caps_font(40, 500), INK, 3), y + 36, '😉', 60); LAY.append((e, 4.4))
f = L(); t = solid_text('CHAME NO DIRECT', caps_font(36, 700), BR, 5); w, h = ink_size(t)
box = [W / 2 - w / 2 - 50, y + 44, W / 2 + w / 2 + 50, y + 44 + h + 46]
mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).rounded_rectangle(box, radius=(h + 46) // 2, fill=255)
pl = Image.new('RGBA', (W, H), (255, 253, 249, 0)); pl.putalpha(mk.point(lambda v: int(v * 0.95))); f.alpha_composite(pl)
fr = Image.new('L', (W, H), 0); ImageDraw.Draw(fr).rounded_rectangle(box, radius=(h + 46) // 2, outline=255, width=3); f.alpha_composite(gold_fill(fr))
paste(f, t, W / 2, y + 44 + 23, anchor='center'); LAY.append((f, 5.6))
print('texto termina em y', box[3], '| foto começa em y', TOP)
LA = [(np.asarray(l, np.float32), t0) for l, t0 in LAY]


def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


def frame(t):
    z = 1.0 + 0.04 * t / DUR; cw, ch = W / z, H / z
    fr_ = np.asarray(SRC.crop(((W - cw) / 2, H - ch, (W + cw) / 2, H)).resize((W, H), Image.LANCZOS), np.float32) if z > 1.0005 else base.copy()
    for arr, t0 in LA:
        k = ease((t - t0) / 0.8)
        if k <= 0: continue
        lay = np.roll(arr, int(round((1 - k) * 18)), axis=0); al = lay[..., 3:4] / 255 * k
        fr_ = fr_ * (1 - al) + lay[..., :3] * al
    return np.clip(fr_, 0, 255).astype(np.uint8)


Image.fromarray(frame(DUR - 0.1)).save(D + 'story-bom-dia-dezembro.jpg', quality=100, subsampling=0)
if '--prev' in sys.argv: sys.exit()
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', D + 'story-bom-dia-dezembro.mp4'], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)): enc.stdin.write(frame(n / FPS).tobytes())
enc.stdin.close(); enc.wait(); print('ok')
