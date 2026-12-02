"""Story motion 'Boas Festas + horário de fim de ano' — versão natalina diferente (verde-noite + dourado).
Loja: pausa de 23/12 a 10/01, volta 11/01 · Online normal, sem precisar marcar horário. Sem risco dourado (regra 9).
Fundo: verde-esmeralda escuro com o pattern da logo em marca d'água dourada muito sutil; logo original (só reduzida)."""
import sys, subprocess
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, '/home/user/print')
from shimmer_style import *
from story_nativo_lib import emoji

D = '/home/user/print/stories/recesso/'
W, H, FPS, DUR = 1080, 1920, 30, 13.0
IVO = (246, 238, 222); SOFT = (214, 200, 176); GOLDC = (201, 168, 106)

# ---------- fundo verde-noite ----------
yy = np.arange(H, dtype=np.float32)[:, None, None]; xx = np.arange(W, dtype=np.float32)[None, :, None]
r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.42) / H) ** 2)
c_in, c_out = np.array([22, 66, 52], np.float32), np.array([6, 26, 20], np.float32)
k = np.clip(r / 0.75, 0, 1) ** 1.2
base = c_in * (1 - k) + c_out * k
P = Image.open('/home/user/print/assets/pattern-logo.jpg').convert('L')
sc = H / P.height; P = P.resize((round(P.width * sc), H), Image.LANCZOS); P = P.crop(((P.width - W) // 2, 0, (P.width - W) // 2 + W, H))
pm = np.asarray(P, np.float32) / 255.0
pm = np.clip((pm.mean() - pm) * 3.0, 0, 1)[..., None]                 # traços do pattern (mais escuros que o fundo dele)
base = base * (1 - pm * 0.10) + np.array(GOLDC, np.float32) * pm * 0.10
grain = np.random.default_rng(7).normal(0, 2.2, (H, W, 1)).astype(np.float32)
BASE = np.clip(base + grain, 0, 255)


def L(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]
def glow(lay_bb, blur=14, alpha=0.35):
    lay, bb = lay_bb; a = lay.getchannel('A'); g = Image.new('RGBA', lay.size, (201, 168, 106, 0)); g.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(g); o.alpha_composite(lay); return o, bb
def Cem(im, lay, y, em, esz):
    w, h = ink_size(lay); e = emoji(em, esz); x = W / 2 - (e.width + 18) / 2
    paste(im, lay, x, y, anchor='center'); im.alpha_composite(e, (int(x + w / 2 + 18), int(y + h / 2 - e.height / 2))); return y + h


LOGO = Image.open('/home/user/print/marca/logo-oficial.png').convert('RGBA')
LOGO = LOGO.resize((330, round(LOGO.height * 330 / LOGO.width)), Image.LANCZOS)

LAY = []
a = L(); a.alpha_composite(LOGO, ((W - LOGO.width) // 2, 380)); LAY.append((a, 0.2))
y = 380 + LOGO.height + 90
b = L(); y = C(b, glow(gold_text('Boas Festas', script_font(190))), y); LAY.append((b, 0.8))
# máscara só das letras de 'Boas Festas' (sem o halo) para a faixa de luz
_bf = L(); C(_bf, gold_text('Boas Festas', script_font(190)), y - ink_size(gold_text('Boas Festas', script_font(190)))[1])
BF_A = np.asarray(_bf, np.float32)[..., 3] / 255.0
_ys, _xs = np.nonzero(BF_A > 0.05); BF_Y0, BF_Y1, BF_X0, BF_X1 = _ys.min(), _ys.max() + 1, _xs.min(), _xs.max() + 1
BF_A = BF_A[BF_Y0:BF_Y1, BF_X0:BF_X1][..., None]
_gy = np.arange(BF_Y1 - BF_Y0, dtype=np.float32)[:, None, None]; _gx = np.arange(BF_X1 - BF_X0, dtype=np.float32)[None, :, None]
SWEEP_T0, SWEEP_PER, SWEEP_DUR = 1.9, 3.2, 1.3     # 1ª passada depois que o título entra; repete a cada 3,2 s
c = L(); y = Cem(c, solid_text('OBRIGADA POR FAZER PARTE DO NOSSO ANO', caps_font(30, 600), SOFT, 4), y + 40, '🎄', 44); LAY.append((c, 1.6))
y += 120
d = L(); y = C(d, solid_text('NOSSO HORÁRIO DE FIM DE ANO', caps_font(34, 700), GOLDC, 6), y); y += 56
y = C(d, solid_text('LOJA', caps_font(30, 700), GOLDC, 8), y) + 18
y = C(d, solid_text('Pausa de 23/12 a 10/01', sans(52, 600), IVO), y) + 14
y = C(d, solid_text('voltamos dia 11/01', sans(38, 500), SOFT), y); LAY.append((d, 2.8))
y += 70
e = L(); y = C(e, solid_text('ATENDIMENTO ONLINE', caps_font(30, 700), GOLDC, 8), y) + 18
y = C(e, solid_text('Segue normal', sans(52, 600), IVO), y) + 14
y = C(e, solid_text('é só chamar, sem precisar marcar horário', sans(36, 500), SOFT), y); LAY.append((e, 4.0))
y += 80
f = L(); y = C(f, solid_text('WHATSAPP (41) 99944-1433 · DIRECT', caps_font(32, 700), GOLDC, 4), y); LAY.append((f, 5.2))
print('termina em y', y)
LA = [(np.asarray(l, np.float32), t) for l, t in LAY]


def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


def frame(t):
    f_ = BASE.copy()
    for arr, t0 in LA:
        kk = ease((t - t0) / 0.9)
        if kk <= 0: continue
        lay = np.roll(arr, int(round((1 - kk) * 20)), axis=0); al = lay[..., 3:4] / 255 * kk
        f_ = f_ * (1 - al) + lay[..., :3] * al
    if t >= SWEEP_T0:                                     # faixa de luz diagonal correndo pelas letras
        ph = ((t - SWEEP_T0) % SWEEP_PER) / SWEEP_DUR
        if ph <= 1:
            wdt = BF_X1 - BF_X0; pos = -220 + ph * (wdt + 440)
            band = np.exp(-((_gx - pos + 0.45 * _gy) / 55.0) ** 2) * BF_A * 0.85
            reg = f_[BF_Y0:BF_Y1, BF_X0:BF_X1]
            f_[BF_Y0:BF_Y1, BF_X0:BF_X1] = reg * (1 - band) + np.array([255, 247, 222], np.float32) * band
    return np.clip(f_, 0, 255).astype(np.uint8)


Image.fromarray(frame(DUR - 0.1)).save(D + 'story-boas-festas-horario.jpg', quality=100, subsampling=0)
if '--prev' in sys.argv:
    for tt in (2.3, 2.6, 2.9): Image.fromarray(frame(tt)).crop((0, 450, 1080, 800)).save(f'/tmp/claude-0/-home-user/081c4020-c9a3-5394-8b04-d630e012eb6b/scratchpad/sw_{tt}.jpg', quality=85)
    sys.exit()
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', D + 'story-boas-festas-horario.mp4'], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)): enc.stdin.write(frame(n / FPS).tobytes())
enc.stdin.close(); enc.wait(); print('ok')
