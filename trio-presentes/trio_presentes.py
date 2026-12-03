"""Trio de feed 'Sugestão de presente de Natal' (fundo/degradê verde, padrão igual nos 3, para alinhar no grid).
Fotos do site (800x1421): só recorte 4:5 nativo 800x1000, sem ampliar (Instagram aceita).
Preços do catálogo (js/produtos.js): Céu da Noite R$1.500 · Jardim de Rosas R$1.650 · Amélia R$1.450. PIX = -10%, 10x sem juros."""
import sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *
S = '/home/user/shimmer-joias-/images/'
D = '/home/user/print/trio-presentes/'
W, H = 800, 1000
GREEN = np.array([14, 48, 37], np.float32); IVO = (246, 238, 222); SOFT = (214, 200, 176); GOLDC = (201, 168, 106)
P = [('SH-1084', 'Céu da Noite', 'SAFIRA CENTRAL · OURO 18K', 'R$ 1.500', '10x de R$ 150 sem juros · R$ 1.350 no PIX', 0),
     ('SH-1085', 'Jardim de Rosas', 'PEDRA ROSA EM GOTA · OURO 18K', 'R$ 1.650', '10x de R$ 165 sem juros · R$ 1.485 no PIX', 170),
     ('SH-1086', 'Amélia', 'AMETISTA · OURO 18K', 'R$ 1.450', '10x de R$ 145 sem juros · R$ 1.305 no PIX', 300)]


def sh(lay_bb, blur=5, alpha=0.4):
    lay, bb = lay_bb; a = lay.getchannel('A'); s = Image.new('RGBA', lay.size, (0, 0, 0, 0)); s.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(s, (0, 3)); o.alpha_composite(lay); return o, bb
def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]


for i, (code, name, spec, price, parc, y0) in enumerate(P, 1):
    ph = Image.open(S + code + '.jpg').convert('RGB').crop((0, y0, 800, y0 + 1000))
    a = np.asarray(ph, np.float32); yy = np.arange(H, dtype=np.float32)[:, None, None]
    top = np.clip(1 - yy / 400, 0, 1) ** 1.1 * 0.93
    bot = np.clip((yy - 800) / 200, 0, 1) ** 1.2 * 0.9
    m = np.maximum(top, bot)
    im = Image.fromarray((a * (1 - m) + GREEN * m).astype(np.uint8)).convert('RGBA')
    y = C(im, solid_text('SUGESTÃO DE PRESENTE', caps_font(26, 600), GOLDC, 6), 44)
    y = C(im, sh(gold_text(name, script_font(118 if len(name) < 13 else 104))), y + 6)
    y = C(im, solid_text(spec, caps_font(20, 600), IVO, 4), y + 10)
    C(im, solid_text(f'{i}/3', caps_font(18, 600), SOFT, 4), 0) if False else None
    yb = C(im, solid_text(price, sans(40, 600), IVO), 880)
    C(im, solid_text(parc, sans(19, 500), SOFT), yb + 8)
    print(code, 'texto topo até', y)
    save_hq(im, D + f'trio-{i}-{code}.jpg')
s = Image.new('RGB', (3 * 400 + 20, 500), 'white')
for i, (code, *_ ) in enumerate(P, 1): s.paste(Image.open(D + f'trio-{i}-{code}.jpg').resize((400, 500)), ((i - 1) * 410, 0))
s.save('/tmp/claude-0/-home-user/081c4020-c9a3-5394-8b04-d630e012eb6b/scratchpad/trio_out.jpg', quality=90)
