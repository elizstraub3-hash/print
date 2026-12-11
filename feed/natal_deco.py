"""Enfeites de Natal desenhados (sem personagem, sem imagem de terceiros) para os fundos verdes.
Bolas penduradas (ouro com a textura da marca, algumas vermelhas), ramo de pinheiro no canto e neve sutil.
Só vão nas áreas livres de texto (topo e cantos de baixo). Nunca sobre foto de cliente."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shimmer_style import gold_fill

RED = (138, 18, 30)


def _shade(size, base_rgba):
    """Esfera: luz vinda de cima à esquerda, borda escurecida (sem estrela/faísca)."""
    s = size; yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    cx = cy = (s - 1) / 2; r = s / 2
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    inside = (d <= 1).astype(np.float32)
    lx, ly = cx - r * 0.35, cy - r * 0.4
    hl = np.exp(-(((xx - lx) ** 2 + (yy - ly) ** 2) / (r * 0.38) ** 2)) * 0.35
    dark = 1 - 0.55 * np.clip(d, 0, 1) ** 2.2
    rgb = np.asarray(base_rgba, np.float32)[..., :3] * dark[..., None] + 255 * hl[..., None]
    a = np.clip((1 - d) * r, 0, 1) * inside * 255
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8), 'RGBA')


def bauble(r, kind='gold'):
    s = 2 * r
    if kind == 'gold':
        m = Image.new('L', (s, s), 0); ImageDraw.Draw(m).ellipse((0, 0, s - 1, s - 1), fill=255)
        base = gold_fill(m)
    else:
        base = Image.new('RGBA', (s, s), (*RED, 255))
    b = _shade(s, base)
    out = Image.new('RGBA', (s, s + r // 2), (0, 0, 0, 0)); out.alpha_composite(b, (0, r // 2))
    cm = Image.new('L', (s, s + r // 2), 0); cw = max(10, r // 2)
    ImageDraw.Draw(cm).rounded_rectangle((r - cw // 2, r // 2 - r // 5, r + cw // 2, r // 2 + r // 8), radius=3, fill=255)
    out.alpha_composite(gold_fill(cm))
    return out


def hang(im, x, length, r, kind='gold'):
    """Bola pendurada do topo por um fio dourado fino."""
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).line([(x, 0), (x, length)], fill=200, width=2)
    im.alpha_composite(gold_fill(m))
    b = bauble(r, kind)
    P = 30                                          # margem p/ o desfoque da sombra não virar quadrado
    a = Image.new('L', (b.width + 2 * P, b.height + 2 * P), 0); a.paste(b.getchannel('A'), (P, P))
    sh = Image.new('RGBA', a.size, (0, 0, 0, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.45)))
    im.alpha_composite(sh, (int(x - r + 6 - P), int(length - r // 5 + 10 - P)))
    im.alpha_composite(b, (int(x - r), int(length - r // 5)))


def pine(im, corner='br', scale=1.0, seed=1):
    """Ramo de pinheiro saindo do canto, agulhas em verdes variados com sombra."""
    W, H = im.size; rng = np.random.default_rng(seed)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sx = W + 20 if corner[1] == 'r' else -20; sy = H + 20 if corner[0] == 'b' else -20
    dirx = -1 if corner[1] == 'r' else 1; diry = -1 if corner[0] == 'b' else 1
    L = 520 * scale
    def stem(x0, y0, ang, length, w, depth):
        pts = []
        for i in range(60):
            t = i / 59; a = ang + 0.25 * math.sin(t * 2.2)
            pts.append((x0 + math.cos(a) * length * t, y0 + math.sin(a) * length * t))
        d.line(pts, fill=(70, 52, 30, 255), width=int(w))
        for i, (px, py) in enumerate(pts[4:], 4):
            t = i / 59; nl = (46 - 20 * t) * scale
            for side in (-1, 1):
                for k in range(2):
                    a = ang + side * (0.95 + rng.uniform(-0.18, 0.18)) + (0.25 if side > 0 else -0.25) * k * 0.4
                    g = rng.integers(0, 40)
                    col = (int(26 + g * 0.6), int(92 + g), int(58 + g * 0.5), 255)
                    d.line([(px, py), (px + math.cos(a) * nl, py + math.sin(a) * nl)], fill=col, width=max(2, int(3 * scale)))
        if depth:
            for t in (0.3, 0.55, 0.78):
                i = int(t * 59); px, py = pts[i]
                stem(px, py, ang + rng.choice([-1, 1]) * rng.uniform(0.6, 0.9), length * (0.45 - 0.1 * t), w * 0.6, depth - 1)
    base_ang = math.atan2(diry * 0.55, dirx * 1.0)
    stem(sx, sy, base_ang, L, 7 * scale, 1)
    stem(sx, sy, base_ang + diry * dirx * 0.5, L * 0.8, 6 * scale, 1)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(lay.getchannel('A').filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.5)))
    im.alpha_composite(sh, (6 * dirx * -1, 10)); im.alpha_composite(lay)
    return sx + dirx * L * 0.55, sy + diry * L * 0.3          # ponto no ramo para uma bola


def snow(im, n=90, seed=3, avoid=None, alpha=0.35):
    """Neve bem sutil: pontinhos suaves; 'avoid' = (y0, y1) faixa do texto sem neve."""
    W, H = im.size; rng = np.random.default_rng(seed)
    lay = Image.new('L', im.size, 0); d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if avoid and avoid[0] < y < avoid[1] and W * 0.12 < x < W * 0.88: continue
        r = rng.uniform(1.5, 4.5); d.ellipse((x - r, y - r, x + r, y + r), fill=int(255 * rng.uniform(0.5, 1)))
    lay = lay.filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: int(v * alpha))
    w = Image.new('RGBA', im.size, (250, 248, 240, 0)); w.putalpha(lay); im.alpha_composite(w)


def decorate(im, side, seed=0, text_band=(330, 1000)):
    """side: 'left' (enfeite no canto esquerdo), 'right' ou 'both'. Topo: bolas; base: pinheiro."""
    W, H = im.size
    snow(im, seed=seed + 3, avoid=text_band)
    if side in ('left', 'both'):
        hang(im, 120, 190, 46, 'gold'); hang(im, 225, 120, 34, 'red'); hang(im, 320, 70, 26, 'gold')
    if side in ('right', 'both'):
        hang(im, W - 120, 200, 46, 'gold'); hang(im, W - 225, 115, 34, 'red'); hang(im, W - 320, 65, 26, 'gold')
    if side == 'top':
        hang(im, 160, 150, 38, 'gold'); hang(im, 270, 85, 28, 'red')
        hang(im, W - 160, 150, 38, 'gold'); hang(im, W - 270, 85, 28, 'red')


def png(im, name, w, cx, bottom, shadow=True):
    """Cola um PNG de /assets/natal-pngs (recorte pronto) com largura w, centro x=cx, base em y=bottom.
    Só reduz (nunca amplia) e aplica uma sombra suave de contato no chão."""
    from PIL import Image, ImageFilter
    p = Image.open(f'/home/user/print/assets/natal-pngs/{name}.png').convert('RGBA')
    bb = p.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox(); p = p.crop(bb)
    w = min(w, p.width); p = p.resize((w, round(p.height * w / p.width)), Image.LANCZOS)
    p.putalpha(p.getchannel('A').point(lambda v: min(255, int(v * 1.01 + 0.5))))
    x, y = int(cx - p.width / 2), int(bottom - p.height)
    if shadow:
        s = Image.new('RGBA', im.size, (0, 0, 0, 0)); from PIL import ImageDraw
        ImageDraw.Draw(s).ellipse((cx - w * 0.42, bottom - 14, cx + w * 0.42, bottom + 14), fill=(0, 0, 0, 110))
        im.alpha_composite(s.filter(ImageFilter.GaussianBlur(14)))
    im.alpha_composite(p, (x, y))
    return y
