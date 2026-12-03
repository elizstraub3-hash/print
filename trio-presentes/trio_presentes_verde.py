"""Trio 'Sugestão de presente' no estilo do Story Boas Festas (verde-noite + pattern da logo em dourado sutil + luz
passando no nome). Topo verde com texto; foto do produto (site, 800 px, só recorte, sem ampliar) sangrada na parte de baixo,
fundindo no verde. Saídas: JPG (post) + MP4 6 s com a faixa de luz (Reels/post em vídeo)."""
import sys, subprocess
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *
S = '/home/user/shimmer-joias-/images/'; D = '/home/user/print/trio-presentes/verde/'
W, H, FPS, DUR = 800, 1000, 30, 6.0
IVO = (246, 238, 222); SOFT = (214, 200, 176); GOLDC = (201, 168, 106)
P = [('SH-1084', 'Céu da Noite', 'SAFIRA CENTRAL · OURO 18K', 'R$ 1.500', '10x de R$ 150 sem juros · R$ 1.350 no PIX', 330),
     ('SH-1085', 'Jardim de Rosas', 'PEDRA ROSA EM GOTA · OURO 18K', 'R$ 1.650', '10x de R$ 165 sem juros · R$ 1.485 no PIX', 470),
     ('SH-1086', 'Amélia', 'AMETISTA · OURO 18K', 'R$ 1.450', '10x de R$ 145 sem juros · R$ 1.305 no PIX', 600)]
PH_TOP = 380                                     # foto ocupa de y=380 até o fim (620 px de altura)

# fundo verde-noite + pattern (igual ao Story do horário)
yy = np.arange(H, dtype=np.float32)[:, None, None]; xx = np.arange(W, dtype=np.float32)[None, :, None]
r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.25) / H) ** 2)
k = np.clip(r / 0.7, 0, 1) ** 1.2
BG = np.array([22, 66, 52], np.float32) * (1 - k) + np.array([6, 26, 20], np.float32) * k
Pt = Image.open('/home/user/print/assets/pattern-logo.jpg').convert('L')
sc = 1.35 * H / Pt.height; Pt = Pt.resize((round(Pt.width * sc), round(Pt.height * sc)), Image.LANCZOS); Pt = Pt.crop(((Pt.width - W) // 2, (Pt.height - H) // 2, (Pt.width - W) // 2 + W, (Pt.height - H) // 2 + H))
pm = np.asarray(Pt, np.float32) / 255.0; pm = pm - np.asarray(Image.fromarray((pm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(25)), np.float32) / 255.0; pm = np.clip(-pm * 4.0, 0, 1)[..., None]
BG = BG * (1 - pm * 0.10) + np.array(GOLDC, np.float32) * pm * 0.10


def glow(lay_bb, blur=10, alpha=0.35):
    lay, bb = lay_bb; a = lay.getchannel('A'); g = Image.new('RGBA', lay.size, (201, 168, 106, 0)); g.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(g); o.alpha_composite(lay); return o, bb
def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]


for i, (code, name, spec, price, parc, y0) in enumerate(P, 1):
    ph = np.asarray(Image.open(S + code + '.jpg').convert('RGB').crop((0, y0, 800, y0 + H - PH_TOP)), np.float32)
    base = BG.copy()
    ly = np.arange(H - PH_TOP, dtype=np.float32)[:, None, None]
    m = np.clip(ly / 150, 0, 1); m = m * m * (3 - 2 * m)
    bot = np.clip((ly - (H - PH_TOP - 210)) / 210, 0, 1) ** 1.2 * 0.92          # verde no rodapé p/ o preço
    reg = BG[PH_TOP:] * (1 - m) + ph * m
    base[PH_TOP:] = reg * (1 - bot) + BG[PH_TOP:] * bot
    im = Image.fromarray(base.astype(np.uint8)).convert('RGBA')
    y = C(im, solid_text('SUGESTÃO DE PRESENTE', caps_font(26, 600), GOLDC, 6), 70)
    sz = 120 if len(name) < 13 else 104
    nm = gold_text(name, script_font(sz)); ny0 = y + 14
    y = C(im, glow(nm), ny0)
    y = C(im, solid_text(spec, caps_font(21, 600), IVO, 4), y + 18)
    y = C(im, solid_text('PARA O NATAL DELA', caps_font(19, 600), SOFT, 6), y + 22)
    yb = C(im, solid_text(price, sans(42, 600), IVO), 878)
    C(im, solid_text(parc, sans(19, 500), SOFT), yb + 10)
    print(code, 'topo até', y)
    save_hq(im, D + f'trio-verde-{i}-{code}.jpg')
    # vídeo: faixa de luz passando no nome (só nas letras)
    msk = Image.new('RGBA', (W, H), (0, 0, 0, 0)); paste(msk, nm, W / 2, ny0, anchor='center')
    A = np.asarray(msk, np.float32)[..., 3] / 255.0
    ys, xs = np.nonzero(A > 0.05); Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    A = A[Y0:Y1, X0:X1][..., None]; gy = np.arange(Y1 - Y0, dtype=np.float32)[:, None, None]; gx = np.arange(X1 - X0, dtype=np.float32)[None, :, None]
    BASE = np.asarray(im.convert('RGB'), np.float32)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', D + f'trio-verde-{i}-{code}.mp4'], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)):
        t = n / FPS; f = BASE.copy(); ph_ = ((t - 0.5) % 2.6) / 1.3
        if t >= 0.5 and ph_ <= 1:
            pos = -200 + ph_ * (X1 - X0 + 400); band = np.exp(-((gx - pos + 0.45 * gy) / 45.0) ** 2) * A * 0.85
            reg = f[Y0:Y1, X0:X1]; f[Y0:Y1, X0:X1] = reg * (1 - band) + np.array([255, 247, 222], np.float32) * band
        enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
s = Image.new('RGB', (3 * 400 + 20, 500), 'white')
for i, (code, *_) in enumerate(P, 1): s.paste(Image.open(D + f'trio-verde-{i}-{code}.jpg').resize((400, 500)), ((i - 1) * 410, 0))
s.save('/tmp/claude-0/-home-user/081c4020-c9a3-5394-8b04-d630e012eb6b/scratchpad/trio_verde.jpg', quality=90)
