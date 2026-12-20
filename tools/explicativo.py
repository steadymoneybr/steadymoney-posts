"""Vídeo EXPLICATIVO ANIMADO (formato aprovado pelo Vini em 13/12/2026, inspirado no Reel de ~270 mil views
"Pré-fixado 15% ou IPCA+ 7,7%?" do @ciclosdabolsa). Regras de roteiro em EXPLICATIVO.md.

Uso:
  python3 tools/explicativo.py posts/AAAA-MM-DD-slug/roteiro.json posts/AAAA-MM-DD-slug/video.mp4 [--check]
  --check  não gera o vídeo: salva video-check<N>.jpg (último quadro de cada cena) e capa-video.jpg para conferir.

O vídeo final já sai com: narração (voz Lucas, se ELEVENLABS_API_KEY existir), legenda palavra a palavra
sincronizada, trilha padrão baixinha e capa-video.jpg (o 1º quadro do gancho + etiqueta da categoria).
Depois rode tools/capa_inicio.py como sempre.
"""
import json, math, os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narracao
from categorias import cat, label, rgb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
CREME = (251, 249, 244); PAPEL = (244, 239, 228); NAVY = (27, 42, 65); GOLD = (156, 122, 60)
GOLD_L = (226, 182, 84); INK = (43, 43, 43); LINE = (222, 216, 201); WHITE = (255, 255, 255)
SOMBRA = (214, 205, 186)
CORES = {'navy': NAVY, 'gold': GOLD_L, 'dourado': GOLD_L, 'verde': (62, 124, 89), 'green': (62, 124, 89),
         'vermelho': (181, 71, 58), 'red': (181, 71, 58), 'creme': CREME, 'cinza': (138, 143, 150), 'branco': WHITE}
TXT_SOBRE = {'navy': CREME, 'verde': WHITE, 'green': WHITE, 'vermelho': WHITE, 'red': WHITE, 'cinza': WHITE,
             'gold': NAVY, 'dourado': NAVY, 'creme': NAVY, 'branco': NAVY}
ANTON = os.path.join(ROOT, 'assets', 'fonts', 'Anton-Regular.ttf')
LORA = '/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'
DJB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
CAP_Y = 1300          # centro da legenda (acima da interface do TikTok/Reels)
POP = 0.28            # duração da entrada de cada elemento (s)

_fc = {}
def A(size):
    k = ('a', size)
    if k not in _fc: _fc[k] = ImageFont.truetype(ANTON, size)
    return _fc[k]
def LO(size):
    k = ('l', size)
    if k not in _fc:
        f = ImageFont.truetype(LORA, size)
        try: f.set_variation_by_name('Bold')
        except Exception: pass
        _fc[k] = f
    return _fc[k]
def DB(size):
    k = ('d', size)
    if k not in _fc: _fc[k] = ImageFont.truetype(DJB, size)
    return _fc[k]

