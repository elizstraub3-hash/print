"""Story motion PROPOSTA — Anel Solitário Infinito SH-1057 (PIX R$ 999 · 10x R$ 120 — preço passado pela Eliz em 03/12).
Foto do site 675x900 usada em tamanho NATIVO (sem ampliar), recortada e emoldurada sobre o pattern da logo.
3 cenas no topo: abertura 'Pra um amor sem fim' · ficha · preço. Rodapé livre p/ botão do anúncio. Sem risco dourado."""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *

D = '/home/user/print/stories/infinito/'
W, H, FPS, DUR = 1080, 1920, 30, 15.0
INK = (58, 45, 34); BR = (118, 88, 38)
IV = np.array([250, 247, 241], np.float32)
CUTS = [5.0, 10.0]

# ---------- fundo: pattern + clarão marfim ----------
PAT = Image.open('/home/user/print/assets/pattern-logo.jpg').convert('RGB')
sc = H / PAT.height; P = PAT.resize((round(PAT.width * sc), H), Image.LANCZOS)
P = P.crop(((P.width - W) // 2, 0, (P.width - W) // 2 + W, H))
a = np.asarray(P, np.float32); yy = np.arange(H, dtype=np.float32)[:, None, None]; xx = np.arange(W, dtype=np.float32)[None, :, None]
g = np.clip(np.exp(-(((xx - W / 2) / (W * 0.6)) ** 2 + ((yy - 900) / 900) ** 2)) * 1.15, 0, 0.9)
BG = Image.fromarray((a * (1 - g) + IV * g).astype(np.uint8)).convert('RGBA')

# ---------- foto nativa (só recorte) com moldura e sombra ----------
PH = Image.open('/home/user/shimmer-joias-/images/SH-1057.jpg').convert('RGB').crop((0, 150, 675, 870))   # 675x720, anel inteiro
PX, PY = (W - PH.width) // 2, 760
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle([PX, PY + 14, PX + PH.width, PY + PH.height + 14], 18, fill=110)
sh = sh.filter(ImageFilter.GaussianBlur(26)); shl = Image.new('RGBA', (W, H), (70, 50, 20, 0)); shl.putalpha(sh); BG.alpha_composite(shl)
mk = Image.new('L', PH.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, PH.width - 1, PH.height - 1], 18, fill=255)
BG.paste(PH, (PX, PY), mk)
fr = Image.new('L', (W, H), 0); ImageDraw.Draw(fr).rounded_rectangle([PX - 10, PY - 10, PX + PH.width + 10, PY + PH.height + 10], 26, outline=255, width=3)
BG.alpha_composite(gold_fill(fr))
LOGO = Image.open('/home/user/print/marca/logo-oficial.png').convert('RGBA')
LOGO = LOGO.resize((320, round(LOGO.height * 320 / LOGO.width)), Image.LANCZOS)
BG.alpha_composite(LOGO, ((W - LOGO.width) // 2, 150))
BGA = np.asarray(BG.convert('RGB'), np.float32)
Y0 = 150 + LOGO.height + 70


def L(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]
def shd(lay_bb, blur=6, alpha=0.25):
    lay, bb = lay_bb; al = lay.getchannel('A'); s = Image.new('RGBA', lay.size, (70, 50, 20, 0)); s.putalpha(al.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(s, (0, 3)); o.alpha_composite(lay); return o, bb


# cena 1 — abertura
S1 = []
x = L(); y = C(x, solid_text('PRA UM AMOR', caps_font(50, 600), INK, 10), Y0)
y = C(x, shd(gold_text('Sem fim', script_font(200))), y + 2); S1.append((x, 0.3))
x = L(); C(x, solid_text('ANEL SOLITÁRIO INFINITO', caps_font(32, 600), BR, 5), y + 26); S1.append((x, 1.2))
print('cena 1 até', y)
# cena 2 — ficha
S2 = []
x = L(); an = solid_text('ANEL', caps_font(46, 600), INK, 10); y = C(x, an, Y0)
y = C(x, shd(gold_text('Infinito', script_font(180))), y + 2); S2.append((x, 5.3))
x = L(); y += 26
for t in ['PEDRA CENTRAL 4 MM · MOISSANITE', 'SÍMBOLO DO INFINITO NA HASTE']:
    y = C(x, solid_text(t, caps_font(31, 600), INK, 4), y) + 18
S2.append((x, 6.0)); print('cena 2 até', y)
# cena 3 — preço + chamada
S3 = []
x = L(); y = price_block(x, W / 2, Y0 + 10, '10x de R$ 120,00', 'sem juros · ou R$ 999,00 no PIX', size=96, anchor='center', label='EM ATÉ'); S3.append((x, 10.3))
x = L(); y = C(x, solid_text('VAI PEDIR ELA EM CASAMENTO?', caps_font(34, 700), BR, 5), y + 40)
y = C(x, solid_text('CLIQUE NO BOTÃO ABAIXO E CHAME NO WHATSAPP', caps_font(25, 700), INK, 4), y + 16); S3.append((x, 11.0))
print('cena 3 até', y)
# rodapé fixo (acima da área do botão do anúncio)
# selo fixo na borda de cima da foto (longe do anel) + chamada fixa embaixo da foto
FOOT = L()
st = solid_text('OURO 18K · GARANTIA VITALÍCIA', caps_font(30, 700), (255, 251, 240), 5); tw, th = ink_size(st)
box = [W / 2 - tw / 2 - 46, PY - th / 2 - 24, W / 2 + tw / 2 + 46, PY + th / 2 + 24]
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle(box, radius=(box[3] - box[1]) / 2, fill=255)
FOOT.alpha_composite(gold_fill(m)); m2 = Image.new('L', (W, H), 0); ImageDraw.Draw(m2).rounded_rectangle(box, radius=(box[3] - box[1]) / 2, fill=255)
dk = Image.new('RGBA', (W, H), (92, 66, 26, 0)); dk.putalpha(m2.point(lambda v: int(v * 0.55))); FOOT.alpha_composite(dk)
paste(FOOT, st, W / 2, PY - th / 2, anchor='center')
yf = C(FOOT, solid_text('O PEDIDO DE CASAMENTO', caps_font(34, 600), INK, 8), PY + PH.height + 34)
C(FOOT, shd(gold_text('que cabe no seu bolso', script_font(108))), yf)

SCN = [([(np.asarray(l, np.float32), t) for l, t in s], tout) for s, tout in ((S1, CUTS[0] - 0.4), (S2, CUTS[1] - 0.4), (S3, 99))]
FA = np.asarray(FOOT, np.float32)


def ease(v): v = min(max(v, 0), 1); return 1 - (1 - v) ** 3


def frame(t):
    f = BGA.copy()
    for layers, tout in SCN + [([(FA, 0.8)], 99)]:
        ko = 1 - ease((t - tout) / 0.4)
        for arr, t0 in layers:
            k = ease((t - t0) / 0.7) * ko
            if k <= 0: continue
            lay = np.roll(arr, int(round((1 - ease((t - t0) / 0.7)) * 18)), axis=0); al = lay[..., 3:4] / 255 * k
            f = f * (1 - al) + lay[..., :3] * al
    return np.clip(f, 0, 255).astype(np.uint8)


for tt, nm in [(4.5, 'cena1'), (9.5, 'cena2'), (14.9, 'cena3')]:
    Image.fromarray(frame(tt)).save(D + f'story-infinito-{nm}.jpg', quality=95)
if '--prev' in sys.argv: sys.exit()
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', D + 'story-infinito-proposta.mp4'], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)): enc.stdin.write(frame(n / FPS).tobytes())
enc.stdin.close(); enc.wait(); print('ok')
