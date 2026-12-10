"""Trio de Natal para o feed (3 posts 1080x1350 que formam uma linha só no perfil).
Estilo do Story 'Boas Festas + horário' (verde-noite + dourado, pattern da logo em marca d'água).
Fundo contínuo de 3240x1350 fatiado em 3, para a linha do grid parecer uma peça só.
Texto dentro da área que o grid mostra (corte 3:4 central) e sem risco dourado (regra 9).
Ordem de postagem: 3 -> 2 -> 1 (o último postado fica à esquerda)."""
import sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *
from story_nativo_lib import emoji
sys.path.insert(0, '/home/user/print/feed')
from natal_deco import decorate, png
SIDES = (None,'top','right')   # post 1 já tem os presentes

D = '/home/user/print/feed/trio-natal/'
W, H, N = 1080, 1350, 3
TW = W * N
IVO = (246, 238, 222); SOFT = (214, 200, 176); GOLDC = (201, 168, 106)

# ---------- fundo verde-noite contínuo ----------
yy = np.arange(H, dtype=np.float32)[:, None, None]; xx = np.arange(TW, dtype=np.float32)[None, :, None]
glow = np.zeros((1, TW, 1), np.float32)
for cx in (W * 0.5, W * 1.5, W * 2.5):                   # um clarão suave no centro de cada post
    glow = np.maximum(glow, np.exp(-((xx - cx) / (W * 0.62)) ** 2))
k = np.clip((1 - glow * np.exp(-((yy - H * 0.45) / (H * 0.75)) ** 2)), 0, 1) ** 1.1
c_in, c_out = np.array([22, 66, 52], np.float32), np.array([6, 26, 20], np.float32)
base = c_in * (1 - k) + c_out * k
P = Image.open('/home/user/print/assets/pattern-logo.jpg').convert('L')
P = P.resize((round(P.width * H / P.height), H), Image.LANCZOS)
tile = Image.new('L', (TW, H))
for x in range(0, TW, P.width): tile.paste(P, (x, 0))
pm = np.asarray(tile, np.float32) / 255.0
pm = np.clip((pm.mean() - pm) * 3.0, 0, 1)[..., None]
base = base * (1 - pm * 0.10) + np.array(GOLDC, np.float32) * pm * 0.10
base = np.clip(base + np.random.default_rng(7).normal(0, 2.2, (H, TW, 1)).astype(np.float32), 0, 255)
BG = Image.fromarray(base.astype(np.uint8)).convert('RGBA')


def halo(lay_bb, blur=14, alpha=0.35):
    lay, bb = lay_bb; a = lay.getchannel('A'); g = Image.new('RGBA', lay.size, (*GOLDC, 0))
    g.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(g); o.alpha_composite(lay); return o, bb
def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]
def Cem(im, lay, y, em, esz):
    w, h = ink_size(lay); e = emoji(em, esz); x = W / 2 - (e.width + 16) / 2
    paste(im, lay, x, y, anchor='center'); im.alpha_composite(e, (int(x + w / 2 + 16), int(y + h / 2 - e.height / 2))); return y + h
def caps(t, s, col=SOFT, tr=4, w=600): return solid_text(t, caps_font(s, w), col, tr)
def txt(t, s, col=IVO, w=600): return solid_text(t, sans(s, w), col)
def block(im, items, top):
    """Centraliza o bloco inteiro na altura: mede primeiro, depois desenha."""
    tmp = Image.new('RGBA', (W, H)); y = 0
    for lay, gap in items: y += ink_size(lay)[1] + gap
    y = top if top is not None else (H - y) / 2 + 10
    for lay, gap in items: y = C(im, lay, y) + gap
    return y


def post1(im):   # presente
    png(im, 'presentes', 520, W / 2, 1255)
    block(im, [(caps('O PRESENTE DE NATAL', 40, GOLDC, 8, 700), 26),
               (halo(gold_text('para quem', script_font(170))), 0),
               (halo(gold_text('você ama', script_font(170))), 60),
               (caps('ALIANÇAS · SOLITÁRIOS · JOIAS', 30, SOFT, 5), 18),
               (caps('EM OURO 18K', 30, SOFT, 5), 0)], 200)


def post2(im):   # centro: marca + boas festas
    logo = Image.open('/home/user/print/marca/logo-oficial.png').convert('RGBA')
    logo = logo.resize((360, round(logo.height * 360 / logo.width)), Image.LANCZOS)
    items = [(halo(gold_text('Boas Festas', script_font(185))), 40)]
    tmp = Image.new('RGBA', (W, H)); h = logo.height + 90 + sum(ink_size(l)[1] + g for l, g in items) + 60
    y0 = 175
    png(im, 'arvore', 430, W / 2, 1275)
    im.alpha_composite(logo, ((W - logo.width) // 2, int(y0)))
    y = block(im, items, y0 + logo.height + 90)
    Cem(im, caps('OBRIGADA POR FAZER PARTE DO NOSSO ANO', 27, SOFT, 4), y, '🎄', 40)


def post3(im):   # como comprar
    block(im, [(caps('PRESENTEIE COM', 40, GOLDC, 8, 700), 30),
               (halo(gold_text('Facilidade', script_font(180))), 70),
               (txt('10x sem juros', 54), 14),
               (txt('10% de desconto no PIX', 40, SOFT, 500), 14),
               (txt('Garantia vitalícia', 40, SOFT, 500), 70),
               (caps('ATENDIMENTO COM HORA MARCADA', 28, GOLDC, 5, 700), 16),
               (caps('WHATSAPP (41) 99944-1433', 28, GOLDC, 5, 700), 0)], None)


for i, fn in enumerate((post1, post2, post3)):
    im = BG.crop((i * W, 0, (i + 1) * W, H)).copy()
    if SIDES[i]: decorate(im, SIDES[i], seed=i * 10)
    fn(im)
    im.convert('RGB').save(f'{D}trio-natal-{i + 1}.jpg', quality=100, subsampling=0)
# prévia de como fica a linha no perfil (corte 3:4 do grid)
g = Image.new('RGB', (3 * 1012 + 8, 1350), (255, 255, 255))
for i in range(3):
    p = Image.open(f'{D}trio-natal-{i + 1}.jpg').crop((34, 0, 34 + 1012, 1350)); g.paste(p, (i * 1016, 0))
g.resize((g.width // 2, g.height // 2), Image.LANCZOS).save(f'{D}previa-grid.jpg', quality=90)
print('ok')
