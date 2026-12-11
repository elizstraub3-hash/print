"""Trio do Solitário Serena (fundo de Natal) para o feed (3 posts 1080x1350 que formam uma linha só no perfil).
Estilo do Story 'Boas Festas + horário' (verde-noite + dourado, pattern da logo em marca d'água).
Fundo contínuo de 3240x1350 fatiado em 3, para a linha do grid parecer uma peça só.
Post do meio = foto sangrada (só recorte 4:5 e redução, regra 5/6). Texto dentro da área que o grid mostra (corte 3:4 central) e sem risco dourado (regra 9).
Ordem de postagem: 3 -> 2 -> 1 (o último postado fica à esquerda)."""
import sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *
from story_nativo_lib import emoji
sys.path.insert(0, '/home/user/print/feed')
from natal_deco import decorate, png, hang
SIDES = ('left',None,'right')

D = '/home/user/print/feed/trio-serena/'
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



def post1(im):   # o nome
    png(im, 'arvore', 360, W / 2, 1280)
    block(im, [(caps('SOLITÁRIO', 44, GOLDC, 8, 600), 6),
               (halo(gold_text('Serena', script_font(210))), 56),
               (caps('SERENA VEM DE SERENIDADE:', 29, SOFT, 4), 16),
               (caps('A CALMA DE UM AMOR SEGURO,', 29, SOFT, 4), 16),
               (caps('QUE NÃO PRECISA DE PRESSA.', 29, SOFT, 4), 0)], 290)


def post2(im):   # foto do Serena, sangrada
    src = Image.open('/home/user/print/serena-classico/fotos/novas-0812/serena-57.jpg').convert('RGB')
    ch = src.width * 1350 / 1080                       # 1500 x 1875 (4:5), só reduz
    y0 = (src.height - ch) / 2
    ph = src.resize((W, H), Image.LANCZOS, box=(0, y0, src.width, y0 + ch))
    im.paste(ph.convert('RGBA'), (0, 0))
    # enfeites pendurados no topo (longe do anel)
    for x, l, r, kd in ((90, 210, 46, 'gold'), (200, 140, 34, 'red'), (300, 90, 26, 'gold'),
                        (W - 90, 220, 46, 'gold'), (W - 200, 145, 34, 'red'), (W - 300, 95, 26, 'gold')):
        hang(im, x, l, r, kd)
    # Papai Noel espiando do canto inferior direito + balão "Ho ho ho!"
    sp = Image.open('/home/user/print/assets/natal-pngs/papai-noel.png').convert('RGBA')
    sp = sp.crop((0, 0, sp.width, 700))
    sp = sp.resize((560, round(700 * 560 / sp.width)), Image.LANCZOS).rotate(14, resample=Image.BICUBIC, expand=True)
    sx, sy = W - sp.width + 110, H - sp.height + 60
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.alpha_composite(Image.merge('RGBA', [sp.getchannel('A').point(lambda v: 0)] * 3 + [sp.getchannel('A').point(lambda v: v * 90 // 255)]), (sx - 14, sy + 10))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    im.alpha_composite(sp, (sx, sy))
    bub = Image.new('RGBA', (370, 130), (0, 0, 0, 0)); from PIL import ImageDraw
    d = ImageDraw.Draw(bub); d.rounded_rectangle((4, 14, 320, 124), 55, fill=(250, 245, 236, 245), outline=GOLDC, width=3)
    d.polygon([(290, 30), (366, 2), (310, 62)], fill=(250, 245, 236, 245)); d.line([(292, 28), (366, 2), (312, 60)], fill=GOLDC, width=3)
    lay, _ = solid_text('Ho ho ho!', script_font(56), (150, 22, 34))
    bub.alpha_composite(lay, ((324 - lay.width) // 2, 14 + (110 - lay.height) // 2))
    im.alpha_composite(bub, (sx - 285, sy + 150))


def post3(im):   # natal + preço
    png(im, 'presentes', 380, W / 2, 1290)
    y = block(im, [(caps('VAI PEDIR ELA EM CASAMENTO', 31, GOLDC, 5, 700), 14),
               (Cem_lay := caps('NO NATAL?', 31, GOLDC, 5, 700), 30),
               (halo(gold_text('Ainda dá tempo', script_font(122))), 70)], 250)
    lab = txt('À VISTA NO PIX', 26, SOFT, 700); y = C(im, lab, y) + 14
    y = C(im, txt('R$ 1.799,10', 76, IVO, 600), y) + 16
    y = C(im, txt('ou 10x de R$ 199,90 sem juros', 34, SOFT, 500), y) + 64
    y = C(im, caps('OURO 18K · GARANTIA VITALÍCIA', 27, SOFT, 4), y) + 50
    C(im, caps('WHATSAPP (41) 99944-1433', 28, GOLDC, 5, 700), y)


for i, fn in enumerate((post1, post2, post3)):
    im = BG.crop((i * W, 0, (i + 1) * W, H)).copy()
    if SIDES[i]: decorate(im, SIDES[i], seed=i * 10)
    fn(im)
    im.convert('RGB').save(f'{D}trio-serena-{i + 1}.jpg', quality=100, subsampling=0)
g = Image.new('RGB', (3 * 1012 + 8, 1350), (255, 255, 255))
for i in range(3):
    p = Image.open(f'{D}trio-serena-{i + 1}.jpg').crop((34, 0, 34 + 1012, 1350)); g.paste(p, (i * 1016, 0))
g.resize((g.width // 2, g.height // 2), Image.LANCZOS).save(f'{D}previa-grid.jpg', quality=90)
print('ok')
