"""Story 'Saindo pedido / embalando' (Eliz, 04/12): vídeos IMG_7353 (trechos sem a tela do notebook).
Texto na mesa (parte de baixo, livre de anéis e da sacola), ivory + script dourado sobre véu escuro suave. Sem trilha (Eliz põe música no IG)."""
import sys, subprocess, glob
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *
from story_nativo_lib import emoji

D = '/home/user/print/stories/saindo-pedido/'
SRC = glob.glob('/mnt/user-data/uploads/*/IMG_7353.MOV')[0]
W, H, FPS = 1080, 1920, 30
IVO = (250, 244, 232); GOLDC = (214, 182, 120)
CLIPS = [(0.0, 8.5), (16.0, 23.6)]            # trechos sem notebook


def frames():
    for a, b in CLIPS:
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(a), '-to', str(b), '-i', SRC, '-vf',
                              f'scale={W}:{H}:flags=lanczos,fps={FPS}', '-an', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        while True:
            buf = p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)


def L(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]
def sh(lay_bb, blur=10, alpha=0.55):
    lay, bb = lay_bb; a = lay.getchannel('A'); s = Image.new('RGBA', lay.size, (0, 0, 0, 0)); s.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(s, (0, 3)); o.alpha_composite(lay); return o, bb
def Cem(im, lay, y, em, esz):
    w, h = ink_size(lay); e = emoji(em, esz); x = W / 2 - (e.width + 16) / 2
    paste(im, lay, x, y, anchor='center'); im.alpha_composite(e, (int(x + w / 2 + 16), int(y + h / 2 - e.height / 2))); return y + h


Y0 = 1390
SC = []
a = L(); y = C(a, sh(solid_text('SAINDO PEDIDO', caps_font(54, 700), IVO, 10)), Y0)
C(a, sh(gold_text('Embalado com carinho', script_font(120))), y + 6); SC.append((a, 0.4, 5.2))
a = L(); y = C(a, sh(solid_text('JÁ TEM GENTE SE PROGRAMANDO', caps_font(44, 700), IVO, 6)), Y0)
y = C(a, sh(gold_text('pra fazer aquela surpresa', script_font(108))), y + 6)
SC.append((a, 5.6, 10.6))
a = L(); y = C(a, sh(solid_text('E A SUA, JÁ ESTÁ PLANEJADA?', caps_font(44, 700), IVO, 6)), Y0)
y = Cem(a, sh(gold_text('Chame no direct', script_font(110))), y + 6, '💍', 90)
C(a, sh(solid_text('WHATSAPP (41) 99944-1433', caps_font(30, 700), GOLDC, 5)), y + 22); SC.append((a, 11.0, 99))
SA = [(np.asarray(l, np.float32), t0, t1) for l, t0, t1 in SC]
yy = np.arange(H, dtype=np.float32)[:, None, None]
VEIL = np.clip((yy - 1180) / 420, 0, 1) ** 1.4 * 0.62           # escurece só a mesa embaixo


def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


def comp(fr, t):
    f = fr.astype(np.float32) * (1 - VEIL)
    for arr, t0, t1 in SA:
        k = ease((t - t0) / 0.7) * (1 - ease((t - t1) / 0.4))
        if k <= 0: continue
        lay = np.roll(arr, int(round((1 - ease((t - t0) / 0.7)) * 18)), axis=0); al = lay[..., 3:4] / 255 * k
        f = f * (1 - al) + lay[..., :3] * al
    return np.clip(f, 0, 255).astype(np.uint8)


PREV = '--prev' in sys.argv
enc = None if PREV else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', D + 'story-saindo-pedido.mp4'], stdin=subprocess.PIPE)
for n, fr in enumerate(frames()):
    t = n / FPS; o = comp(fr, t)
    if any(abs(t - p) < 0.5 / FPS for p in (4.5, 9.8, 14.5)): Image.fromarray(o).save(D + f'prev-{t:04.1f}.jpg', quality=90)
    if PREV and t > 15: break
    if not PREV: enc.stdin.write(o.tobytes())
if enc: enc.stdin.close(); enc.wait()
print('ok', n / FPS)
