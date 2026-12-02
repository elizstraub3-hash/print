"""Aviso de recesso de fim de ano (Eliz, 02/12): loja para em 23/12 e volta em 11/01;
atendimento online segue normal, sem precisar marcar horário.
Saídas: post 1080x1350 (feed) + Story motion 1080x1920 (12 s). Fundo: pattern da logo (site) + clarão marfim; logo original."""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *

D = '/home/user/print/stories/recesso/'
INK = (58, 45, 34); BR = (118, 88, 38)
IV = np.array([250, 247, 241], np.float32)
PAT = Image.open('/home/user/print/assets/pattern-logo.jpg').convert('RGB')
LOGO0 = Image.open('/home/user/print/marca/logo-oficial.png').convert('RGBA')


def bg(W, H, cy, ry):
    sc = H / PAT.height; P = PAT.resize((round(PAT.width * sc), H), Image.LANCZOS)
    if P.width < W: P = PAT.resize((W, round(PAT.height * W / PAT.width)), Image.LANCZOS)
    P = P.crop(((P.width - W) // 2, (P.height - H) // 2, (P.width - W) // 2 + W, (P.height - H) // 2 + H))
    a = np.asarray(P, np.float32); yy = np.arange(H, dtype=np.float32)[:, None, None]; xx = np.arange(W, dtype=np.float32)[None, :, None]
    g = np.clip(np.exp(-(((xx - W / 2) / (W * 0.55)) ** 2 + ((yy - cy) / ry) ** 2)) * 1.15, 0, 0.93)
    return a * (1 - g) + IV * g


def sh(lay_bb, blur=6, alpha=0.25):
    lay, bb = lay_bb; a = lay.getchannel('A'); s = Image.new('RGBA', lay.size, (70, 50, 20, 0)); s.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(s, (0, 3)); o.alpha_composite(lay); return o, bb


def C(im, lay, y): paste(im, lay, im.width / 2, y, anchor='center'); return y + ink_size(lay)[1]


def rule(im, y, w=70):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).line([(im.width / 2 - w, y), (im.width / 2 + w, y)], fill=255, width=2); im.alpha_composite(gold_fill(m))


def blocks(W, s=1.0):
    """Lista de (camada, altura_y_final) montada num canvas W x Hc; s = escala de letra."""
    return [
        ('cap', 'LOJA', caps_font(int(30 * s), 700), BR, 6),
        ('txt', 'Pausa de 23/12 a 10/01', sans(int(46 * s), 600), INK),
        ('txt', 'voltamos dia 11/01', sans(int(36 * s), 500), PARCEL_COLOR),
        ('rule',),
        ('cap', 'ATENDIMENTO ONLINE', caps_font(int(30 * s), 700), BR, 6),
        ('txt', 'Segue normal', sans(int(46 * s), 600), INK),
        ('txt', 'é só chamar, sem precisar marcar horário', sans(int(34 * s), 500), PARCEL_COLOR),
    ]


def build(W, H, top, s, logo_w, scr, gap, cta_y=None):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); groups = []
    cur = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lg = LOGO0.resize((logo_w, round(LOGO0.height * logo_w / LOGO0.width)), Image.LANCZOS); cur.alpha_composite(lg, ((W - lg.width) // 2, top))
    y = top + lg.height + int(50 * s); groups.append(cur)
    cur = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    y = C(cur, solid_text('RECESSO DE', caps_font(int(46 * s), 600), INK, 10), y)
    y = C(cur, sh(gold_text('Fim de ano', script_font(scr))), y + 4); groups.append(cur)
    y += int(gap * 1.3)
    cur = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for b in blocks(W, s):
        if b[0] == 'rule':
            groups.append(cur); cur = Image.new('RGBA', (W, H), (0, 0, 0, 0)); y += int(gap * 1.6); continue   # sem risco dourado (pedido da Eliz)
        if b[0] == 'cap': y = C(cur, solid_text(b[1], b[2], b[3], b[4]), y) + int(16 * s)
        else: y = C(cur, solid_text(b[1], b[2], b[3]), y) + int(12 * s)
    groups.append(cur)
    cur = Image.new('RGBA', (W, H), (0, 0, 0, 0)); y = (cta_y or y + gap)
    y = C(cur, solid_text('WHATSAPP (41) 99944-1433 · DIRECT', caps_font(int(30 * s), 700), BR, 4), y)
    y = C(cur, sh(gold_text('Boas festas!', script_font(int(scr * 0.62)))), y + int(30 * s)); groups.append(cur)
    print(W, H, 'termina em y', y)
    return groups


# ---------- post 1080x1350 ----------
W, H = 1080, 1350
B = bg(W, H, 700, 560)
post = Image.fromarray(B.astype(np.uint8)).convert('RGBA')
for g in build(W, H, 200, 1.0, 300, 180, 40): post.alpha_composite(g)
save_hq(post, D + 'post-recesso-fim-de-ano.jpg')

# ---------- story 1080x1920 (motion) ----------
W, H, FPS, DUR = 1080, 1920, 30, 12.0
SB = bg(W, H, 980, 760)
G = build(W, H, 410, 1.1, 340, 196, 50)
T0 = [0.2, 0.7, 1.7, 2.7, 3.7]
LA = [(np.asarray(g, np.float32), t) for g, t in zip(G, T0)]


def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


def frame(t):
    f = SB.copy()
    for arr, t0 in LA:
        k = ease((t - t0) / 0.8)
        if k <= 0: continue
        lay = np.roll(arr, int(round((1 - k) * 20)), axis=0); al = lay[..., 3:4] / 255 * k
        f = f * (1 - al) + lay[..., :3] * al
    return np.clip(f, 0, 255).astype(np.uint8)


Image.fromarray(frame(DUR - 0.1)).save(D + 'story-recesso-fim-de-ano.jpg', quality=100, subsampling=0)
if '--prev' in sys.argv: sys.exit()
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', D + 'story-recesso-fim-de-ano.mp4'], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)): enc.stdin.write(frame(n / FPS).tobytes())
enc.stdin.close(); enc.wait(); print('ok')
