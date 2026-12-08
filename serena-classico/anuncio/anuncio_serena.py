"""Anúncio Story 9:16 do Solitário Serena com as fotos novas da Eliz (08/12/2026).
Fotos 1500x2000: só recorte 9:16 (1125x2000) e redução para 1080x1920; zoom lento sem passar do tamanho nativo.
Regra 10: todo texto entre y=200 e y=1500 (acima do botão do WhatsApp).
Uso: python3 anuncio_serena.py saida.mp4 [t1 t2 ... para prévias]"""
import sys, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/user/print')
from shimmer_style import *

OUT = sys.argv[1]; PREV = sys.argv[2:]
import os
TRAF = os.environ.get('VERSAO') == 'trafego'   # versão só para o tráfego: chamada de Natal
W, H, FPS = 1080, 1920, 30
IMG = '/home/user/print/serena-classico/fotos/novas-0812/serena-'
FOTOS = [IMG + f'{n}.jpg' for n in (57, 60, 58, 61, 59)]
SRC = [Image.open(p).convert('RGB') for p in FOTOS]
SEG, XF = 2.3, 0.5                     # tempo por foto, crossfade
T_CARD = len(SRC) * SEG                # quadro final
DUR = T_CARD + 4.5
IV = np.array([250, 247, 241], np.float32)
INK = (74, 59, 46)

def photo(i, t):
    """Recorte 9:16 central, zoom 1.00 -> 0.96 da janela (nunca amplia além do nativo)."""
    s = SRC[i]; k = min(max(t / (SEG + XF), 0), 1)
    z = 1.0 - 0.04 * k
    cw, ch = 1125 * z, 2000 * z
    x0 = (s.width - cw) / 2; y0 = (s.height - ch) / 2
    return np.asarray(s.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)), np.float32)

# degradê marfim suave só no terço de cima (onde vai o texto)
yy = np.arange(H, dtype=np.float32)[:, None, None]
FADE = (np.clip(1 - (yy - 260) / 620, 0, 1) ** 1.1 * 0.92)

def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
HEAD = []
a = layer(); paste(a, solid_text('VAI PEDIR ELA EM CASAMENTO NO NATAL?' if TRAF else 'O ANEL QUE ELA SONHA EM GANHAR', caps_font(31 if TRAF else 32, 600), (132, 101, 46), 3), W / 2, 250, anchor='center'); HEAD.append((a, 0.3, 16))
a = layer()
caps = solid_text('SOLITÁRIO', caps_font(50, 500), INK, 2); scr = gold_text('Serena', script_font(200))
cw, ch = ink_size(caps); sw, sh = ink_size(scr); left = W / 2 - sw / 2
paste(a, caps, W / 2, 318, anchor='center'); paste(a, scr, left, 318 + ch + 6)
yb = 318 + ch + 6 + sh
HEAD.append((a, 0.7, 22))
print('header bottom', yb)
# motivos do nome (texto aprovado do carrossel 'Por que Serena?'), em dois tempos
WHY = []
for lines, t0, t1 in ((['SERENA VEM DE SERENIDADE:', 'A CALMA DE UM AMOR SEGURO,', 'QUE NÃO PRECISA DE PRESSA.'], 2.6, 6.9),
                      (['A PEDRA CENTRAL BRILHA TRANQUILA,', 'COM PEDRAS LATERAIS QUE', 'CONDUZEM A LUZ ATÉ ELA.'], 7.1, 11.5)):
    a = layer(); y = yb + 34
    for ln in lines:
        lay = solid_text(ln, caps_font(29, 600), INK, 2); paste(a, lay, W / 2, y, anchor='center'); y += ink_size(lay)[1] + 14
    WHY.append((np.asarray(a, np.float32), t0, t1))
print('why bottom', y)

