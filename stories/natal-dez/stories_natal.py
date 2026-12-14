"""Stories de Natal (1080x1920) a partir dos trios de Natal e do Serena + agradecimento aos clientes.
Mesmo fundo verde-noite com pattern da logo. Texto entre y≈230 e y≈1600 (fora da barra do topo e da resposta).
Nada encosta no anel; foto só reduzida; sem faísca artificial."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/print'); sys.path.insert(0, '/home/user/print/feed')
from shimmer_style import *
from story_nativo_lib import emoji
from natal_deco import hang, png, snow

D = '/home/user/print/stories/natal-dez/'
W, H = 1080, 1920
IVO = (246, 238, 222); SOFT = (214, 200, 176); GOLDC = (201, 168, 106)


def bg():
    yy = np.arange(H, dtype=np.float32)[:, None, None]; xx = np.arange(W, dtype=np.float32)[None, :, None]
    k = np.clip(np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2) / 0.75, 0, 1) ** 1.2
    b = np.array([22, 66, 52], np.float32) * (1 - k) + np.array([6, 26, 20], np.float32) * k
    P = Image.open('/home/user/print/assets/pattern-logo.jpg').convert('L')
    P = P.resize((round(P.width * H / P.height), H), Image.LANCZOS); P = P.crop(((P.width - W) // 2, 0, (P.width - W) // 2 + W, H))
    pm = np.asarray(P, np.float32) / 255.0; pm = np.clip((pm.mean() - pm) * 3.0, 0, 1)[..., None]
    b = b * (1 - pm * 0.10) + np.array(GOLDC, np.float32) * pm * 0.10
    b = np.clip(b + np.random.default_rng(7).normal(0, 2.2, (H, W, 1)).astype(np.float32), 0, 255)
    return Image.fromarray(b.astype(np.uint8)).convert('RGBA')


def baubles(im, few=False):
    S = ((110, 300, 50, 'gold'), (230, 220, 36, 'red'), (335, 170, 26, 'gold'))
    if few: S = S[:2]
    for x, l, r, kd in S:
        hang(im, x, l, r, kd); hang(im, W - x, l + 8, r, kd)


def halo(lay_bb, blur=16, alpha=0.38):
    lay, bb = lay_bb; a = lay.getchannel('A'); g = Image.new('RGBA', lay.size, (*GOLDC, 0))
    g.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(g); o.alpha_composite(lay); return o, bb
def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]
def caps(t, s, col=GOLDC, tr=8, w=600): return solid_text(t, caps_font(s, w), col, tr)
def txt(t, s, col=IVO, w=600): return solid_text(t, sans(s, w), col)
def stack(im, items, y):
    for lay, gap in items: y = C(im, lay, y) + gap
    return y
def logo(im, w, y):
    l = Image.open('/home/user/print/marca/logo-oficial.png').convert('RGBA')
    l = l.resize((w, round(l.height * w / l.width)), Image.LANCZOS); im.alpha_composite(l, ((W - w) // 2, int(y))); return y + l.height
def save(im, name): im.convert('RGB').save(D + name, quality=100, subsampling=0); print(name)


# 1) Natal · presente
im = bg(); baubles(im); snow(im, n=70, seed=11, avoid=(380, 1850))
y = stack(im, [(caps('O PRESENTE DE NATAL', 50), 30),
               (halo(gold_text('para quem', script_font(200))), 0),
               (halo(gold_text('você ama', script_font(200))), 70),
               (caps('ALIANÇAS · SOLITÁRIOS · JOIAS', 36, SOFT, 5), 20),
               (caps('EM OURO 18K', 36, SOFT, 5), 0)], 440)
png(im, 'presentes', 620, W / 2, 1640)
save(im, 'story-1-presente-de-natal.jpg')

# 2) Natal · como comprar
im = bg(); baubles(im); snow(im, n=70, seed=12, avoid=(380, 1850))
y = stack(im, [(caps('PRESENTEIE COM', 50), 34),
               (halo(gold_text('Facilidade', script_font(220))), 90),
               (txt('10x sem juros', 66), 20),
               (txt('10% de desconto no PIX', 48, SOFT, 500), 20),
               (txt('Garantia vitalícia', 48, SOFT, 500), 90),
               (caps('ATENDIMENTO COM HORA MARCADA', 32, GOLDC, 5, 700), 22),
               (caps('WHATSAPP (41) 99944-1433', 34, GOLDC, 5, 700), 0)], 470)
png(im, 'arvore', 330, W / 2, 1650)
save(im, 'story-2-presenteie-com-facilidade.jpg')

# 3) Serena · foto (corte 9:16 da foto 3:4, só redução)
src = Image.open('/home/user/print/serena-classico/fotos/novas-0812/serena-57.jpg').convert('RGB')
cw = src.height * W / H; x0 = (src.width - cw) / 2
im = src.resize((W, H), Image.LANCZOS, box=(x0, 0, x0 + cw, src.height)).convert('RGBA')
top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); a = np.zeros((H, W), np.uint8)
a[:560] = (np.linspace(200, 0, 560)[:, None]).astype(np.uint8)
top.putalpha(Image.fromarray(a)); top2 = Image.new('RGBA', (W, H), (10, 34, 26, 255)); top2.putalpha(Image.fromarray(a)); im.alpha_composite(top2)
baubles(im, few=True)
stack(im, [(caps('SOLITÁRIO', 46, (236, 222, 190)), 4), (halo(gold_text('Serena', script_font(200))), 0)], 250)
sp = Image.open('/home/user/print/assets/natal-pngs/papai-noel.png').convert('RGBA').crop((0, 0, 1024, 700))
sp = sp.resize((560, round(700 * 560 / 1024)), Image.LANCZOS).rotate(14, resample=Image.BICUBIC, expand=True)
sx, sy = W - sp.width + 110, 1700 - sp.height + 40
im.alpha_composite(sp, (sx, sy))
bub = Image.new('RGBA', (370, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(bub)
d.rounded_rectangle((4, 14, 320, 124), 55, fill=(250, 245, 236, 245), outline=GOLDC, width=3)
d.polygon([(290, 30), (366, 2), (310, 62)], fill=(250, 245, 236, 245)); d.line([(292, 28), (366, 2), (312, 60)], fill=GOLDC, width=3)
lay, _ = solid_text('Ho ho ho!', script_font(56), (150, 22, 34)); bub.alpha_composite(lay, ((324 - lay.width) // 2, 14 + (110 - lay.height) // 2))
im.alpha_composite(bub, (sx - 285, sy + 150))
save(im, 'story-3-serena-foto.jpg')

# 4) Serena · oferta
im = bg(); baubles(im); snow(im, n=70, seed=14, avoid=(380, 1850))
y = stack(im, [(caps('VAI PEDIR ELA EM CASAMENTO', 34, GOLDC, 5, 700), 16),
               (caps('NO NATAL?', 34, GOLDC, 5, 700), 40),
               (halo(gold_text('Ainda dá tempo', script_font(150))), 90),
               (caps('SOLITÁRIO SERENA', 34, SOFT, 6), 40),
               (txt('À VISTA NO PIX', 30, SOFT, 700), 16),
               (txt('R$ 1.799,10', 92, IVO, 600), 20),
               (txt('ou 10x de R$ 199,90 sem juros', 42, SOFT, 500), 70),
               (caps('OURO 18K · GARANTIA VITALÍCIA', 32, SOFT, 4), 40),
               (caps('WHATSAPP (41) 99944-1433', 34, GOLDC, 5, 700), 0)], 450)
png(im, 'presentes', 380, W / 2, 1700)
save(im, 'story-4-serena-ainda-da-tempo.jpg')

# 5) Agradecimento
im = bg(); baubles(im); snow(im, n=80, seed=15, avoid=(380, 1850))
y = logo(im, 380, 410) + 90
y = stack(im, [(halo(gold_text('Obrigada', script_font(230))), 40),
               (caps('A TODOS OS NOSSOS CLIENTES,', 34, GOLDC, 6, 700), 18),
               (caps('PARCEIROS E AMIGOS', 34, GOLDC, 6, 700), 70),
               (txt('Cada aliança escolhida e cada história', 42, IVO, 500), 12),
               (txt('que vocês confiaram à Shimmer', 42, IVO, 500), 12),
               (txt('fizeram o nosso ano brilhar.', 42, IVO, 500), 60),
               (txt('Um Natal cheio de amor para vocês', 40, SOFT, 500), 0)], y)
png(im, 'arvore', 250, W / 2, 1740)
save(im, 'story-5-obrigada.jpg')

# 6) Feliz Natal
im = bg(); baubles(im); snow(im, n=80, seed=16, avoid=(380, 1850))
y = stack(im, [(caps('DESDE JÁ, A SHIMMER DESEJA', 36, GOLDC, 6, 700), 10),
               (caps('A VOCÊ E À SUA FAMÍLIA', 36, GOLDC, 6, 700), 40),
               (halo(gold_text('Feliz', script_font(230))), 0),
               (halo(gold_text('Natal', script_font(230))), 70),
               (txt('Que a sua noite seja cheia de amor,', 42, IVO, 500), 12),
               (txt('união e momentos que ficam', 42, IVO, 500), 12),
               (txt('para sempre.', 42, IVO, 500), 0)], 440)
png(im, 'arvore', 260, W / 2, 1740)
save(im, 'story-6-feliz-natal.jpg')
