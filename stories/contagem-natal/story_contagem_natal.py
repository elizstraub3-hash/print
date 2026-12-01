"""Story motion 'Contagem pro Natal · peça ela em casamento' (1080x1920, 15 s).
Fundo: foto Serena editada (pixels nativos, só recorte; nunca ampliada) com degradê marfim suave no topo, onde vai o texto.
Cena 1: FALTAM [N] DIAS PARA O NATAL / PEÇA ELA EM CASAMENTO / na noite de Natal
Cena 2: SOLITÁRIO / Serena / preço / CTA
Fecho: pattern da logo + logo original + CTA.
Uso: python3 story_contagem_natal.py [dias] [--prev]   (dias padrão = calculado pela data de hoje)"""
import sys, subprocess, datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *

D = '/home/user/print/stories/contagem-natal/'
W, H, FPS, DUR = 1080, 1920, 30, 15.0
INK = (58, 45, 34); BR = (118, 88, 38)
IV = np.array([250, 247, 241], np.float32)
args = [a for a in sys.argv[1:] if not a.startswith('--')]
PREV = '--prev' in sys.argv
hoje = datetime.date.today()
N = int(args[0]) if args else (datetime.date(hoje.year, 12, 25) - hoje).days
DIAS = 'DIA' if N == 1 else 'DIAS'
FALTA = 'FALTA' if N == 1 else 'FALTAM'

