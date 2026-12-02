"""Carrossel 'Anel Coração' para o FEED (orgânico, editorial; sem logo, venda suave).
Fotos da Eliz (1086x1448): só recorte nativo 1080x1350, sem ampliar, sem mudar cor. Degradê marfim suave só onde há texto.
Dados (Eliz): moissanite coração central · 20 pedras de 1,25 mm nas laterais · ouro 18k · aprox. 2,7 g · R$ 2.999,00
PIX = 2.999 - 10% = R$ 2.699,10 · 10x de R$ 299,90 sem juros. Garantia vitalícia (todas as peças)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *

D = '/home/user/print/carrossel-coracao/'
W, H = 1080, 1350
INK = (58, 45, 34); BR = (118, 88, 38); IVc = (250, 247, 241)
LOGO = Image.open('/home/user/print/marca/logo-oficial.png').convert('RGBA')
LOGO = LOGO.resize((300, round(LOGO.height * 300 / LOGO.width)), Image.LANCZOS)   # só reduz, logo original


def base(name, y0):
    return Image.open(D + f'fotos/coracao-{name}.png').convert('RGB').crop((3, y0, 3 + W, y0 + H)).convert('RGBA')


def veil(img, top_end=None, bot_start=None, top_a=0.78, bot_a=0.85):
    y = np.arange(H, dtype=np.float32)[:, None]; a = np.zeros((H, 1), np.float32)
    if top_end: a = np.maximum(a, np.clip(1 - y / top_end, 0, 1) ** 1.2 * top_a)
    if bot_start: a = np.maximum(a, np.clip((y - bot_start) / (H - bot_start), 0, 1) ** 1.1 * bot_a)
    l = Image.new('RGBA', (W, H), IVc + (0,)); l.putalpha(Image.fromarray((np.repeat(a, W, 1) * 255).astype(np.uint8))); img.alpha_composite(l)


def sh(lay_bb, blur=6, alpha=0.25):
    lay, bb = lay_bb; a = lay.getchannel('A'); s = Image.new('RGBA', lay.size, (70, 50, 20, 0)); s.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(s, (0, 3)); o.alpha_composite(lay); return o, bb


def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]


def pill(im, text, y, fill=(255, 253, 249)):
    t = solid_text(text, caps_font(32, 700), BR, 5); tw, th = ink_size(t)
    box = [W / 2 - tw / 2 - 46, y, W / 2 + tw / 2 + 46, y + th + 40]
    mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).rounded_rectangle(box, radius=(th + 40) // 2, fill=255)
    pl = Image.new('RGBA', (W, H), fill + (0,)); pl.putalpha(mk.point(lambda v: int(v * 0.96))); im.alpha_composite(pl)
    fr = Image.new('L', (W, H), 0); ImageDraw.Draw(fr).rounded_rectangle(box, radius=(th + 40) // 2, outline=255, width=3); im.alpha_composite(gold_fill(fr))
    paste(im, t, W / 2, y + 20, anchor='center'); return box[3]


def logo(im, y=64): im.alpha_composite(LOGO, ((W - LOGO.width) // 2, y)); return y + LOGO.height



# ---------- card 1: capa ----------
c1 = base('capa', 40); veil(c1, top_end=600)
y = C(c1, solid_text('O SIM DELA', caps_font(44, 600), INK, 10), 120)
y = C(c1, sh(gold_text('merece', script_font(210))), y + 22)
y = C(c1, solid_text('UM CORAÇÃO', caps_font(44, 600), INK, 10), y + 30)
print('feed capa: texto até', y)
save_hq(c1, D + 'feed/card1-capa.jpg')

# ---------- card 2: a pedra ----------
c2 = base('detalhe', 50); veil(c2, top_end=560, bot_start=1000, bot_a=0.85)
y = C(c2, solid_text('MOISSANITE', caps_font(44, 600), INK, 10), 100)
y = C(c2, sh(gold_text('em coração', script_font(170))), y + 2)
print('feed detalhe: texto até', y)
y = C(c2, solid_text('20 PEDRAS DE 1,25 MM NAS LATERAIS', caps_font(30, 600), INK, 4), 1180)
C(c2, solid_text('OURO 18K · APROX. 2,7 G', caps_font(30, 600), INK, 4), y + 20)
save_hq(c2, D + 'feed/card2-pedra.jpg')

# ---------- card 3: para sempre ----------
c3 = base('oferta', 50); veil(c3, top_end=540, bot_start=930, bot_a=0.9)
y = C(c3, solid_text('PARA O PEDIDO, PARA O NATAL,', caps_font(36, 600), INK, 5), 110)
y = C(c3, sh(gold_text('para sempre', script_font(170))), y + 2)
print('feed fim: topo até', y)
y = C(c3, solid_text('10x de R$ 299,90 sem juros', sans(46, 600), PRICE_COLOR), 1060)   # R$ 2.999 / 10
y = C(c3, solid_text('ou 10% de desconto no PIX', sans(34, 500), PARCEL_COLOR), y + 14)
y = C(c3, solid_text('GARANTIA VITALÍCIA', caps_font(28, 600), BR, 5), y + 26)
y = C(c3, solid_text('CHAME NO DIRECT · LINK NA BIO', caps_font(32, 700), BR, 4), y + 26)
print('feed fim: até', y)
save_hq(c3, D + 'feed/card3-para-sempre.jpg')

sheet = Image.new('RGB', (3 * 540 + 40, 675), 'white')
for i, f in enumerate(['card1-capa', 'card2-pedra', 'card3-para-sempre']):
    sheet.paste(Image.open(D + 'feed/' + f + '.jpg').resize((540, 675), Image.LANCZOS), (i * 560, 0))
sheet.save('/tmp/claude-0/-home-user/081c4020-c9a3-5394-8b04-d630e012eb6b/scratchpad/feed_sheet.jpg', quality=90)