_m = ImageDraw.Draw(Image.new('RGB', (4, 4)))
def tw(t, f): return _m.textlength(t, font=f)
def cor(n, d=NAVY): return CORES.get((n or '').lower(), d) if isinstance(n, str) else (tuple(n) if n else d)
def txt_sobre(n): return TXT_SOBRE.get((n or 'navy').lower(), WHITE)
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0.0, min(1.0, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def brl(v, casas=0):
    s = f'{abs(v):,.{casas}f}'.replace(',', '#').replace('.', ',').replace('#', '.'); return ('-' if v < 0 else '') + s


def fit(text, maker, start, minsize, maxw):
    s = start
    while s > minsize and tw(text, maker(s)) > maxw: s -= 2
    return maker(s)


# ---------- fundo (papel creme com textura leve, igual em todo vídeo) ----------
def fundo():
    import random
    rnd = random.Random(7)
    im = Image.new('RGB', (W // 4, H // 4), PAPEL); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            n = rnd.randint(-5, 5); px[x, y] = tuple(max(0, min(255, c + n)) for c in PAPEL)
    im = im.filter(ImageFilter.GaussianBlur(1.2)).resize((W, H), Image.BICUBIC)
    v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse((-300, -200, W + 300, H + 200), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(160))
    escuro = Image.new('RGB', (W, H), (226, 218, 200))
    return Image.composite(im, escuro, v)


# ---------- peças: cada elemento vira um "adesivo" RGBA (com sombra chapada) ----------
def adesivo(w, h, fill, borda=NAVY, r=26, bw=5, sombra=12):
    im = Image.new('RGBA', (w + sombra + 4, h + sombra + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((sombra, sombra, w + sombra - 1, h + sombra - 1), r, fill=SOMBRA + (255,))
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill + (255,), outline=(borda + (255,)) if bw else None, width=bw)
    return im, d


def centro_txt(d, cx, cy, t, f, fill, stroke=0, sc=None):
    d.text((cx, cy), t, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=sc)


def faixa_img(texto, nome='navy', size=84, maxw=940):
    f = fit(texto.upper(), A, size, 44, maxw - 80)
    w = int(tw(texto.upper(), f) + 80); h = int(size * 1.45)
    im, d = adesivo(w, h, cor(nome), NAVY, 18, 0 if nome == 'navy' else 5, 10)
    centro_txt(d, w / 2, h / 2 + 2, texto.upper(), f, txt_sobre(nome) + (255,))
    return im.rotate(1.2, resample=Image.BICUBIC, expand=True)


class El:
    """Elemento da cena. sprite(p) devolve (imagem RGBA, x, y) do canto superior esquerdo; p = progresso 0..1."""
    dur = POP
    def __init__(s, e): s.e = e
    def at(s, img, cx, cy): return img, int(cx - img.width / 2), int(cy - img.height / 2)


class Faixa(El):
    def __init__(s, e):
        super().__init__(e); s.img = faixa_img(e['texto'], e.get('cor', 'navy'), e.get('tamanho', 84))
    def sprite(s, p): return s.at(s.img, W / 2, s.e.get('y', 230))


class Texto(El):
    def __init__(s, e):
        super().__init__(e); size = e.get('tamanho', 90); c = cor(e.get('cor', 'navy'))
        linhas = e['texto'].upper().split('\n'); f = A(size)
        for _ in range(30):
            if max(tw(l, f) for l in linhas) <= 960: break
            size -= 4; f = A(size)
        h = int(len(linhas) * size * 1.2 + 20); im = Image.new('RGBA', (1000, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, l in enumerate(linhas):
            centro_txt(d, 500, size * 0.6 + 10 + i * size * 1.2, l, f, c + (255,))
        s.img = im
    def sprite(s, p): return s.at(s.img, W / 2, s.e.get('y', 700))


class Cards(El):
    """Cartões lado a lado: rótulo (etiqueta colorida) + valor grande + nota. Opcional "meio": "?", "x", "=", "≠"."""
    def __init__(s, e):
        super().__init__(e); it = e['itens']; n = len(it)
        gap = 110 if e.get('meio') and n == 2 else 30
        cw = int(min(420, (1000 - gap * (n - 1)) / n)); ch = e.get('altura', 330 if n <= 2 else 280)
        s.cards = []
        for c in it:
            im, d = adesivo(cw, ch, WHITE)
            nome = c.get('cor', 'navy'); fr = fit(c.get('rotulo', '').upper(), A, 46 if n <= 2 else 36, 24, cw - 40)
            d.rounded_rectangle((0, 0, cw - 1, 84 if n <= 2 else 70), 26, fill=cor(nome) + (255,))
            d.rectangle((0, 40, cw - 1, 84 if n <= 2 else 70), fill=cor(nome) + (255,))
            d.rounded_rectangle((0, 0, cw - 1, ch - 1), 26, outline=NAVY + (255,), width=5)
            centro_txt(d, cw / 2, (84 if n <= 2 else 70) / 2 + 2, c.get('rotulo', '').upper(), fr, txt_sobre(nome) + (255,))
            fv = fit(str(c['valor']), A, 150 if n <= 2 else 104, 40, cw - 40)
            top = 84 if n <= 2 else 70; nota = c.get('nota')
            cy = top + (ch - top) / 2 - (22 if nota else 0)
            centro_txt(d, cw / 2, cy, str(c['valor']), fv, cor(c.get('cor_valor', 'navy')) + (255,))
            if nota:
                fn = fit(nota, DB, 30, 18, cw - 30); centro_txt(d, cw / 2, ch - 42, nota, fn, (90, 90, 90, 255))
            s.cards.append(im)
        s.cw, s.gap, s.n = cw, gap, n
        s.meio = e.get('meio')
        s.cy = e.get('y', 600)
        s.dur = POP + 0.12 * (n - 1)

    def sprite(s, p):
        tot = s.n * s.cw + (s.n - 1) * s.gap; x0 = (W - tot) / 2
        im = Image.new('RGBA', (W, 520), (0, 0, 0, 0))
        for i, c in enumerate(s.cards):
            q = ease((p * s.dur - 0.12 * i) / POP) if s.dur else 1
            if q <= 0: continue
            k = 0.6 + 0.4 * back((p * s.dur - 0.12 * i) / POP)
            cc = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))), Image.BICUBIC) if k != 1 else c
            cx = x0 + i * (s.cw + s.gap) + s.cw / 2
            im.alpha_composite(cc, (int(cx - cc.width / 2), int(260 - cc.height / 2)))
        if s.meio and s.n == 2 and p >= 0.5:
            d = ImageDraw.Draw(im); f = A(130)
            centro_txt(d, W / 2, 255, s.meio, f, GOLD_L + (255,), 6, NAVY + (255,))
        return im, 0, int(s.cy - 260)


class Barras(El):
    """Colunas que crescem: itens [{rotulo, valor, texto, cor}], coroa: [índices], max opcional."""
    dur = 1.0
    def __init__(s, e):
        super().__init__(e); s.it = e['itens']; s.max = e.get('max') or max(abs(i['valor']) for i in s.it)
        s.base = e.get('y', 1120); s.alt = e.get('altura', 470); s.coroa = set(e.get('coroa', []))
        s.atr = [0.1 * i for i in range(len(s.it))]   # atraso de cada coluna (s); item com 'em' entra junto com a palavra
    def sprite(s, p):
        lg = s.e.get('largura', 980); n = len(s.it); bw = min(220, int((lg - 160) / n)); gap = min(260, (lg - n * bw) / max(1, n - 1)) if n > 1 else 0
        x0 = (W - (n * bw + (n - 1) * gap)) / 2
        im = Image.new('RGBA', (W, s.alt + 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im); b = s.alt + 150
        d.rounded_rectangle((40, b, W - 40, b + 14), 7, fill=NAVY + (255,))
        for i, c in enumerate(s.it):
            q = ease((p * s.dur - s.atr[i]) / 0.7); h = max(30, s.alt * abs(c['valor']) / s.max * q)
            x = x0 + i * (bw + gap); col = cor(c.get('cor', 'navy'))
            d.rounded_rectangle((x + 10, b - h + 10, x + bw + 10, b), 14, fill=SOMBRA + (255,))
            d.rounded_rectangle((x, b - h, x + bw, b), 14, fill=col + (255,), outline=NAVY + (255,), width=4)
            if q > 0.6:
                t = c.get('texto', brl(c['valor'])); f = fit(t, A, 60, 30, bw + 50)
                centro_txt(d, x + bw / 2, b - h - 45, t, f, NAVY + (255,))
                if i in s.coroa and q > 0.95:
                    coroa(d, x + bw / 2, b - h - 120)
            fr = fit(c['rotulo'].upper(), A, 42, 24, bw + 40)
            centro_txt(d, x + bw / 2, b + 55, c['rotulo'].upper(), fr, NAVY + (255,))
        return im, 0, int(s.base - b)


def coroa(d, cx, cy, k=1.0):
    pts = [(-45, 25), (-45, -15), (-22, 5), (0, -30), (22, 5), (45, -15), (45, 25)]
    d.polygon([(cx + x * k, cy + y * k) for x, y in pts], fill=GOLD_L + (255,), outline=NAVY + (255,), width=4)


class Medidor(El):
    """Velocímetro: de, ate, marcas [n], valor (ponteiro vai de 'inicio' até 'valor'), rotulo, zonas [[a,b,cor]]."""
    dur = 1.2
    def __init__(s, e): super().__init__(e)
    def sprite(s, p):
        e = s.e; R = e.get('raio', 400); cx, cy = W / 2, R + 60
        im = Image.new('RGBA', (W, R + 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        a0, a1 = e.get('de', 0), e.get('ate', 10)
        ang = lambda v: 180 + 180 * (v - a0) / (a1 - a0)
        box = (cx - R, cy - R, cx + R, cy + R)
        d.pieslice((box[0] + 10, box[1] + 10, box[2] + 10, box[3] + 10), 180, 360, fill=SOMBRA + (255,))
        d.pieslice(box, 180, 360, fill=WHITE + (255,), outline=NAVY + (255,), width=6)
        for z in e.get('zonas', []):
            d.arc((cx - R + 22, cy - R + 22, cx + R - 22, cy + R - 22), ang(z[0]), ang(z[1]), fill=cor(z[2]) + (255,), width=34)
        for m in e.get('marcas', []):
            a = math.radians(ang(m)); x1, y1 = cx + (R - 105) * math.cos(a), cy + (R - 105) * math.sin(a) - (30 if m in (a0, a1) else 0)
            centro_txt(d, x1, y1, f'{brl(m, 1 if m % 1 else 0)}%' if e.get('pct', True) else brl(m), A(40), NAVY + (255,))
        v = e.get('inicio', a0) + (e['valor'] - e.get('inicio', a0)) * ease(p)
        a = math.radians(ang(v)); L = R - 120
        d.line((cx, cy, cx + L * math.cos(a), cy + L * math.sin(a)), fill=(181, 71, 58, 255), width=14)
        d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), fill=NAVY + (255,))
        if e.get('rotulo'):
            im2 = faixa_img(e['rotulo'], 'navy', 46); im.alpha_composite(im2, (int(cx - im2.width / 2), int(cy + 30)))
        return im, 0, int(e.get('y', 420) - 60)


class Linhas(El):
    """Gráfico de linhas desenhado aos poucos: series [{rotulo, valores, cor}], rotulos_x [início, fim], zero (linha base)."""
    dur = 1.8
    def __init__(s, e): super().__init__(e)
    def sprite(s, p):
        e = s.e; bw, bh = 960, e.get('altura', 560)
        im, d = adesivo(bw, bh, WHITE, NAVY, 20, 5, 12)
        vals = [v for sr in e['series'] for v in sr['valores']] + ([e['zero']] if 'zero' in e else [])
        lo, hi = min(vals), max(vals); pad = (hi - lo) * 0.12 or 1; lo -= pad; hi += pad
        X0, X1, Y0, Y1 = 60, bw - 260, 50, bh - 90
        Y = lambda v: Y1 - (v - lo) / (hi - lo) * (Y1 - Y0)
        for k in range(1, 4): d.line((X0, Y0 + k * (Y1 - Y0) / 4, bw - 40, Y0 + k * (Y1 - Y0) / 4), fill=LINE + (255,), width=2)
        if 'zero' in e:
            y0 = Y(e['zero'])
            for x in range(X0, bw - 40, 26): d.line((x, y0, x + 14, y0), fill=NAVY + (255,), width=3)
        for i, xl in enumerate(e.get('rotulos_x', [])):
            centro_txt(d, X0 + 40 if i == 0 else X1, bh - 45, xl, A(36), NAVY + (255,))
        for sr in e['series']:
            v = sr['valores']; n = len(v); k = ease(p) * (n - 1); pts = []
            for j in range(n):
                if j <= k: pts.append((X0 + (X1 - X0) * j / (n - 1), Y(v[j])))
                else:
                    f = k - (j - 1); a, b = v[j - 1], v[j]
                    pts.append((X0 + (X1 - X0) * (j - 1 + f) / (n - 1), Y(a + (b - a) * f))); break
            c = cor(sr.get('cor', 'navy'))
            if len(pts) > 1: d.line(pts, fill=c + (255,), width=12, joint='curve')
            x, y = pts[-1]; d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=WHITE + (255,), outline=c + (255,), width=6)
            if p >= 0.98 and sr.get('rotulo'):
                f = fit(sr['rotulo'].upper(), A, 40, 24, 230)
                lw = int(tw(sr['rotulo'].upper(), f) + 30)
                d.rounded_rectangle((x + 22, y - 30, x + 22 + lw, y + 30), 10, fill=c + (255,))
                centro_txt(d, x + 22 + lw / 2, y, sr['rotulo'].upper(), f, txt_sobre(sr.get('cor', 'navy')) + (255,))
        return im, int((W - im.width) / 2), int(e.get('y', 400))


class Numero(El):
    """Número que corre: de, ate, prefixo, sufixo, casas, rotulo, cor."""
    dur = 1.3
    def __init__(s, e): super().__init__(e)
    def sprite(s, p):
        e = s.e; v = e.get('de', 0) + (e['ate'] - e.get('de', 0)) * ease(p)
        t = f"{e.get('prefixo', '')}{brl(v, e.get('casas', 0))}{e.get('sufixo', '')}"
        tf = f"{e.get('prefixo', '')}{brl(e['ate'], e.get('casas', 0))}{e.get('sufixo', '')}"
        f = fit(tf, A, 190, 60, 860); w = 940; h = 330 if e.get('rotulo') else 260
        im, d = adesivo(w, h, WHITE)
        centro_txt(d, w / 2, 130, t, f, cor(e.get('cor', 'navy')) + (255,))
        if e.get('rotulo'):
            fr = fit(e['rotulo'].upper(), A, 46, 26, w - 60); centro_txt(d, w / 2, h - 52, e['rotulo'].upper(), fr, GOLD + (255,))
        return s.at(im, W / 2, e.get('y', 680))


class Lista(El):
    """Itens que entram um por um: itens [{texto, em, cor}] (cor do ícone: verde ✓, vermelho ✗)."""
    def __init__(s, e):
        super().__init__(e); s.imgs = []
        for it in e['itens']:
            c = it.get('cor', 'verde'); f = fit(it['texto'].upper(), A, 54, 30, 760)
            im, d = adesivo(940, 110, WHITE, NAVY, 20, 4, 8)
            d.ellipse((24, 18, 96, 90), fill=cor(c) + (255,))
            centro_txt(d, 60, 54, '✓' if c in ('verde', 'green') else ('✗' if c in ('vermelho', 'red') else '•'), DB(46), WHITE + (255,))
            d.text((122, 56), it['texto'].upper(), font=f, fill=NAVY + (255,), anchor='lm')
            s.imgs.append(im)
    def sprite(s, p): return None


class Selo(El):
    """Carimbo inclinado: texto, cor, x, y."""
    def __init__(s, e):
        super().__init__(e); c = cor(e.get('cor', 'vermelho')); f = A(e.get('tamanho', 72)); t = e['texto'].upper()
        w = int(tw(t, f) + 70); h = int(f.size * 1.5)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), 14, fill=CREME + (235,), outline=c + (255,), width=8)
        centro_txt(d, w / 2, h / 2 + 2, t, f, c + (255,))
        s.img = im.rotate(-7, resample=Image.BICUBIC, expand=True)
    def sprite(s, p): return s.at(s.img, s.e.get('x', 540), s.e.get('y', 1000))


