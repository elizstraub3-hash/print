"""Story único de Natal, 60 s (6 cenas de 10 s), 1080x1920.
Neve caindo, pisca-pisca amarelo no topo, Papai Noel espiando do canto (corte dele sempre fora da tela).
Textos longe do topo (luzes) e da barra de resposta; nada encosta no anel; foto só reduzida."""
import sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/print'); sys.path.insert(0, '/home/user/print/feed')
from shimmer_style import *
from natal_deco import png

D = '/home/user/print/stories/natal-60s/'
W, H, FPS = 1080, 1920, 30
SCENE, XF = 10.0, 0.7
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
BG = bg()


def halo(lay_bb, blur=16, alpha=0.38):
    lay, bb = lay_bb; a = lay.getchannel('A'); g = Image.new('RGBA', lay.size, (*GOLDC, 0))
    g.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.alpha_composite(g); o.alpha_composite(lay); return o, bb
def caps(t, s, col=GOLDC, tr=6, w=700): return solid_text(t, caps_font(s, w), col, tr)
def txt(t, s, col=IVO, w=500): return solid_text(t, sans(s, w), col)
def L(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def C(im, lay, y): paste(im, lay, W / 2, y, anchor='center'); return y + ink_size(lay)[1]
def groups(groups_, y):
    """groups_: lista de (atraso_s, [(layer, gap), ...], gap_depois). Cada grupo vira uma camada que entra no seu tempo."""
    out = []
    for t0, items, after in groups_:
        lay = L()
        for l, g in items: y = C(lay, l, y) + g
        y += after; out.append((np.asarray(lay, np.float32), t0))
    return out, y


# ---------- Papai Noel no canto (corte da imagem sempre abaixo da tela) ----------
SP = Image.open('/home/user/print/assets/natal-pngs/papai-noel.png').convert('RGBA').crop((0, 0, 1024, 980))
SP = SP.resize((470, round(980 * 470 / 1024)), Image.LANCZOS).rotate(12, resample=Image.BICUBIC, expand=True)
SPX, SPY = W - SP.width + 95, H - 430
def santa_layer(bubble):
    lay = L()
    sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); a = SP.getchannel('A').point(lambda v: v * 80 // 255)
    s = Image.new('RGBA', SP.size, (0, 0, 0, 0)); s.putalpha(a); sh.alpha_composite(s, (SPX - 16, SPY + 10))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); lay.alpha_composite(SP, (SPX, SPY))
    if bubble:
        b = Image.new('RGBA', (370, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle((4, 4, 320, 114), 55, fill=(250, 245, 236, 245), outline=GOLDC, width=3)
        d.polygon([(246, 100), (356, 152), (286, 106)], fill=(250, 245, 236, 245)); d.line([(246, 104), (356, 152), (288, 110)], fill=GOLDC, width=3)
        t, _ = solid_text('Ho ho ho!', script_font(56), (150, 22, 34)); b.alpha_composite(t, ((324 - t.width) // 2, 4 + (110 - t.height) // 2))
        lay.alpha_composite(b, (395, 1425))
    return lay


# ---------- pisca-pisca no topo ----------
def swag(x0, x1, y, sag, n):
    pts = []
    for i in range(n):
        u = i / (n - 1); pts.append((x0 + (x1 - x0) * u, y + sag * 4 * u * (1 - u)))
    return pts
WIRE = swag(-30, 560, 40, 120, 60) + swag(520, 1110, 40, 120, 60)
BULBS = swag(-10, 540, 40, 120, 10)[1:-1] + swag(540, 1090, 40, 120, 10)[1:-1]
BH = 260                                                       # faixa do topo onde as luzes vivem
wire = Image.new('RGBA', (W, BH), (0, 0, 0, 0)); ImageDraw.Draw(wire).line(WIRE, fill=(20, 40, 30, 255), width=4)
def lights(t):
    glow = Image.new('L', (W, BH), 0); core = Image.new('L', (W, BH), 0)
    dg, dc = ImageDraw.Draw(glow), ImageDraw.Draw(core)
    for i, (x, y) in enumerate(BULBS):
        k = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.55 * t + (0 if i % 2 else math.pi) + i * 0.4))
        y += 14
        dg.ellipse((x - 26, y - 26, x + 26, y + 26), fill=int(150 * k))
        dc.ellipse((x - 9, y - 13, x + 9, y + 13), fill=int(110 + 145 * k))
    g = np.asarray(glow.filter(ImageFilter.GaussianBlur(14)), np.float32)[..., None] / 255
    c = np.asarray(core.filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255
    return g, c
WIRE_A = np.asarray(wire, np.float32)
SOCKETS = L(); d = ImageDraw.Draw(SOCKETS)
for x, y in BULBS: d.rectangle((x - 6, y + 0, x + 6, y + 6), fill=(40, 52, 40, 255))
SOCK = np.asarray(SOCKETS, np.float32)[:BH]


# ---------- cenas ----------
def scene_bg(im_props=()):
    im = BG.copy()
    for name, w, cx, bottom in im_props: png(im, name, w, cx, bottom)
    return np.asarray(im, np.float32)[..., :3]

S = []
# 1 · abertura
lay, _ = groups([(0.3, [(caps('DESDE JÁ, A SHIMMER', 38), 14), (caps('DESEJA A VOCÊ', 38), 40)], 0),
                 (1.0, [(halo(gold_text('um Natal', script_font(190))), 0), (halo(gold_text('brilhante', script_font(190))), 60)], 0),
                 (2.0, [(txt('cheio de amor e das pessoas', 46), 14), (txt('que você mais ama.', 46), 0)], 0)], 420)
S.append(dict(base=scene_bg(), layers=lay, santa=santa_layer(True), avoid=(80, 380, 1000, 1330)))
# 2 · presentear
lay, _ = groups([(0.3, [(caps('QUER PRESENTEAR', 44), 26)], 0),
                 (0.9, [(halo(gold_text('alguém especial?', script_font(140))), 70)], 0),
                 (1.8, [(txt('Temos diversos modelos de', 46), 14), (txt('joias personalizadas,', 46), 14), (txt('feitas sob medida.', 46), 50)], 0),
                 (2.8, [(caps('ALIANÇAS · SOLITÁRIOS · JOIAS', 30, SOFT, 5, 600), 14), (caps('EM OURO 18K', 30, SOFT, 5, 600), 0)], 0)], 400)
S.append(dict(base=scene_bg([('presentes', 470, 400, 1720)]), layers=lay, santa=santa_layer(False), avoid=(80, 380, 1000, 1320)))
# 3 · pagamento
lay, _ = groups([(0.3, [(caps('PAGAMENTO', 46), 24)], 0),
                 (0.9, [(halo(gold_text('Facilitado', script_font(210))), 90)], 0),
                 (1.8, [(txt('10% de desconto no PIX', 60, IVO, 600), 26)], 0),
                 (2.5, [(txt('10x sem juros', 60, IVO, 600), 26)], 0),
                 (3.2, [(txt('Garantia vitalícia', 46, SOFT), 0)], 0)], 430)
S.append(dict(base=scene_bg([('arvore', 300, 380, 1740)]), layers=lay, santa=santa_layer(False), avoid=(80, 380, 1000, 1230)))
# 4 · Serena na foto
src = Image.open('/home/user/print/serena-classico/fotos/novas-0812/serena-57.jpg').convert('RGB')
cw = src.height * W / H; x0 = (src.width - cw) / 2
ph = np.asarray(src.resize((W, H), Image.LANCZOS, box=(x0, 0, x0 + cw, src.height)), np.float32)
a = np.zeros((H, 1, 1), np.float32); a[:620, 0, 0] = np.linspace(0.85, 0, 620)
ph = ph * (1 - a) + np.array([10, 34, 26], np.float32) * a
lay, _ = groups([(0.3, [(caps('SOLITÁRIO', 46, (236, 222, 190), 8, 600), 4)], 0),
                 (0.8, [(halo(gold_text('Serena', script_font(200))), 0)], 0)], 290)
S.append(dict(base=ph, layers=lay, santa=santa_layer(True), avoid=(130, 260, 950, 1500)))
# 5 · ainda dá tempo
lay, _ = groups([(0.3, [(caps('VAI PEDIR ELA EM CASAMENTO', 34, GOLDC, 5), 14), (caps('NO NATAL?', 34, GOLDC, 5), 40)], 0),
                 (1.0, [(halo(gold_text('Ainda dá tempo', script_font(150))), 80)], 0),
                 (1.8, [(caps('SOLITÁRIO SERENA', 32, SOFT, 6, 600), 30), (txt('À VISTA NO PIX', 30, SOFT, 700), 14),
                        (txt('R$ 1.799,10', 92, IVO, 600), 18), (txt('ou 10x de R$ 199,90 sem juros', 42, SOFT), 46)], 0),
                 (2.8, [(caps('OURO 18K · GARANTIA VITALÍCIA', 30, SOFT, 4, 600), 0)], 0)], 400)
S.append(dict(base=scene_bg([('presentes', 330, 330, 1740)]), layers=lay, santa=santa_layer(False), avoid=(60, 380, 1020, 1400)))
# 6 · obrigada + contato
logo = Image.open('/home/user/print/marca/logo-oficial.png').convert('RGBA'); logo = logo.resize((340, round(logo.height * 340 / logo.width)), Image.LANCZOS)
b6 = BG.copy(); b6.alpha_composite(logo, ((W - 340) // 2, 330)); png(b6, 'arvore', 240, 330, 1740)
lay, _ = groups([(0.3, [(halo(gold_text('Obrigada', script_font(220))), 30)], 0),
                 (1.0, [(caps('A TODOS OS NOSSOS CLIENTES,', 32, GOLDC, 6), 14), (caps('PARCEIROS E AMIGOS', 32, GOLDC, 6), 60)], 0),
                 (2.0, [(txt('Fale com a gente e garanta', 44), 14), (txt('o presente perfeito', 44), 50)], 0),
                 (2.8, [(caps('ATENDIMENTO COM HORA MARCADA', 30, SOFT, 5, 600), 20), (caps('WHATSAPP (41) 99944-1433', 36, GOLDC, 5), 0)], 0)], 330 + logo.height + 70)
S.append(dict(base=np.asarray(b6, np.float32)[..., :3], layers=lay, santa=santa_layer(False), avoid=(80, 300, 1000, 1400)))
for s in S: s['santa'] = np.asarray(s['santa'], np.float32)


# ---------- neve ----------
rng = np.random.default_rng(5); NF = 170
FL = np.c_[rng.uniform(0, W, NF), rng.uniform(0, H, NF), rng.uniform(1.8, 5.0, NF), rng.uniform(45, 120, NF), rng.uniform(0, 6.28, NF)]
def snow(t, av):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for x0, y0, r, v, ph_ in FL:
        y = (y0 + v * t) % H; x = x0 + 16 * np.sin(t * 0.8 + ph_)
        if av[0] < x < av[2] and av[1] < y < av[3]: continue
        d.ellipse((x - r, y - r, x + r, y + r), fill=210)
    return (np.asarray(m.filter(ImageFilter.GaussianBlur(1.3)), np.float32) / 255 * 0.55)[..., None]


def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def over(f, arr, k=1.0, dy=0):
    if dy: arr = np.roll(arr, dy, axis=0)
    al = arr[..., 3:4] / 255 * k; return f * (1 - al) + arr[..., :3] * al
def scene_frame(i, lt, t):
    s = S[i]; f = s['base'].copy()
    sn = snow(t, s['avoid']); f = f * (1 - sn) + np.array([252, 250, 244], np.float32) * sn
    for arr, t0 in s['layers']:
        k = ease((lt - t0) / 0.9)
        if k > 0: f = over(f, arr, k, int(round((1 - k) * 22)))
    # Papai Noel "respira" de leve (sobe 6 px e volta)
    f = over(f, s['santa'], 1.0, int(round(-6 * (0.5 + 0.5 * math.sin(t * 1.6)))))
    return f
def frame(t):
    i = min(int(t // SCENE), len(S) - 1); lt = t - i * SCENE
    f = scene_frame(i, lt, t)
    if lt > SCENE - XF and i + 1 < len(S):
        k = (lt - (SCENE - XF)) / XF; f = f * (1 - k) + scene_frame(i + 1, lt - SCENE, t) * k
    if t < 0.6: f = f * (0.2 + 0.8 * ease(t / 0.6))
    if t > len(S) * SCENE - 0.8: f = f * (0.25 + 0.75 * ease((len(S) * SCENE - t) / 0.8))
    # pisca-pisca
    top = f[:BH]; top = over(top, WIRE_A); top = over(top, SOCK)
    g, c = lights(t)
    top = top + np.array([255, 196, 90], np.float32) * g * 0.55
    top = top * (1 - c) + np.array([255, 222, 130], np.float32) * c
    f[:BH] = top
    return np.clip(f, 0, 255).astype(np.uint8)


if len(sys.argv) > 1 and sys.argv[1] == 'quadros':
    for i in range(len(S)):
        Image.fromarray(frame(i * SCENE + 6)).save(f'{D}quadro-{i + 1}.jpg', quality=92)
    sys.exit()
DUR = len(S) * SCENE
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
    '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '128k', D + 'story-natal-shimmer-60s.mp4'], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)):
    enc.stdin.write(frame(n / FPS).tobytes())
    if n % 300 == 0: print('frame', n, flush=True)
enc.stdin.close(); enc.wait(); print('ok')