# ---------- fundo ----------
ph = Image.open('/home/user/print/serena-classico/fotos/serena-editada.png').convert('RGB')   # 1055x1490
ph = ph.crop((0, 0, 1055, 1300))                       # corta só a base (caixa), anel desce p/ y~970
TOP, OX = H - ph.height, (W - ph.width) // 2
blur = ph.resize((int(ph.width * 1.6), int(ph.height * 1.6)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(36))
blur = blur.crop(((blur.width - W) // 2, blur.height - H, (blur.width - W) // 2 + W, blur.height)) if blur.height >= H else blur.resize((W, H))
bga = np.asarray(blur, np.float32) * 0.8 + IV * 0.2
full = bga.copy()
a = np.asarray(ph, np.float32); h, w = a.shape[:2]
ly = np.arange(h, dtype=np.float32)[:, None, None]; lx = np.arange(w, dtype=np.float32)[None, :, None]
m = np.clip(ly / 240, 0, 1) * np.clip(lx / 70, 0, 1) * np.clip((w - 1 - lx) / 70, 0, 1); m = m * m * (3 - 2 * m)
full[TOP:, OX:OX + w] = full[TOP:, OX:OX + w] * (1 - m) + a * m
yy = np.arange(H, dtype=np.float32)[:, None, None]
veil = np.clip(1 - (yy - 180) / 820, 0, 1) ** 1.3 * 0.6          # véu claro só atrás do texto
base = full * (1 - veil) + IV * veil
SRC = Image.fromarray(base.astype(np.uint8))


def L(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]
def sh(lay_bb, blur=6, alpha=0.25):
    lay, bb = lay_bb; al = lay.getchannel('A'); s = Image.new('RGBA', lay.size, (70, 50, 20, 0)); s.putalpha(al.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(s, (0, 3)); o.alpha_composite(lay); return o, bb
def pill(im, text, y):
    t = solid_text(text, caps_font(36, 700), BR, 5); tw, th = ink_size(t)
    box = [W / 2 - tw / 2 - 50, y, W / 2 + tw / 2 + 50, y + th + 46]
    mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).rounded_rectangle(box, radius=(th + 46) // 2, fill=255)
    pl = Image.new('RGBA', (W, H), (255, 253, 249, 0)); pl.putalpha(mk.point(lambda v: int(v * 0.95))); im.alpha_composite(pl)
    fr = Image.new('L', (W, H), 0); ImageDraw.Draw(fr).rounded_rectangle(box, radius=(th + 46) // 2, outline=255, width=3); im.alpha_composite(gold_fill(fr))
    paste(im, t, W / 2, y + 23, anchor='center'); return box[3]


# ---------- cena 1: contagem ----------
S1 = []
a1 = L(); y = C(a1, solid_text(FALTA, caps_font(46, 600), INK, 10), 262)
y = C(a1, sh(gold_text(str(N), caps_font(250, 700))), y + 18)
y = C(a1, solid_text(f'{DIAS} PARA O NATAL', caps_font(46, 600), INK, 8), y + 22); S1.append((a1, 0.3))
b1 = L(); y = C(b1, solid_text('PEÇA ELA EM CASAMENTO', caps_font(42, 600), BR, 5), y + 62)
y = C(b1, sh(gold_text('no Natal', script_font(190))), y + 4); S1.append((b1, 1.6))
print('cena 1 termina em y', y)

# ---------- cena 2: produto ----------
S2 = []
a2 = L(); y = C(a2, solid_text('ANEL SOLITÁRIO', caps_font(46, 600), INK, 8), 262)
y = C(a2, sh(gold_text('Serena', script_font(210))), y + 2); S2.append((a2, 6.2))
b2 = L(); y = C(b2, solid_text('R$ 1.799,10 no PIX', sans(70, 600), PRICE_COLOR), y + 18)
y = C(b2, solid_text('ou 10x de R$ 199,90 sem juros', sans(36, 500), PARCEL_COLOR), y + 16)
y = C(b2, solid_text('OURO 18K · GARANTIA VITALÍCIA', caps_font(30, 600), BR, 4), y + 22); S2.append((b2, 7.0))
c2 = L(); y = pill(c2, 'CHAME NO DIRECT', y + 34); S2.append((c2, 7.8))
print('cena 2 termina em y', y)

# ---------- fecho: pattern + logo ----------
P = Image.open('/home/user/print/assets/pattern-logo.jpg').convert('RGB')
sc = H / P.height; P = P.resize((round(P.width * sc), H), Image.LANCZOS); P = P.crop(((P.width - W) // 2, 0, (P.width - W) // 2 + W, H))
pa = np.asarray(P, np.float32); xx = np.arange(W, dtype=np.float32)[None, :, None]
g = np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - 860) / 480) ** 2)) * 0.8
E = Image.fromarray((pa * (1 - g) + IV * g).astype(np.uint8)).convert('RGBA')
LOGO = Image.open('/home/user/print/marca/logo-oficial.png').convert('RGBA'); E.alpha_composite(LOGO, ((W - LOGO.width) // 2, 500))
y = 740
y = C(E, solid_text(f'{FALTA} {N} {DIAS}', caps_font(48, 600), INK, 8), y)
y = C(E, sh(gold_text('para o sim', script_font(180))), y + 10)
y = C(E, solid_text('CHAME NO DIRECT · LINK NA BIO', caps_font(34, 700), BR, 4), y + 40)
y = C(E, solid_text('atendimento na loja ou online', sans(32, 500), PARCEL_COLOR), y + 22)
ENDA = np.asarray(E.convert('RGB'), np.float32)

LA1 = [(np.asarray(l, np.float32), t0) for l, t0 in S1]
LA2 = [(np.asarray(l, np.float32), t0) for l, t0 in S2]
OUT1, END0 = 5.6, 11.6


def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


def frame(t):
    z = 1.0 + 0.04 * t / DUR; cw, ch = W / z, H / z
    f = np.asarray(SRC.crop(((W - cw) / 2, H - ch, (W + cw) / 2, H)).resize((W, H), Image.LANCZOS), np.float32) if z > 1.0005 else base.copy()
    for layers, tout in ((LA1, OUT1), (LA2, END0)):
        ko = 1 - ease((t - tout) / 0.45)
        for arr, t0 in layers:
            k = ease((t - t0) / 0.8) * ko
            if k <= 0: continue
            lay = np.roll(arr, int(round((1 - ease((t - t0) / 0.8)) * 18)), axis=0); al = lay[..., 3:4] / 255 * k
            f = f * (1 - al) + lay[..., :3] * al
    ke = ease((t - END0) / 0.6)
    if ke > 0: f = f * (1 - ke) + ENDA * ke
    return np.clip(f, 0, 255).astype(np.uint8)


tag = f'{N:02d}'
Image.fromarray(frame(5.4)).save(D + f'story-contagem-natal-{tag}.jpg', quality=100, subsampling=0)
if PREV:
    for tt in (10.8, 14.9): Image.fromarray(frame(tt)).save(f'/tmp/claude-0/-home-user/081c4020-c9a3-5394-8b04-d630e012eb6b/scratchpad/cn_{tt}.jpg', quality=85)
    sys.exit()
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', D + f'story-contagem-natal-{tag}.mp4'], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)): enc.stdin.write(frame(n / FPS).tobytes())
enc.stdin.close(); enc.wait(); print('ok', N)