# quadro final: pattern da logo + logo original + preço + CTA
P = Image.open('/home/user/print/assets/pattern-logo.jpg').convert('RGB')
sc = H / P.height; P = P.resize((round(P.width * sc), H), Image.LANCZOS); P = P.crop(((P.width - W) // 2, 0, (P.width - W) // 2 + W, H))
CARD = np.asarray(P, np.float32) * 0.10 + IV * 0.90
CL = []
a = layer(); logo = Image.open('/home/user/print/marca/logo-oficial.png').convert('RGBA')
a.alpha_composite(logo, ((W - logo.width) // 2, 330)); CL.append((a, 0.2, 14))
a = layer()
caps = solid_text('SOLITÁRIO', caps_font(46, 500), INK, 2); scr = gold_text('Serena', script_font(170))
cw, ch = ink_size(caps); sw, sh = ink_size(scr); left = W / 2 - sw / 2
paste(a, caps, W / 2, 560, anchor='center'); paste(a, scr, left, 560 + ch + 6)
y = 560 + ch + 6 + sh + 34
CL.append((a, 0.4, 18))
a = layer(); lay = solid_text('OURO 18K  ·  GARANTIA VITALÍCIA', caps_font(28, 600), (132, 101, 46), 2); paste(a, lay, W / 2, y, anchor='center'); y += ink_size(lay)[1] + 70; CL.append((a, 0.6, 12))
a = layer(); y = price_block(a, W / 2, y, 'R$ 1.799,10', 'ou 10x de R$ 199,90 sem juros', size=86, anchor='center'); CL.append((a, 0.8, 16))
a = layer(); y += 80
for ln, col, sz in ((('AINDA DÁ TEMPO DE GARANTIR O ANEL DELA.', INK, 31),) if TRAF else ()) + (('ALÉM DO SERENA, TEMOS OUTRAS OPÇÕES.', (132, 101, 46), 29), ('FALE COM A GENTE NO BOTÃO ABAIXO', INK, 31)):
    lay = solid_text(ln, caps_font(sz, 600), col, 2); paste(a, lay, W / 2, y, anchor='center'); y += ink_size(lay)[1] + 22
print('card bottom', y); CL.append((a, 1.3, 12))

HEAD = [(np.asarray(l, np.float32), t, s) for l, t, s in HEAD]
CL = [(np.asarray(l, np.float32), t, s) for l, t, s in CL]
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def comp(f, layers, t, fade=1.0):
    for arr, t0, s in layers:
        k = ease((t - t0) / 0.7)
        if k <= 0: continue
        lay = np.roll(arr, int(round((1 - k) * s)), axis=0)
        al = lay[..., 3:4] / 255 * k * fade
        f = f * (1 - al) + lay[..., :3] * al
    return f

def frame(t):
    i = min(int(t // SEG), len(SRC) - 1)
    f = photo(i, t - i * SEG)
    lt = t - (i + 1) * SEG + XF            # crossfade para a próxima foto
    if lt > 0 and i + 1 < len(SRC):
        k = lt / XF; f = f * (1 - k) + photo(i + 1, lt) * k
    f = f * (1 - FADE) + IV * FADE
    hide = 1 - min(max((t - T_CARD) / 0.6, 0), 1)
    f = comp(f, HEAD, t, hide)
    for arr, t0, t1 in WHY:
        k = ease((t - t0) / 0.6) * (1 - min(max((t - t1) / 0.4, 0), 1))
        if k <= 0: continue
        lay = np.roll(arr, int(round((1 - ease((t - t0) / 0.6)) * 14)), axis=0)
        al = lay[..., 3:4] / 255 * k
        f = f * (1 - al) + lay[..., :3] * al
    if t > T_CARD:
        k = min((t - T_CARD) / 0.6, 1)
        c = comp(CARD.copy(), CL, t - T_CARD)
        f = f * (1 - k) + c * k
    return np.clip(f, 0, 255).astype(np.uint8)

if PREV:
    for t in map(float, PREV): Image.fromarray(frame(t)).save(f'{OUT}-{t}.jpg', quality=92)
    sys.exit()
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
    '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p',
    '-profile:v', 'high', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '128k', OUT], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)): enc.stdin.write(frame(n / FPS).tobytes())
enc.stdin.close(); enc.wait(); print('ok')