class Marca(El):
    """Fechamento: barras da marca + STEADY MONEY + chamada para seguir."""
    def __init__(s, e):
        super().__init__(e); im = Image.new('RGBA', (W, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        hs = [150, 210, 180, 140]; bw, gap = 60, 24; x0 = W / 2 - (4 * bw + 3 * gap) / 2; b = 260
        for i, hh in enumerate(hs):
            x = x0 + i * (bw + gap); d.rounded_rectangle((x, b - hh, x + bw, b), 9, fill=(GOLD if i == 1 else NAVY) + (255,))
        d.rounded_rectangle((x0 - 18, b + 14, x0 + 4 * bw + 3 * gap + 18, b + 24), 5, fill=NAVY + (255,))
        centro_txt(d, W / 2, b + 110, 'STEADY MONEY', LO(84), NAVY + (255,))
        im.alpha_composite(faixa_img(e.get('texto', 'Segue @steadymoneybr'), 'gold', 58), (int(W / 2 - 330), b + 190))
        s.img = im.crop(im.getbbox())
    def sprite(s, p): return s.at(s.img, W / 2, s.e.get('y', 760))


TIPOS = {'faixa': Faixa, 'texto': Texto, 'cards': Cards, 'barras': Barras, 'medidor': Medidor, 'linhas': Linhas,
         'numero': Numero, 'lista': Lista, 'selo': Selo, 'marca': Marca}


# ---------- fala, palavras e tempos ----------
def palavras(fala):
    """'O *pré-fixado* é taxa fixa' -> [('O',False),('PRÉ-FIXADO',True),...]. *...* = dourado na legenda."""
    out, hl = [], False
    for tok in fala.split():
        a = tok.startswith('*'); z = tok.rstrip('.,!?;:').endswith('*')
        if a: hl = True
        out.append((tok.replace('*', ''), hl))
        if z: hl = False
    return out


def limpa(fala): return fala.replace('*', '')


def tempos_estimados(ws, dur):
    pesos = [len(w) + 2 + (6 if w[-1] in '.,!?;:' else 0) for w, _ in ws]; tot = sum(pesos); t = 0.05; out = []
    for p in pesos: out.append(t); t += (dur - 0.1) * p / tot
    return out


def tempos_alinhados(ws, al):
    """alignment da ElevenLabs (por caractere) -> instante de início de cada palavra."""
    chars, st = al['characters'], al['character_start_times_seconds']; out, i = [], 0
    for w, _ in ws:
        while i < len(chars) and chars[i].isspace(): i += 1
        out.append(st[i] if i < len(st) else (out[-1] if out else 0)); i += len(w)
    return out


def blocos(ws, maxc=17, maxw=3):
    """Agrupa palavras em trechos de legenda (até 3 palavras / ~17 letras; quebra em pontuação)."""
    out, cur = [], []
    for i, (w, h) in enumerate(ws):
        if cur and (len(cur) >= maxw or sum(len(x[1][0]) + 1 for x in cur) + len(w) > maxc):
            out.append(cur); cur = []
        cur.append((i, (w, h)))
        if w[-1] in '.,!?;:': out.append(cur); cur = []
    if cur: out.append(cur)
    # palavra sozinha no fim da frase ("CENTO.", "QUATRO?") junta com o trecho anterior (até 4 palavras / ~22 letras)
    res = []
    for b in out:
        if res and len(b) == 1 and b[0][1][0][-1] in '.,!?;:' and res[-1][-1][1][0][-1] not in '.,!?;:' \
                and len(res[-1]) < 4 and sum(len(x[1][0]) + 1 for x in res[-1]) + len(b[0][1][0]) <= 22:
            res[-1] = res[-1] + b
        else:
            res.append(b)
    return res


_capc = {}
def legenda_img(bl):
    key = tuple((w, h) for _, (w, h) in bl)
    if key in _capc: return _capc[key]
    toks = [(w.upper().rstrip(':;'), h) for _, (w, h) in bl]
    size = 108; f = A(size)
    while size > 60 and tw(' '.join(t for t, _ in toks), f) > 980: size -= 4; f = A(size)
    sp = tw(' ', f); tot = sum(tw(t, f) for t, _ in toks) + sp * (len(toks) - 1)
    im = Image.new('RGBA', (int(tot + 40), int(size * 1.9)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for t, h in toks:
        d.text((x, size * 0.95), t, font=f, fill=(GOLD_L if h else WHITE) + (255,), anchor='lm', stroke_width=9, stroke_fill=NAVY + (255,))
        x += tw(t, f) + sp
    _capc[key] = im
    return im


# ---------- montagem ----------

# ---------------------------------------------------------------- elenco e história (Vini, 19/12/2026)
_corte = {}
def recorte(path):
    """Recorte por chroma verde (mesma regra do steady.py) de qualquer imagem do elenco."""
    if path in _corte: return _corte[path]
    import numpy as np
    im = np.array(Image.open(path).convert('RGB')).astype(float)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    a = np.clip(1 - ((g - np.maximum(r, b)) - 35) / 70, 0, 1); a[a < 0.25] = 0
    g2 = np.minimum(g, np.maximum(r, b) + 8)
    img = Image.fromarray(np.dstack([r, g2, b, a * 255]).astype(np.uint8), 'RGBA')
    al = img.split()[3].filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(5))
    img.putalpha(Image.fromarray(np.minimum(np.array(img.split()[3]), np.array(al))))
    img = img.crop(img.getbbox()); _corte[path] = img
    return img


def imagem_elenco(quem, pose):
    """steady → assets/steady/<pose>.png; outros → assets/elenco/<quem>/<pose>.png (fundo verde chroma)."""
    nome = pose if pose.endswith('.png') else pose + '.png'
    pasta = os.path.join(ROOT, 'assets', 'steady') if quem in (None, '', 'steady') else os.path.join(ROOT, 'assets', 'elenco', quem)
    return recorte(os.path.join(pasta, nome))


class Personagem(El):
    """Personagem do elenco: quem ("steady" ou pasta em assets/elenco/), pose, x, base, altura, virar (espelha),
    anim: "respira" (padrão), "treme" (susto), "pula" (alegria/surpresa), "parado"."""
    def __init__(s, e):
        super().__init__(e)
        img = imagem_elenco(e.get('quem', 'steady'), e['pose'])
        if e.get('virar'): img = img.transpose(Image.FLIP_LEFT_RIGHT)
        k = e.get('altura', 520) / img.height
        s.img = img.resize((int(img.width * k), int(img.height * k)), Image.LANCZOS)
    def sprite(s, p):
        return s.img, int(s.e.get('x', 540) - s.img.width / 2), int(s.e.get('base', 1180) - s.img.height)


class Steady(Personagem):
    """Compatível com roteiros antigos: {"tipo": "steady", "pose": "P10"} = personagem quem=steady."""
    def __init__(s, e): super().__init__(dict(e, quem='steady'))


class Balao(El):
    """Balão de fala: texto (aceita \\n), x, y (centro), ponta: "esquerda" | "direita" | "baixo" | "nenhuma",
    px (posição da ponta em x, opcional), cor: "branco" (fala normal), "vermelho" (vilão/alerta), "navy", "gold"."""
    def __init__(s, e):
        super().__init__(e)
        c = e.get('cor', 'branco'); fill = cor(c, WHITE); tc = NAVY if c in ('branco', 'creme', 'gold', 'dourado') else WHITE
        size = e.get('tamanho', 56); linhas = e['texto'].split('\n'); f = A(size); maxw = e.get('largura', 760)
        while max(tw(l, f) for l in linhas) > maxw and size > 30: size -= 3; f = A(size)
        bw = int(max(tw(l, f) for l in linhas) + 80); bh = int(len(linhas) * size * 1.18 + 56); tail = 60
        im = Image.new('RGBA', (bw + 24, bh + tail + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        ponta = e.get('ponta', 'baixo')
        px = e.get('px'); px = (bw * (0.25 if ponta == 'esquerda' else 0.75 if ponta == 'direita' else 0.5)) if px is None else px
        tri = [(px - 34, bh - 6), (px + 34, bh - 6), (px + (-46 if ponta == 'esquerda' else 46 if ponta == 'direita' else 0), bh + tail)]
        for off, col in ((12, SOMBRA), (0, NAVY)):
            d.rounded_rectangle((off, off, bw + off, bh + off), 40, fill=col + (255,))
            if ponta != 'nenhuma': d.polygon([(x + off, y + off) for x, y in tri], fill=col + (255,))
        d.rounded_rectangle((5, 5, bw - 5, bh - 5), 36, fill=fill + (255,))
        if ponta != 'nenhuma': d.polygon([(x, y - 9) for x, y in tri[:2]] + [(tri[2][0] * 0.94 + px * 0.06, tri[2][1] - 12)], fill=fill + (255,))
        for i, l in enumerate(linhas):
            centro_txt(d, bw / 2, 28 + size * 0.62 + i * size * 1.18, l.upper(), f, tc + (255,))
        s.img = im
    def sprite(s, p): return s.at(s.img, s.e.get('x', 540), s.e.get('y', 600))


class Celular(El):
    """Tela de celular: modo "anuncio" | "notificacao" | "ligacao" | "extrato"; titulo (app/remetente), linhas [...],
    destaque (linha grande, ex. "120% do CDI" ou "-R$ 10.000"), cor_destaque, x, y (centro), altura (padrão 760)."""
    def __init__(s, e):
        super().__init__(e)
        Wp, Hp = 470, 860; im = Image.new('RGBA', (Wp + 16, Hp + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((14, 14, Wp + 14, Hp + 14), 64, fill=SOMBRA + (255,))
        d.rounded_rectangle((0, 0, Wp, Hp), 64, fill=NAVY + (255,))
        d.rounded_rectangle((18, 18, Wp - 18, Hp - 18), 50, fill=CREME + (255,))
        d.rounded_rectangle((Wp / 2 - 60, 34, Wp / 2 + 60, 58), 12, fill=NAVY + (255,))
        modo = e.get('modo', 'notificacao'); y = 110
        if modo == 'ligacao':
            centro_txt(d, Wp / 2, 150, 'LIGAÇÃO', DB(30), (138, 143, 150, 255))
            centro_txt(d, Wp / 2, 230, e.get('titulo', 'Central do Banco').upper(), fit(e.get('titulo', '').upper(), A, 52, 28, 400), NAVY + (255,))
            for n, l in enumerate(e.get('linhas', [])):
                centro_txt(d, Wp / 2, 300 + n * 48, l, fit(l, DB, 32, 20, 400), INK + (255,))
            for cx, c, ic in ((Wp / 2 - 105, (181, 71, 58), '✕'), (Wp / 2 + 105, (62, 124, 89), '✆')):
                d.ellipse((cx - 62, 640, cx + 62, 764), fill=c + (255,)); centro_txt(d, cx, 702, ic, DB(60), WHITE + (255,))
        else:
            head = {'anuncio': 'PATROCINADO', 'notificacao': 'AGORA', 'extrato': 'EXTRATO'}.get(modo, '')
            d.rounded_rectangle((40, y, Wp - 40, y + 64), 20, fill=WHITE + (255,), outline=LINE + (255,), width=3)
            d.text((64, y + 32), e.get('titulo', '').upper(), font=fit(e.get('titulo', '').upper(), DB, 30, 16, 210), fill=NAVY + (255,), anchor='lm')
            d.text((Wp - 60, y + 32), head, font=DB(17), fill=(138, 143, 150, 255), anchor='rm')
            y += 100
            if e.get('destaque'):
                cd = cor(e.get('cor_destaque', 'verde'))
                d.rounded_rectangle((40, y, Wp - 40, y + 220), 28, fill=WHITE + (255,), outline=cd + (255,), width=6)
                centro_txt(d, Wp / 2, y + 112, e['destaque'], fit(e['destaque'], A, 104, 40, 360), cd + (255,))
                y += 250
            for l in e.get('linhas', []):
                f = fit(l, DB, 32, 20, 370)
                d.rounded_rectangle((40, y, Wp - 40, y + 70), 18, fill=WHITE + (255,))
                d.text((62, y + 35), l, font=f, fill=INK + (255,), anchor='lm'); y += 84
            if modo == 'anuncio':
                d.rounded_rectangle((70, Hp - 150, Wp - 70, Hp - 70), 40, fill=(62, 124, 89, 255))
                centro_txt(d, Wp / 2, Hp - 110, e.get('botao', 'INVESTIR AGORA'), DB(34), WHITE + (255,))
        k = e.get('altura', 760) / im.height
        s.img = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    def sprite(s, p): return s.at(s.img, s.e.get('x', 540), s.e.get('y', 700))


class Dinheiro(El):
    """Dinheiro mudando de lugar: notas (O03) ou moedas (O01) voando em arco de "de" [x,y] para "para" [x,y].
    n (padrão 7), img ("O03" | "O01" | "O02"), tamanho (largura de cada nota, padrão 150), some (true = somem ao chegar)."""
    def __init__(s, e):
        super().__init__(e); im = imagem_elenco('steady', e.get('img', 'O03'))
        k = e.get('tamanho', 150) / im.width; s.base = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        s.dur = 0.55 + 0.16 * e.get('n', 7)
    def sprite(s, p): return None


TIPOS.update({'personagem': Personagem, 'steady': Steady, 'balao': Balao, 'celular': Celular, 'dinheiro': Dinheiro})

def key(e): return json.dumps({k: v for k, v in e.items() if k != 'em'}, sort_keys=True, ensure_ascii=False)


def preparar(rot, pasta):
    """Narração (com tempos por palavra) e duração de cada cena."""
    voz = narracao.ativa(); cenas = []
    for i, c in enumerate(rot['cenas']):
        ws = palavras(c['fala']); mp3, al = None, None
        if voz:
            try:
                mp3, al = narracao.tts_ts(limpa(c['fala']), pasta)
            except Exception as ex:
                print(f'cena {i + 1}: timestamps falharam ({ex}); usando fala sem alinhamento')
                mp3 = narracao.tts(limpa(c['fala']), pasta)
        if mp3:
            da = narracao.duracao(mp3); dur = max(c.get('min', 0), da + c.get('pausa', 0.25))
            ts = tempos_alinhados(ws, al) if al else tempos_estimados(ws, da)
        else:
            da = len(ws) / 2.7 + 0.2; dur = max(c.get('min', 0), da + c.get('pausa', 0.25)); ts = tempos_estimados(ws, da)
        cenas.append(dict(c=c, ws=ws, ts=ts, dur=dur, mp3=mp3))
    return cenas, voz


ENT, SAI = 0.45, 0.30     # entrada e saída dos elementos (s)


def montar(cenas):
    """Cria os objetos de cada cena, marca o que continua da cena anterior (não anima de novo)
    e o que sai antes da próxima cena (anima a saída)."""
    ant = set()
    for i, k in enumerate(cenas):
        prox = {key(e) for e in cenas[i + 1]['c'].get('visual', [])} if i + 1 < len(cenas) else set()
        els = []
        for j, e in enumerate(k['c'].get('visual', [])):
            o = TIPOS[e['tipo']](e); em = e.get('em', 0); kk = key(e)
            o.novo = kk not in ant; o.sai = kk not in prox and i + 1 < len(cenas); o.fase = (hash(kk) % 100) / 100
            o.t0 = 0 if not o.novo else (k['ts'][min(em, len(k['ts']) - 1)] if isinstance(em, int) else float(em))
            if e['tipo'] == 'lista':
                o.t_itens = [k['ts'][min(it.get('em', 0), len(k['ts']) - 1)] if o.novo else -9 for it in e['itens']]
            if e['tipo'] == 'barras' and o.novo and any('em' in it for it in e['itens']):
                o.atr = [max(0.0, k['ts'][min(it['em'], len(k['ts']) - 1)] - o.t0) if 'em' in it else 0.1 * n
                         for n, it in enumerate(e['itens'])]
                o.dur = max(o.dur, max(o.atr) + 0.8)
            els.append(o)
        k['els'] = els; ant = {key(e) for e in k['c'].get('visual', [])}
        k['blocos'] = blocos(k['ws'])


_cache = {}
def sprite(o, p):
    if p >= 1 and id(o) in _cache: return _cache[id(o)]
    r = o.sprite(min(1.0, p))
    if p >= 1: _cache[id(o)] = r
    return r


def put(fr, im, cx, cy, sc=1.0, alpha=1.0, rot=0.0):
    if alpha <= 0.01 or sc <= 0.02: return
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if abs(sc - 1) > 0.004: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    if alpha < 0.99:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    if x >= 0 and y >= 0 and x + im.width <= W and y + im.height <= H: fr.alpha_composite(im, (x, y))
    else: fr.paste(im, (x, y), im)


def entrada(o, q):
    """Movimento de entrada por tipo: (dx, dy, escala, alpha). q = 0..1."""
    b, e = back(q), ease(q)
    if isinstance(o, Faixa): return 0, -170 * (1 - b), 1, e
    if isinstance(o, (Steady, Personagem)):
        lado = -1 if o.e.get('x', 540) < 540 else 1
        return lado * 620 * (1 - b), 0, 1, 1
    if isinstance(o, Balao): return 0, 30 * (1 - b), 0.3 + 0.7 * b, min(1, q * 2.5)
    if isinstance(o, Celular): return 0, 900 * (1 - b), 1, 1
    if isinstance(o, Selo): return 0, 0, 1 + 0.9 * (1 - e), min(1, q * 3)
    if isinstance(o, (Barras, Linhas, Medidor)): return 0, 120 * (1 - e), 0.92 + 0.08 * e, e
    if isinstance(o, Cards): return 0, 0, 1, 1
    return 0, 140 * (1 - b), 0.75 + 0.25 * b, e


def visual(fundo_mov, k, t, T):
    """Camada dos elementos (sem a legenda), com entrada, respiração contínua e saída."""
    fr = fundo_mov(T)
    fim = k['dur'] - t
    for o in k['els']:
        qs = 1 - ease(max(0.0, min(1.0, (SAI - fim) / SAI))) if o.sai else 1.0     # 1 = visível, 0 = saiu
        sdy, ssc = -70 * (1 - qs), 0.9 + 0.1 * qs
        bob = 7 * math.sin(2 * math.pi * (0.42 * T + o.fase))
        if isinstance(o, Lista):
            y = o.e.get('y', 420)
            for n, (im, t0) in enumerate(zip(o.imgs, o.t_itens)):
                q = (t - t0) / ENT
                if q < 0: break
                b = back(min(1, q)); dx = -700 * (1 - b)
                bb = 5 * math.sin(2 * math.pi * (0.42 * T + o.fase + n * 0.18))
                put(fr, im, W / 2 + dx, y + 60 + bb + sdy, ssc, qs); y += 135
            continue
        if isinstance(o, Dinheiro):
            if not o.novo: continue
            (x0, y0), (x1, y1) = o.e.get('de', [300, 700]), o.e.get('para', [800, 700]); n = o.e.get('n', 7)
            for m in range(n):
                q = (t - o.t0 - m * 0.16) / 0.55
                if q < 0 or (q > 1 and o.e.get('some', True)): continue
                qq = ease(min(1.0, q)); cx = x0 + (x1 - x0) * qq; cy = y0 + (y1 - y0) * qq - 260 * math.sin(math.pi * qq)
                cy += (m % 3 - 1) * 18 if q >= 1 else 0
                put(fr, o.base, cx + (m % 2) * 14, cy + sdy, ssc * (0.85 + 0.15 * math.sin(math.pi * qq)), qs,
                    (-25 + 50 * qq + m * 9) if q < 1 else (m * 7 - 10))
            continue
        q = (t - o.t0) / o.dur if o.novo else 9.0
        if q < 0: continue
        im, x, y = sprite(o, q)
        cx, cy = x + im.width / 2, y + im.height / 2
        qe = (t - o.t0) / ENT if o.novo else 9.0
        dx, dy, sc, al = entrada(o, min(1.0, qe)) if qe < 1 else (0, 0, 1, 1)
        rot = 0
        if isinstance(o, (Steady, Personagem)):
            an = o.e.get('anim', 'respira'); ta = t - o.t0 - ENT if o.novo else t
            rot = 2.5 * math.sin(2 * math.pi * (0.55 * T + o.fase)); bob *= 1.4
            if an == 'treme' and 0 <= ta < 0.9: dx += 16 * math.sin(2 * math.pi * 11 * ta) * (1 - ta / 0.9)
            if an == 'pula' and 0 <= ta < 0.7: dy -= 110 * math.sin(math.pi * ta / 0.7)
            if an == 'parado': rot, bob = 0, bob * 0.3
        if isinstance(o, Balao) and qe >= 1: bob *= 0.6
        if isinstance(o, Selo) and qe >= 1:
            sc *= 1 + 0.035 * math.sin(2 * math.pi * (0.9 * T + o.fase))
        if isinstance(o, (Barras, Linhas, Medidor)): bob *= 0.4
        put(fr, im, cx + dx, cy + dy + bob + sdy, sc * ssc, al * qs, rot)
    return fr


def camera(fr, k, t, T):
    """Câmera sempre andando (zoom e deriva lentos) + 'soco' de zoom no começo de cada cena."""
    import cv2, numpy as np
    s = 1.035 + 0.025 * math.sin(2 * math.pi * T / 9.0)
    s += 0.045 * (1 - ease(min(1.0, t / 0.45)))
    ox, oy = 14 * math.sin(2 * math.pi * T / 13.0), 10 * math.sin(2 * math.pi * T / 11.0)
    cx, cy = W / 2, 760
    M = np.float32([[s, 0, (1 - s) * cx + ox], [0, s, (1 - s) * cy + oy]])
    a = np.asarray(fr.convert('RGB'))
    return Image.fromarray(cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))


def fundo_movel(bg):
    """Papel + pontinhos discretos que descem devagar o vídeo todo."""
    big = Image.new('RGBA', (W + 64, H + 64), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    for yy in range(0, H + 64, 64):
        for xx in range(0, W + 64, 64):
            ox = 32 if (yy // 64) % 2 else 0
            d.ellipse((xx + ox - 3, yy - 3, xx + ox + 3, yy + 3), fill=(196, 184, 160, 110))
    base = bg.convert('RGBA')
    def f(T):
        off = int(T * 18) % 64
        fr = base.copy(); fr.alpha_composite(big.crop((off // 2, 64 - off, off // 2 + W, 64 - off + H)))
        return fr
    return f


def legenda(fr, k, t):
    ativo = None
    for b in k['blocos']:
        if k['ts'][b[0][0]] <= t: ativo = b
    if ativo:
        im = legenda_img(ativo); q = (t - k['ts'][ativo[0][0]]) / 0.14
        sc = 1.14 - 0.14 * ease(q) if q < 1 else 1.0
        put(fr, im, W / 2, CAP_Y + (18 * (1 - ease(q)) if q < 1 else 0), sc)
    return fr


def quadro(bg, k, t, legenda_on=True, T=None, fm=None):
    T = t if T is None else T
    fm = fm or fundo_movel(bg)
    fr = camera(visual(fm, k, t, T), k, t, T).convert('RGBA')
    if legenda_on: legenda(fr, k, t)
    return fr.convert('RGB')


def capa(bg, k, rot, path):
    """capa-video.jpg: o gancho já montado (como no Reel de referência) + etiqueta da categoria, na zona segura do TikTok."""
    im = visual(lambda T: bg.convert('RGBA'), dict(k, els=[o for o in k['els']], dur=999), 99, 0).convert('RGB')
    from PIL import ImageChops
    dif = ImageChops.difference(im, bg).convert('L').point(lambda v: 255 if v > 18 else 0)
    bb = dif.getbbox() or (0, 120, W, 1200)
    bloco = im.crop((max(0, bb[0] - 30), max(0, bb[1] - 30), min(W, bb[2] + 30), min(H, bb[3] + 30)))
    kk = min(1.0, 980 / bloco.width, 860 / bloco.height)
    bloco = bloco.resize((int(bloco.width * kk), int(bloco.height * kk)), Image.LANCZOS)
    out = bg.copy(); out.paste(bloco, ((W - bloco.width) // 2, int(950 - bloco.height / 2)))
    d = ImageDraw.Draw(out); c = cat(rot)
    et = faixa_img(label(rot), 'gold', 58); out.paste(et, (int(W / 2 - et.width / 2), 400), et)
    centro_txt(d, W / 2, 1490, 'STEADY MONEY', LO(52), NAVY)
    out.save(path, 'JPEG', quality=92)


def render(rot_path, out, check=False):
    rot = json.load(open(rot_path, encoding='utf-8')); pasta = os.path.dirname(os.path.abspath(rot_path))
    cenas, voz = preparar(rot, pasta); montar(cenas); bg = fundo()
    capa(bg, cenas[0], rot, os.path.join(pasta, 'capa-video.jpg'))
    total = sum(k['dur'] for k in cenas)
    print(f'{len(cenas)} cenas, {total:.1f} s, narração: {"sim" if voz else "NÃO (sem ELEVENLABS_API_KEY)"}')
    fm = fundo_movel(bg)
    if check:
        T = 0.0
        for i, k in enumerate(cenas):
            t = k['dur'] - SAI - 0.05
            quadro(bg, k, t, T=T + t, fm=fm).save(os.path.join(pasta, f'video-check{i + 1}.jpg'), quality=85)
            T += k['dur']
        return
    mudo = tempfile.mktemp(suffix='.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                          '-pix_fmt', 'yuv420p', mudo], stdin=subprocess.PIPE)
    falas, T = [], 0.0
    for k in cenas:
        if k['mp3']: falas.append((T, k['mp3']))
        n = int(round(k['dur'] * FPS))
        for f in range(n):
            p.stdin.write(quadro(bg, k, f / FPS, T=T + f / FPS, fm=fm).tobytes())
        T += n / FPS
    p.stdin.close(); p.wait()
    trilha = os.path.join(ROOT, 'assets', 'trilha-padrao.m4a')
    if falas:
        narracao.mixar(mudo, out, falas, T, trilha)
    else:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mudo, '-stream_loop', '-1', '-i', trilha,
                        '-filter_complex', f'[1:a]atrim=0:{T},afade=t=out:st={max(0, T - 2)}:d=2,loudnorm=I=-25:TP=-5:LRA=7[a]',
                        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                        '-movflags', '+faststart', out], check=True)
    os.remove(mudo)
    if rot.get('sfx', True):
        efeitos(cenas, out, T)
    print(f'{out}: {T:.1f} s')


def eventos_sfx(cenas):
    """Efeitos sonoros sincronizados com o que entra na tela (19/12/2026): whoosh na faixa/celular,
    pop em balão/cards/selo, tick nos itens de lista, moeda no dinheiro e no fim do número, impacto na pegadinha."""
    ev, T = [], 0.0
    for k in cenas:
        for o in k.get('els', []):
            if not getattr(o, 'novo', False): continue
            tp = o.e.get('tipo'); t0 = T + o.t0
            if tp == 'faixa': ev.append((t0, 'whoosh'))
            elif tp == 'celular': ev.append((t0, 'swipe'))
            elif tp == 'selo':
                txt = str(o.e.get('texto', '')).lower()
                ev.append((t0 + 0.1, 'hit' if ('pegadinha' in txt or o.e.get('cor') == 'vermelho') else 'pop'))
            elif tp in ('balao', 'cards'): ev.append((t0 + 0.05, 'pop'))
            elif tp == 'lista': ev += [(T + ti + 0.05, 'tick') for ti in getattr(o, 't_itens', []) if ti >= 0]
            elif tp == 'dinheiro': ev += [(t0 + 0.5, 'coin')]
            elif tp == 'numero': ev += [(t0, 'tick'), (t0 + getattr(o, 'dur', 1.2), 'coin')]
            elif tp == 'barras': ev.append((t0 + 0.3, 'tick'))
            elif tp == 'personagem' and o.e.get('anim') in ('treme', 'pula'): ev.append((t0 + ENT, 'pop'))
        T += int(round(k['dur'] * FPS)) / FPS
    return ev


def efeitos(cenas, out, total):
    import sfx
    wav = tempfile.mktemp(suffix='.wav'); tmp = tempfile.mktemp(suffix='.mp4')
    sfx.gerar(eventos_sfx(cenas), total, wav)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-i', wav, '-filter_complex',
                    '[1:a]aresample=44100,volume=0.32[s];[0:a][s]amix=inputs=2:normalize=0:duration=first[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
                    '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out); os.remove(wav)


if __name__ == '__main__':
    render(sys.argv[1], sys.argv[2], '--check' in sys.argv)
