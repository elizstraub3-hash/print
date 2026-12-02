"""VERSÃO LETRA (Eliz, 02/12): legendas com o trecho que ela enviou, SEM áudio (ela põe a música no Instagram).
Reels 'Era o que faltava no dedo dela' — Anel Coração (vídeo IMG_2295, 4K HEVC vertical).
Estabilizado a pedido da Eliz (vidstab 2 passes, zoom automático mínimo ~4%) -> estab.mp4.
Legendas no estilo preferido: branco grosso com contorno preto. Fecho: pattern + logo original + ficha técnica. Trilha suave.
Dados da Eliz: ~2,7 g · 20 pedras de 1,25 mm nas laterais · pedra central moissanite coração. Preço: não informado (não entra)."""
import sys, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/user/print')
from shimmer_style import *
from story_nativo_lib import emoji

D = '/home/user/print/reels/coracao/'
W, H, FPS = 1080, 1920, 30
SLOW = 1.15
INK = (58, 45, 34); BR = (118, 88, 38); IV = (250, 247, 241)
PREV = [float(x) for x in sys.argv[1:]]
CAPS_T = [(0.3, ['Eu quero te amar', 'Eu vou me entregar'], None),
          (5.6, ['Vai chegar a hora', 'Eu sinto que vou'], None),
          (10.9, ['Te dar muito amor', 'Mas não é agora'], '💍')]
END = 4.2


def outline(lines, size=68, y=300, em=None):
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(out); fnt = sans(size, 800)
    for i, ln in enumerate(lines):
        w = fnt.getlength(ln); e = emoji(em, int(size * 1.05)) if (em and i == len(lines) - 1) else None
        ew = (e.width + 12) if e else 0; x = (W - w - ew) / 2
        d.text((x, y), ln, font=fnt, fill=(255, 255, 255, 255), stroke_width=max(4, size // 12), stroke_fill=(0, 0, 0, 255))
        if e: out.alpha_composite(e, (int(x + w + 12), int(y + size * 0.05)))
        y += int(size * 1.22)
    return np.asarray(out, np.float32)


# ---------- fecho: pattern + logo + ficha ----------
P = Image.open('/home/user/print/assets/pattern-logo.jpg').convert('RGB')
sc = H / P.height; P = P.resize((round(P.width * sc), H), Image.LANCZOS); P = P.crop(((P.width - W) // 2, 0, (P.width - W) // 2 + W, H))
a = np.asarray(P, np.float32); yy = np.arange(H, dtype=np.float32)[:, None, None]; xx = np.arange(W, dtype=np.float32)[None, :, None]
g = np.exp(-(((xx - W / 2) / 540) ** 2 + ((yy - 900) / 520) ** 2)) * 0.82
E = Image.fromarray((a * (1 - g) + np.array(IV, np.float32) * g).astype(np.uint8)).convert('RGBA')
LOGO = Image.open('/home/user/print/marca/logo-oficial.png').convert('RGBA'); E.alpha_composite(LOGO, ((W - LOGO.width) // 2, 450))
y = 690
t = solid_text('ANEL', caps_font(50, 600), INK, 10); paste(E, t, W / 2, y, anchor='center'); y += ink_size(t)[1] + 8
t = gold_text('Coração', script_font(200)); paste(E, t, W / 2, y, anchor='center'); y += ink_size(t)[1] + 34
for txt in ['OURO 18K · APROX. 2,7 G', 'PEDRA CENTRAL MOISSANITE CORAÇÃO', '20 PEDRAS DE 1,25 MM NAS LATERAIS', 'GARANTIA VITALÍCIA']:
    t = solid_text(txt, caps_font(32, 600), INK, 4); paste(E, t, W / 2, y, anchor='center'); y += ink_size(t)[1] + 18
y += 26
t = solid_text('CHAME NO DIRECT · LINK NA BIO', caps_font(36, 700), BR, 4); paste(E, t, W / 2, y, anchor='center'); y += ink_size(t)[1] + 22
t = solid_text('até 10x sem juros · 10% off no PIX', sans(32, 500), PARCEL_COLOR); paste(E, t, W / 2, y, anchor='center')
ENDA = np.asarray(E.convert('RGB'), np.float32)


def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


vf = f"setpts=PTS*{SLOW},fps={FPS}"
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', D + 'estab.mp4', '-vf', vf, '-an', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
fr = []
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    fr.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
fr = fr[:-3]                                     # descarta o finzinho tremido
CAPS = [(t0, outline(ln, em=em)) for t0, ln, em in CAPS_T]
TOTAL = len(fr) / FPS + END
enc = None if PREV else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-an', D + '_v.mp4'], stdin=subprocess.PIPE)
n_out = 0
clip_end = len(fr) / FPS
for j, x in enumerate(fr):
    t = j / FPS; img = x.astype(np.float32)
    for i, (t0, cap) in enumerate(CAPS):
        t1 = CAPS[i + 1][0] if i + 1 < len(CAPS) else clip_end
        if not (t0 <= t < t1): continue
        kk = ease((t - t0) / 0.35) * (1 - ease((t - (t1 - 0.25)) / 0.25))
        capr = np.roll(cap, int((1 - min(kk, 1)) * 18), axis=0); al = capr[..., 3:4] / 255 * kk
        img = img * (1 - al) + capr[..., :3] * al
    o = np.clip(img, 0, 255).astype(np.uint8)
    if PREV:
        if any(abs(t - p) < 0.5 / FPS for p in PREV): Image.fromarray(o).save(f'/tmp/claude-0/-home-user/081c4020-c9a3-5394-8b04-d630e012eb6b/scratchpad/co_{t:05.2f}.jpg', quality=85)
    else: enc.stdin.write(o.tobytes())
    n_out += 1
tail = fr[-1].astype(np.float32)
for j in range(int(END * FPS)):
    k = ease(j / 15); o = np.clip(tail * (1 - k) + ENDA * k, 0, 255).astype(np.uint8); tg = n_out / FPS
    if PREV:
        if any(abs(tg - p) < 0.5 / FPS for p in PREV): Image.fromarray(o).save(f'/tmp/claude-0/-home-user/081c4020-c9a3-5394-8b04-d630e012eb6b/scratchpad/co_{tg:05.2f}.jpg', quality=85)
    else: enc.stdin.write(o.tobytes())
    n_out += 1
TOTAL = n_out / FPS
if PREV: print('prev ok', TOTAL); sys.exit()
enc.stdin.close(); enc.wait()

subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', D + '_v.mp4', '-c:v', 'copy', '-movflags', '+faststart', D + 'reels-anel-coracao-letra-sem-audio.mp4'], check=True)
os.remove(D + '_v.mp4'); print('ok', TOTAL)
