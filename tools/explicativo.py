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
        cw = int(min(420, (e.get('largura', 1000) - gap * (n - 1)) / n)); ch = e.get('altura', 330 if n <= 2 else 280)  # largura: total da fileira (padrão 1000)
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


_RIG = []
def rig():
    if not _RIG:
        from steady_rig import Rig
        _RIG.append(Rig())
    return _RIG[0]


class Personagem(El):
    """Personagem do elenco: quem ("steady" ou pasta em assets/elenco/), pose, x, base, altura, virar (espelha),
    anim: "respira" (padrão), "treme" (susto), "pula" (alegria/surpresa), "parado".
    Steady ARTICULADO (27/12/2026): com "acao" no lugar de "pose", o Steady é desenhado com braços e pernas que se
    mexem de verdade: acao = "parado" | "andar" | "acenar" | "apontar" (alvo "direita"/"esquerda") | "comemorar" |
    "pensar" | "ombros"; "cabeca" = feliz | triste | neutro | bravo | duvida | sorriso | piscada; "depois" +
    "depois_em" (índice da palavra) troca o gesto no meio da fala; entra ANDANDO pelo lado mais próximo
    (desligue com "entra": "deslizando")."""
    def __init__(s, e):
        super().__init__(e)
        s.R = None
        if e.get('acao') and e.get('quem', 'steady') in ('steady', '', None):
            s.R = rig(); s.vivo = True; s.alt = e.get('altura', 520); s.img = None
            return
        img = imagem_elenco(e.get('quem', 'steady'), e['pose'])
        if e.get('virar'): img = img.transpose(Image.FLIP_LEFT_RIGHT)
        k = e.get('altura', 520) / img.height
        s.img = img.resize((int(img.width * k), int(img.height * k)), Image.LANCZOS)
    def andando(s):
        return s.R is not None and getattr(s, 'novo', False) and s.e.get('entra', 'andando') == 'andando'
    def sprite(s, p):
        if s.R is None:
            return s.img, int(s.e.get('x', 540) - s.img.width / 2), int(s.e.get('base', 1180) - s.img.height)
        e = s.e; tc = getattr(s, 'tcena', 0.0); tl = getattr(s, 'tl', 9.0); x = e.get('x', 540)
        acao = e['acao']; acao = 'respira' if acao == 'parado' else acao; ant = tt = None
        olha = -1 if e.get('virar') else 1
        if s.andando():
            tw_ = e.get('tempo_andar', 1.1); lado = -1 if x < 540 else 1; x0 = x + lado * 640
            if tl < tw_:
                x = x0 + (x - x0) * (tl / tw_); acao = 'andar'; olha = -lado
            else: ant, tt = 'andar', s.t0 + tw_
        td = getattr(s, 't_depois', None)
        if e.get('depois') and td is not None and tc >= td:
            ant, tt, acao = acao, td, e['depois']
        img, (ax, ay) = s.R.quadro(acao, tc, cabeca=e.get('cabeca', 'feliz'), altura=s.alt, alvo=e.get('alvo'),
                                   anterior=ant, t_troca=tt, olha=olha)
        return img, int(x - ax), int(e.get('base', 1180) - ay)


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


# ---------------------------------------------------------------- confecção estilo "desenho animado" (Vini, 20/12/2026)
# Referências: Reels de animação 3D/2D com 20–200 mil curtidas (fazenda, telhado, Pix de R$ 48 mil, "paz financeira").
# Elementos com vivo=True recebem o.tl (tempo local desde a entrada) e o.T (tempo global) e não são guardados em cache.

def contorno_txt(d, xy, t, f, fill, stroke=8, sc=NAVY, anchor='mm'):
    d.text(xy, t, font=f, fill=fill + (255,) if len(fill) == 3 else fill, anchor=anchor, stroke_width=stroke,
           stroke_fill=sc + (255,) if len(sc) == 3 else sc)


class Etiqueta(El):
    """Pílula presa num objeto (como "• 3 TONELADAS" nas referências): texto, x, y, cor do ponto (vermelho padrão),
    alvo [x, y] opcional (linha fina até o ponto do objeto)."""
    vivo = True
    def __init__(s, e):
        super().__init__(e); t = e['texto'].upper(); f = A(e.get('tamanho', 44))
        w = int(tw(t, f) + 96); h = int(f.size * 1.55)
        im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((6, 7, w + 5, h + 6), h // 2, fill=(0, 0, 0, 60))
        d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=WHITE + (255,), outline=NAVY + (255,), width=4)
        r = h * 0.17; cx0 = 34
        d.ellipse((cx0 - r, h / 2 - r, cx0 + r, h / 2 + r), fill=cor(e.get('cor', 'vermelho')) + (255,))
        d.text((58, h / 2 + 2), t, font=f, fill=NAVY + (255,), anchor='lm')
        s.img = im; s.r = r; s.h = h
    def sprite(s, p):
        e = s.e; x, y = e.get('x', 540), e.get('y', 600)
        if not e.get('alvo'): return s.at(s.img, x, y)
        ax, ay = e['alvo']; x0, y0 = min(x - s.img.width / 2, ax) - 20, min(y - s.img.height / 2, ay) - 20
        x1, y1 = max(x + s.img.width / 2, ax) + 20, max(y + s.img.height / 2, ay) + 20
        im = Image.new('RGBA', (int(x1 - x0), int(y1 - y0)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        q = ease(p * 2)
        d.line((x - x0, y - y0, x - x0 + (ax - x) * q, y - y0 + (ay - y) * q), fill=NAVY + (255,), width=5)
        if q >= 1:
            pul = 1 + 0.25 * math.sin(2 * math.pi * 1.6 * getattr(s, 'T', 0))
            rr = 13 * pul; d.ellipse((ax - x0 - rr, ay - y0 - rr, ax - x0 + rr, ay - y0 + rr), fill=cor(e.get('cor', 'vermelho')) + (255,), outline=WHITE + (255,), width=4)
        im.alpha_composite(s.img, (int(x - s.img.width / 2 - x0), int(y - s.img.height / 2 - y0)))
        return im, int(x0), int(y0)


class Setas(El):
    """Setas que "empurram" (como o peso de 3 toneladas sobre o telhado): n, direcao ("baixo", "cima", "esquerda",
    "direita"), x0, x1 (faixa onde ficam), y, cor (vermelho), tamanho. Ficam batendo sem parar."""
    vivo = True
    def __init__(s, e): super().__init__(e); s.dur = 0.6
    def sprite(s, p):
        e = s.e; n = e.get('n', 6); x0, x1, y = e.get('x0', 140), e.get('x1', 940), e.get('y', 600)
        L = e.get('tamanho', 120); c = cor(e.get('cor', 'vermelho')); dr = e.get('direcao', 'baixo')
        im = Image.new('RGBA', (W, L * 2 + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im); T = getattr(s, 'T', 0)
        for i in range(n):
            q = ease(p * 2.2 - i * 0.12)
            if q <= 0: continue
            cx = x0 + (x1 - x0) * (i / max(1, n - 1)); fase = 2 * math.pi * (1.3 * T + i * 0.17)
            off = (14 * math.sin(fase)) + (1 - q) * -L
            yy = L * 0.5 + 40 + off + (i % 2) * 26
            if dr in ('baixo', 'cima'):
                sgn = 1 if dr == 'baixo' else -1
                a, b = yy - sgn * L / 2, yy + sgn * L / 2
                d.line((cx, a, cx, b - sgn * 26), fill=c + (int(255 * q),), width=12)
                d.polygon([(cx - 26, b - sgn * 34), (cx + 26, b - sgn * 34), (cx, b)], fill=c + (int(255 * q),))
            else:
                sgn = 1 if dr == 'direita' else -1
                a, b = cx - sgn * L / 2, cx + sgn * L / 2
                d.line((a, yy, b - sgn * 26, yy), fill=c + (int(255 * q),), width=12)
                d.polygon([(b - sgn * 34, yy - 26), (b - sgn * 34, yy + 26), (b, yy)], fill=c + (int(255 * q),))
        return im, 0, int(y - L * 0.5 - 40)


class Calculadora(El):
    """Calculadora que digita a conta e mostra o resultado (referência: "3.000 × 93 = 279.000"):
    conta ("3.000 x 93"), resultado ("279.000"), resultado_em (índice da palavra em que o resultado aparece;
    sem ele, aparece no meio da cena), x, y, altura (padrão 760)."""
    vivo = True
    def __init__(s, e):
        super().__init__(e); s.dur = 1.0
        Wc, Hc = 560, 760; base = Image.new('RGBA', (Wc + 20, Hc + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(base)
        d.rounded_rectangle((16, 16, Wc + 16, Hc + 16), 56, fill=SOMBRA + (255,))
        d.rounded_rectangle((0, 0, Wc, Hc), 56, fill=NAVY + (255,))
        d.rounded_rectangle((34, 34, Wc - 34, 230), 26, fill=(218, 232, 214, 255), outline=(12, 22, 36, 255), width=6)
        for r in range(4):
            for c in range(4):
                x = 42 + c * 124; y = 270 + r * 118
                d.rounded_rectangle((x, y, x + 104, y + 96), 18, fill=((GOLD_L if c == 3 else (52, 70, 98)) + (255,)))
        s.base = base; s.Wc = Wc
    def sprite(s, p):
        e = s.e; tl = getattr(s, 'tl', 99); im = s.base.copy(); d = ImageDraw.Draw(im)
        tres = getattr(s, 't_res', 1.1)
        if tl < tres:
            conta = e.get('conta', ''); n = max(1, int(len(conta) * min(1.0, tl / max(0.3, tres * 0.75))))
            t = conta[:n] + ('|' if int(tl * 4) % 2 == 0 else '')
            f = fit(conta, A, 104, 40, s.Wc - 110); d.text((s.Wc - 60, 133), t, font=f, fill=NAVY + (255,), anchor='rm')
            if n < len(conta):    # tecla apertada
                k = n % 16; x = 42 + (k % 4) * 124; y = 270 + (k // 4) * 118
                d.rounded_rectangle((x, y, x + 104, y + 96), 18, fill=(255, 255, 255, 200))
        else:
            q = ease((tl - tres) / 0.35); res = e.get('resultado', '')
            if q < 1:
                d.rounded_rectangle((34, 34, s.Wc - 34, 230), 26, fill=(int(218 + 37 * (1 - q)), 255, int(214 + 41 * (1 - q)), 255))
            f = fit(res, A, 124, 40, s.Wc - 110)
            d.text((s.Wc - 60, 133), res, font=f, fill=(46, 140, 82, 255), anchor='rm')
        k = e.get('altura', 760) / im.height
        im = im.resize((int(im.width * k), int(im.height * k)), Image.BILINEAR)
        return s.at(im, e.get('x', 540), e.get('y', 760))


class Topo(El):
    """Pergunta fixa no topo + lista de progresso (laço aberto que segura até o fim, como "Quer ter paz financeira?
    1. R$ 279.000 2. … 5."): pergunta, itens [textos já revelados], total (nº de linhas, padrão 5),
    em_itens [índice da palavra em que cada item NOVO entra], cor_itens (padrão verde; ex. "vermelho" para sinais de golpe). Repita com o mesmo "id" nas cenas seguintes
    acrescentando itens: só os itens novos entram (com pop), cada um na sua palavra."""
    vivo = True
    def sprite(s, p):
        e = s.e; im = Image.new('RGBA', (W, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        perg = e.get('pergunta', ''); f = fit(perg.upper(), A, 96, 40, 960)
        contorno_txt(d, (W / 2, 70), perg.upper(), f, NAVY, 0)
        itens = e.get('itens', []); tot = e.get('total', 5); novos_de = getattr(s, 'novos_de', 0); tl = getattr(s, 'tl', 99)
        for i in range(tot):
            y = 180 + i * 92
            d.text((80, y), f'{i + 1}.', font=A(66), fill=NAVY + (255,), anchor='lm')
            if i < len(itens):
                tis = getattr(s, 't_itens', None); j = i - novos_de
                q = 1.0 if i < novos_de else (ease((getattr(s, 'tcena', 99) - tis[j]) / 0.35) if tis and j < len(tis) else ease(tl / 0.35))
                if q <= 0: continue
                t = itens[i].upper(); fi = fit(t, A, 66, 30, 820)
                lay = Image.new('RGBA', (900, 90), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
                dl.text((10, 45), t, font=fi, fill=cor(e.get('cor_itens'), (46, 140, 82)) + (255,), anchor='lm')
                if q < 1:
                    k = 0.6 + 0.4 * back(q); lay = lay.resize((int(900 * k), int(90 * k)), Image.BILINEAR)
                im.alpha_composite(lay, (150, int(y - lay.height / 2)))
        return im, 0, int(e.get('y', 150) - 40)


class Cartao(El):
    """Cartão de personagem que apresenta quem é ("CAIO, 24 ANOS"): nome, sub, x, y. Desliza da esquerda."""
    def __init__(s, e):
        super().__init__(e); fn = A(84); fs = A(42); nome = e['nome'].upper(); sub = e.get('sub', '').upper()
        w = int(max(tw(nome, fn), tw(sub, fs)) + 90); h = 190 if sub else 130
        im, d = adesivo(w, h, NAVY, NAVY, 18, 0, 10)
        d.rectangle((0, 0, 16, h - 1), fill=GOLD_L + (255,))
        d.text((46, 74), nome, font=fn, fill=CREME + (255,), anchor='lm')
        if sub: d.text((48, 148), sub, font=fs, fill=GOLD_L + (255,), anchor='lm')
        s.img = im
    def sprite(s, p): return s.img, int(s.e.get('x', 60)), int(s.e.get('y', 1000))


class Botao(El):
    """Botão de app que a pessoa vê e não consegue usar (referência: "DEVOLVER" que trava com um X):
    texto, cor (verde), trava_em (índice da palavra em que ele trava: fica cinza com cadeado + X vermelho), x, y."""
    vivo = True
    def __init__(s, e):
        super().__init__(e); f = A(e.get('tamanho', 62)); t = e['texto'].upper()
        s.w = int(tw(t, f) + 160); s.h = int(f.size * 1.9); s.f = f; s.t = t
    def sprite(s, p):
        e = s.e; tl = getattr(s, 'tl', 99); trava = getattr(s, 't_trava', None)
        q = 0 if trava is None else ease((tl - trava) / 0.25)
        im = Image.new('RGBA', (s.w + 120, s.h + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        c0 = cor(e.get('cor', 'verde')); c1 = (150, 155, 162)
        c = tuple(int(a + (b - a) * q) for a, b in zip(c0, c1))
        press = 6 if trava is not None and 0 < tl - trava < 0.15 else 0
        d.rounded_rectangle((40, 50 + 10, 40 + s.w, 50 + s.h + 10), s.h // 2, fill=SOMBRA + (255,))
        d.rounded_rectangle((40, 50 + press, 40 + s.w, 50 + s.h + press), s.h // 2, fill=c + (255,), outline=NAVY + (255,), width=5)
        tx = 40 + s.w / 2 + (24 if q > 0.5 else 0)
        d.text((tx, 50 + s.h / 2 + press + 2), s.t, font=s.f, fill=WHITE + (255,), anchor='mm')
        if q > 0.5:   # cadeado
            lx, ly = 40 + 70, 50 + s.h / 2 + press
            d.rounded_rectangle((lx - 22, ly - 6, lx + 22, ly + 30), 6, fill=WHITE + (255,))
            d.arc((lx - 15, ly - 32, lx + 15, ly + 4), 180, 360, fill=WHITE + (255,), width=7)
            d.line((lx - 12, ly - 15, lx - 12, ly - 2), fill=WHITE + (255,), width=7)
            d.line((lx + 12, ly - 15, lx + 12, ly - 2), fill=WHITE + (255,), width=7)
        if q > 0:
            k = back(q); r = 52 * k; cx, cy = 40 + s.w + 10, 50 + 8
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(181, 71, 58, 255), outline=WHITE + (255,), width=6)
            if k > 0.5:
                a = r * 0.45
                d.line((cx - a, cy - a, cx + a, cy + a), fill=WHITE + (255,), width=10)
                d.line((cx - a, cy + a, cx + a, cy - a), fill=WHITE + (255,), width=10)
        return s.at(im, e.get('x', 540), e.get('y', 1100))


class Titulo(El):
    """Título-objeto grande e "fofo" (como "FAZENDA DE OVOS DE PATO"): letras entram uma a uma quicando,
    preenchimento dourado ou branco com contorno grosso azul-marinho, leve inclinação. texto (aceita \\n), cor, y, tamanho."""
    def __init__(s, e):
        super().__init__(e); s.linhas = e['texto'].upper().split('\n'); size = e.get('tamanho', 120)
        while max(tw(l, A(size)) for l in s.linhas) > 900 and size > 50: size -= 4
        s.f = A(size); s.size = size; n = sum(len(l) for l in s.linhas); s.dur = 0.35 + 0.035 * n
    def sprite(s, p):
        e = s.e; f = s.f; size = s.size; c = cor(e.get('cor', 'gold'))
        h = int(len(s.linhas) * size * 1.15 + 80); im = Image.new('RGBA', (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        k = 0; tdur = p * s.dur
        for li, l in enumerate(s.linhas):
            x = (W - tw(l, f)) / 2; y = 50 + size * 0.55 + li * size * 1.15
            for ch in l:
                q = (tdur - 0.035 * k) / 0.3; k += 1
                cw = tw(ch, f)
                if q > 0 and ch != ' ':
                    b = back(min(1.0, q)); yy = y - 70 * (1 - b)
                    d.text((x + cw / 2 + 8, yy + 9), ch, font=f, fill=(0, 0, 0, 70), anchor='mm', stroke_width=10, stroke_fill=(0, 0, 0, 70))
                    d.text((x + cw / 2, yy), ch, font=f, fill=c + (255,), anchor='mm', stroke_width=10, stroke_fill=NAVY + (255,))
                x += cw
        im = im.rotate(e.get('inclina', 3), resample=Image.BICUBIC, expand=False)
        return im, 0, int(e.get('y', 300) - h / 2)


class Contador(El):
    """Contador que sobe (como "COCÔ ×348" ou o saldo "R$ 40.263 → R$ 48.000"): de, ate, prefixo, sufixo, rotulo,
    x, y, tamanho, cor (navy), caixa (true = dentro de pílula verde, como o saldo de app)."""
    def __init__(s, e): super().__init__(e); s.dur = e.get('duracao', 1.4)
    def sprite(s, p):
        e = s.e; v = e.get('de', 0) + (e['ate'] - e.get('de', 0)) * ease(p)
        t = f"{e.get('prefixo', '')}{brl(v, e.get('casas', 0))}{e.get('sufixo', '')}"
        tf = f"{e.get('prefixo', '')}{brl(e['ate'], e.get('casas', 0))}{e.get('sufixo', '')}"
        f = A(e.get('tamanho', 110)); w = int(tw(tf, f) + 90); h = int(f.size * 1.5) + (60 if e.get('rotulo') else 0)
        im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if e.get('caixa', True):
            d.rounded_rectangle((10, 12, w + 10, h + 12), 30, fill=(0, 0, 0, 60))
            d.rounded_rectangle((0, 0, w, h), 30, fill=(32, 92, 62, 255), outline=NAVY + (255,), width=5)
            d.text((w / 2, f.size * 0.78), t, font=f, fill=WHITE + (255,), anchor='mm')
        else:
            d.text((w / 2, f.size * 0.78), t, font=f, fill=cor(e.get('cor', 'gold')) + (255,), anchor='mm', stroke_width=9, stroke_fill=NAVY + (255,))
        if e.get('rotulo'):
            d.text((w / 2, h - 34), e['rotulo'].upper(), font=A(40), fill=(GOLD_L if e.get('caixa', True) else NAVY) + (255,), anchor='mm')
        return s.at(im, e.get('x', 540), e.get('y', 300))


class Particulas(El):
    """Movimento secundário contínuo: efeito "brilho" (estrelinhas em volta de x,y), "moedas" (caindo do alto até y),
    "gotas" (pingando), "poeira" (saindo do chão); x, y, raio, n."""
    vivo = True
    def __init__(s, e):
        super().__init__(e); import random; s.r = random.Random(hash(json.dumps(e, sort_keys=True)) % 10000)
        s.pts = [(s.r.random(), s.r.random(), s.r.random()) for _ in range(e.get('n', 14))]
        if e.get('efeito') == 'moedas':
            m = imagem_elenco('steady', 'O01'); k = 70 / m.width; s.moeda = m.resize((int(m.width * k), int(m.height * k)), Image.LANCZOS)
    def sprite(s, p):
        e = s.e; T = getattr(s, 'T', 0); tl = getattr(s, 'tl', 99); tipo = e.get('efeito', 'brilho')
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        x, y = e.get('x', 540), e.get('y', 700); R = e.get('raio', 300); a0 = min(1.0, tl / 0.3)
        for i, (u, v, w) in enumerate(s.pts):
            if tipo == 'brilho':
                fase = (T * 0.9 + w) % 1.0; al = math.sin(math.pi * fase) * a0
                px, py = x + (u - 0.5) * 2 * R, y + (v - 0.5) * 2 * R * 0.7; r = 10 + 16 * math.sin(math.pi * fase)
                c = GOLD_L + (int(255 * al),)
                d.polygon([(px, py - r), (px + r * 0.28, py - r * 0.28), (px + r, py), (px + r * 0.28, py + r * 0.28),
                           (px, py + r), (px - r * 0.28, py + r * 0.28), (px - r, py), (px - r * 0.28, py - r * 0.28)], fill=c)
            elif tipo == 'moedas':
                fase = (T * (0.45 + 0.3 * w) + v) % 1.0; px = x + (u - 0.5) * 2 * R; py = -80 + fase * (y + 120)
                mm = s.moeda.rotate(360 * fase * (1 if i % 2 else -1), resample=Image.BICUBIC, expand=True)
                if a0 < 1: mm.putalpha(mm.getchannel('A').point(lambda vv: int(vv * a0)))
                im.alpha_composite(mm, (int(px - mm.width / 2), int(py - mm.height / 2)))
            elif tipo == 'gotas':
                fase = (T * (0.8 + 0.5 * w) + v) % 1.0; px = x + (u - 0.5) * 2 * R; py = y + fase * 260
                al = (1 - fase) * a0; d.ellipse((px - 11, py - 15, px + 11, py + 15), fill=(84, 160, 214, int(230 * al)))
            else:  # poeira
                fase = (T * (0.6 + 0.4 * w) + v) % 1.0; px = x + (u - 0.5) * 2 * R * (0.4 + fase); py = y - fase * 140
                r = 10 + 26 * fase; d.ellipse((px - r, py - r, px + r, py + r), fill=(170, 150, 120, int(150 * (1 - fase) * a0)))
        return im, 0, 0


class Destaque(El):
    """Brilho pulsando em volta de uma área (o objeto de que a fala está falando "acende", como as ripas amarelas
    do telhado): x, y, largura, altura, cor (gold), forma ("retangulo" | "circulo")."""
    vivo = True
    def sprite(s, p):
        e = s.e; T = getattr(s, 'T', 0); w, h = e.get('largura', 400), e.get('altura', 200); c = cor(e.get('cor', 'gold'))
        pul = 0.5 + 0.5 * math.sin(2 * math.pi * 1.4 * T); m = 40
        im = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        box = (m, m, m + w, m + h)
        fn = d.ellipse if e.get('forma') == 'circulo' else (lambda b, **k: d.rounded_rectangle(b, 30, **k))
        fn(box, outline=c + (int(110 + 120 * pul),), width=int(10 + 8 * pul))
        glow = im.filter(ImageFilter.GaussianBlur(14)); glow.alpha_composite(im)
        return glow, int(e.get('x', 540) - w / 2 - m), int(e.get('y', 700) - h / 2 - m)


TIPOS.update({'etiqueta': Etiqueta, 'setas': Setas, 'calculadora': Calculadora, 'topo': Topo, 'cartao': Cartao,
              'botao': Botao, 'titulo': Titulo, 'contador': Contador, 'particulas': Particulas, 'destaque': Destaque})


# ---------- cenários (fundo ilustrado da cena inteira, no lugar do papel) ----------
_cen = {}
def gradiente(c0, c1, h=H):
    import numpy as np
    t = np.linspace(0, 1, h)[:, None]
    a = (np.array(c0)[None, None, :] * (1 - t[..., None]) + np.array(c1)[None, None, :] * t[..., None])
    return Image.fromarray(np.repeat(a, W, axis=1).astype('uint8'), 'RGB')


def cenario_img(nome):
    """'sala' (parede, janela de noite, abajur aceso, piso), 'noite' (céu azul-marinho, lua, prédios), 'rua'
    (céu claro, nuvens, casinhas, calçada), 'escritorio' (parede, quadro de gráfico, mesa). Chão em y≈1180."""
    if nome in _cen: return _cen[nome]
    import random; rnd = random.Random(3)
    if nome == 'sala':
        im = gradiente((236, 222, 196), (214, 196, 166)); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1150, W, H), fill=(150, 104, 70)); d.rectangle((0, 1140, W, 1160), fill=(118, 80, 52))
        for x in range(-40, W, 180): d.line((x, 1160, x + 60, H), fill=(132, 90, 60), width=4)
        d.rounded_rectangle((90, 330, 430, 760), 16, fill=(32, 46, 78), outline=(240, 232, 214), width=16)
        d.line((260, 330, 260, 760), fill=(240, 232, 214), width=10); d.line((90, 545, 430, 545), fill=(240, 232, 214), width=10)
        d.ellipse((300, 380, 380, 460), fill=(246, 230, 170))
        for _ in range(9): sx, sy = rnd.randint(110, 410), rnd.randint(350, 740); d.ellipse((sx - 3, sy - 3, sx + 3, sy + 3), fill=(255, 255, 255, 200))
        d.rectangle((70, 760, 450, 784), fill=(240, 232, 214))
        d.rounded_rectangle((640, 380, 900, 560), 10, fill=(250, 246, 236), outline=(118, 80, 52), width=12)
        d.polygon([(660, 540), (740, 450), (800, 510), (840, 470), (880, 540)], fill=(98, 150, 110))
        d.ellipse((815, 410, 855, 450), fill=(226, 182, 84))
        glow = Image.new('L', (W, H), 0); ImageDraw.Draw(glow).ellipse((700, 640, 1180, 1120), fill=120)
        glow = glow.filter(ImageFilter.GaussianBlur(90)); im = Image.composite(Image.new('RGB', (W, H), (255, 214, 140)), im, glow)
        d = ImageDraw.Draw(im, 'RGBA'); d.polygon([(880, 760), (1000, 760), (1030, 860), (850, 860)], fill=(226, 182, 84))
        d.rectangle((935, 860, 945, 1140), fill=(80, 60, 40)); d.ellipse((880, 1125, 1000, 1150), fill=(80, 60, 40))
        # 27/12/2026: mais detalhe (rodapé, tapete, vaso de planta, prateleira com livros) para a sala parecer um lugar
        d.rectangle((0, 1128, W, 1142), fill=(246, 238, 222))
        d.ellipse((150, 1170, 930, 1290), fill=(27, 42, 65, 55)); d.ellipse((190, 1184, 890, 1276), outline=(156, 122, 60, 110), width=5)
        d.rounded_rectangle((520, 640, 640, 652), 4, fill=(118, 80, 52))
        for n, (bw_, bh_, c_) in enumerate(((18, 70, (27, 42, 65)), (14, 58, (156, 122, 60)), (20, 76, (181, 71, 58)), (16, 64, (98, 150, 110)))):
            bx = 532 + sum(w_ + 4 for w_, _, _ in ((18, 0, 0), (14, 0, 0), (20, 0, 0), (16, 0, 0))[:n]); d.rectangle((bx, 640 - bh_, bx + bw_, 640), fill=c_)
        d.polygon([(30, 1140), (46, 1060), (114, 1060), (130, 1140)], fill=(181, 112, 80)); d.rectangle((40, 1052, 120, 1066), fill=(160, 96, 66))
        for ang, ln in ((-40, 150), (-15, 190), (10, 200), (35, 160), (-62, 110), (58, 120)):
            a_ = math.radians(ang); ex, ey = 80 + math.sin(a_) * ln * 0.75, 1056 - math.cos(a_) * ln * 0.75
            d.line((80, 1056, ex, ey), fill=(70, 120, 84), width=6)
            d.ellipse((ex - 30, ey - 16, ex + 30, ey + 16), fill=(98, 150, 110))
    elif nome == 'noite':
        im = gradiente((16, 26, 48), (40, 58, 92)); d = ImageDraw.Draw(im, 'RGBA')
        for _ in range(70): sx, sy = rnd.randint(0, W), rnd.randint(80, 900); r = rnd.choice((2, 2, 3, 4)); d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(255, 255, 255, rnd.randint(120, 230)))
        d.ellipse((760, 230, 900, 370), fill=(246, 236, 196)); d.ellipse((800, 210, 930, 340), fill=(16, 26, 48, 0))
        x = -20
        while x < W:
            bw, bh = rnd.randint(110, 200), rnd.randint(280, 560); d.rectangle((x, 1160 - bh, x + bw, 1160), fill=(24, 36, 60))
            for wy in range(1160 - bh + 30, 1140, 56):
                for wx in range(x + 18, x + bw - 30, 44):
                    if rnd.random() < 0.45: d.rectangle((wx, wy, wx + 20, wy + 28), fill=(246, 214, 130, 220))
            x += bw + rnd.randint(8, 30)
        d.rectangle((0, 1160, W, H), fill=(30, 40, 58))
    elif nome == 'rua':
        im = gradiente((150, 200, 236), (226, 240, 246)); d = ImageDraw.Draw(im, 'RGBA')
        pass   # nuvens: desenhadas na camada viva (andam devagar), ver cenario_vivo()
        cols = [(214, 120, 96), (98, 150, 110), (226, 182, 84), (110, 140, 190)]; x = -30
        for i in range(6):
            bw = 210; top = 760 + (i % 2) * 60; c = cols[i % 4]
            d.rectangle((x, top, x + bw, 1150), fill=(250, 246, 236), outline=(200, 190, 170), width=4)
            d.polygon([(x - 18, top), (x + bw / 2, top - 120), (x + bw + 18, top)], fill=c)
            d.rectangle((x + 80, 1020, x + 130, 1150), fill=(118, 80, 52))
            d.rectangle((x + 30, top + 60, x + 80, top + 120), fill=(150, 200, 236)); d.rectangle((x + 130, top + 60, x + 180, top + 120), fill=(150, 200, 236))
            x += bw + 10
        d.rectangle((0, 1150, W, 1200), fill=(200, 196, 186)); d.rectangle((0, 1200, W, H), fill=(84, 90, 100))
        for x in range(0, W, 200): d.rectangle((x + 40, 1420, x + 140, 1436), fill=(240, 240, 240))
    else:  # escritorio
        im = gradiente((226, 230, 236), (200, 206, 216)); d = ImageDraw.Draw(im, 'RGBA')
        d.rounded_rectangle((120, 300, 960, 760), 18, fill=(250, 250, 250), outline=(27, 42, 65), width=10)
        pts = [(180, 690), (320, 620), (450, 650), (600, 520), (750, 560), (900, 380)]
        d.line(pts, fill=(62, 124, 89), width=14, joint='curve')
        d.rectangle((0, 1050, W, 1110), fill=(118, 80, 52)); d.rectangle((0, 1110, W, H), fill=(170, 176, 186))
    _cen[nome] = im
    return im


def luz(fr, nome, T):
    """Iluminação da cena: 'noite' (azulada + vinheta), 'alerta' (vinheta vermelha pulsando), 'quente' (abajur)."""
    if not nome: return fr
    import numpy as np
    a = np.asarray(fr.convert('RGB')).astype(np.float32)
    yy, xx = np.ogrid[:H, :W]; r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.42) / (H * 0.62)) ** 2)
    vin = np.clip(r - 0.55, 0, 1)[..., None]
    if nome == 'noite': a = a * (1 - 0.55 * vin) * np.array([0.86, 0.9, 1.04])
    elif nome == 'alerta':
        k = 0.35 + 0.25 * math.sin(2 * math.pi * 1.5 * T); a = a * (1 - k * vin) + np.array([200, 30, 30]) * (k * vin)
    elif nome == 'quente': a = a * (1 - 0.4 * vin) * np.array([1.05, 0.98, 0.88])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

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


LEG = {'palavras': 3, 'estilo': 'blocos'}   # trocado pelo "legenda" do roteiro em render()


def montar(cenas):
    """Cria os objetos de cada cena, marca o que continua da cena anterior (não anima de novo)
    e o que sai antes da próxima cena (anima a saída). Elementos com o mesmo "id" em cenas seguidas não saem
    nem entram de novo: deslizam da posição/tamanho antigos para os novos (continuidade, como um objeto só)."""
    ant = set(); ant_id = {}
    for i, k in enumerate(cenas):
        prox_vis = cenas[i + 1]['c'].get('visual', []) if i + 1 < len(cenas) else []
        prox = {key(e) for e in prox_vis}; prox_ids = {e['id'] for e in prox_vis if e.get('id')}
        els = []; ids_aqui = {}
        tsi = lambda n: k['ts'][min(n, len(k['ts']) - 1)] if isinstance(n, int) else float(n)
        for j, e in enumerate(k['c'].get('visual', [])):
            o = TIPOS[e['tipo']](e); em = e.get('em', 0); kk = key(e)
            o.novo = kk not in ant; o.sai = kk not in prox and i + 1 < len(cenas); o.fase = (hash(kk) % 100) / 100
            o.antigo = None
            if e.get('id'):
                ids_aqui[e['id']] = o
                if e['id'] in prox_ids: o.sai = False
                if e['id'] in ant_id and o.novo:
                    o.antigo = ant_id[e['id']]; o.novo = False
                    if isinstance(o, Topo): o.novos_de = len(o.antigo.e.get('itens', [])); o.t_novo = tsi(em)
            if isinstance(o, Topo) and o.antigo is None: o.novos_de = 0; o.t_novo = tsi(em)
            if isinstance(o, Topo) and e.get('em_itens'): o.t_itens = [tsi(n) for n in e['em_itens']]
            if isinstance(o, Personagem) and e.get('depois_em') is not None: o.t_depois = tsi(e['depois_em'])
            if isinstance(o, Calculadora) and 'resultado_em' in e: o.t_res_abs = tsi(e['resultado_em'])
            if isinstance(o, Botao) and 'trava_em' in e: o.t_trava_abs = tsi(e['trava_em'])
            o.t0 = 0 if not o.novo else tsi(em)
            if e['tipo'] == 'lista':
                o.t_itens = [k['ts'][min(it.get('em', 0), len(k['ts']) - 1)] if o.novo else -9 for it in e['itens']]
            if e['tipo'] == 'barras' and o.novo and any('em' in it for it in e['itens']):
                o.atr = [max(0.0, k['ts'][min(it['em'], len(k['ts']) - 1)] - o.t0) if 'em' in it else 0.1 * n
                         for n, it in enumerate(e['itens'])]
                o.dur = max(o.dur, max(o.atr) + 0.8)
            if isinstance(o, Calculadora): o.t_res = (getattr(o, 't_res_abs', None) or (o.t0 + k['dur'] * 0.5)) - o.t0
            if isinstance(o, Botao) and hasattr(o, 't_trava_abs'): o.t_trava = o.t_trava_abs - o.t0
            els.append(o)
        k['els'] = els; ant = {key(e) for e in k['c'].get('visual', [])}; ant_id = ids_aqui
        k['blocos'] = blocos(k['ws'], maxw=LEG['palavras'], maxc=17 if LEG['palavras'] >= 3 else 14)


_cache = {}
def sprite(o, p):
    vivo = getattr(o, 'vivo', False)
    if p >= 1 and not vivo and id(o) in _cache: return _cache[id(o)]
    r = o.sprite(min(1.0, p))
    if p >= 1 and not vivo: _cache[id(o)] = r
    return r


def put(fr, im, cx, cy, sc=1.0, alpha=1.0, rot=0.0, sx=1.0, sy=1.0):
    """sx/sy: "squash & stretch" (achata ao cair, estica ao subir), multiplicam a escala em cada eixo."""
    if alpha <= 0.01 or sc <= 0.02: return
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    kx, ky = sc * sx, sc * sy
    if abs(kx - 1) > 0.004 or abs(ky - 1) > 0.004:
        im = im.resize((max(1, int(im.width * kx)), max(1, int(im.height * ky))), Image.BILINEAR)
    if alpha < 0.99:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    if x >= 0 and y >= 0 and x + im.width <= fr.width and y + im.height <= fr.height: fr.alpha_composite(im, (x, y))
    else:
        x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, fr.width - x), min(im.height, fr.height - y)
        if x1 > x0 and y1 > y0: fr.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))


def entrada(o, q):
    """Movimento de entrada por tipo: (dx, dy, escala, alpha). q = 0..1."""
    b, e = back(q), ease(q)
    if isinstance(o, Faixa): return 0, -170 * (1 - b), 1, e
    if isinstance(o, (Steady, Personagem)) and o.andando(): return 0, 0, 1, 1
    if isinstance(o, (Steady, Personagem)):
        lado = -1 if o.e.get('x', 540) < 540 else 1
        return lado * 620 * (1 - b), 0, 1, 1
    if isinstance(o, Balao): return 0, 30 * (1 - b), 0.3 + 0.7 * b, min(1, q * 2.5)
    if isinstance(o, Celular): return 0, 900 * (1 - b), 1, 1
    if isinstance(o, Selo): return 0, 0, 1 + 0.9 * (1 - e), min(1, q * 3)
    if isinstance(o, (Barras, Linhas, Medidor)): return 0, 120 * (1 - e), 0.92 + 0.08 * e, e
    if isinstance(o, Cards): return 0, 0, 1, 1
    if isinstance(o, (Titulo, Topo, Setas, Particulas)): return 0, 0, 1, 1      # animam por dentro
    if isinstance(o, Cartao): return -700 * (1 - b), 0, 1, 1
    if isinstance(o, Calculadora): return 0, 700 * (1 - b), 1, 1
    if isinstance(o, (Etiqueta, Botao, Contador)): return 0, 0, 0.2 + 0.8 * b, min(1, q * 3)
    if isinstance(o, Destaque): return 0, 0, 1.15 - 0.15 * e, e
    return 0, 140 * (1 - b), 0.75 + 0.25 * b, e


def squash(q):
    """Achata e estica na entrada (desenho animado): devolve (sx, sy). q = 0..1 da entrada."""
    if q >= 1 or q <= 0: return 1.0, 1.0
    a = 0.16 * math.sin(math.pi * min(1.0, q * 1.6)) * (1 - q)
    return 1 + a, 1 - a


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
        o.T = T; o.tcena = t
        if isinstance(o, Topo) and not o.novo: o.tl = t - getattr(o, 't_novo', 0)
        else: o.tl = (t - o.t0) if o.novo else (t + 9.0 if o.antigo is None else t)
        q = (t - o.t0) / o.dur if o.novo else 9.0
        if q < 0: continue
        im, x, y = sprite(o, q)
        cx, cy = x + im.width / 2, y + im.height / 2
        qe = (t - o.t0) / ENT if o.novo else 9.0
        dx, dy, sc, al = entrada(o, min(1.0, qe)) if qe < 1 else (0, 0, 1, 1)
        sx, sy = squash(qe) if (o.novo and not isinstance(o, (Lista, Topo, Titulo, Setas, Particulas, Destaque, Faixa))
                                and not getattr(o, 'R', None)) else (1.0, 1.0)
        # continuidade: mesmo "id" na cena anterior → desliza da posição/tamanho antigos (0,55 s)
        if o.antigo is not None and getattr(o.antigo, 'ult', None):
            m = ease(min(1.0, t / 0.55))
            if m < 1:
                ax, ay, aw = o.antigo.ult; k_ = (aw / max(1, im.width)) if aw else 1
                dx += (ax - cx) * (1 - m); dy += (ay - cy) * (1 - m); sc *= k_ + (1 - k_) * m
        rot = 0
        if isinstance(o, (Steady, Personagem)) and not o.e.get('pose', '').startswith('O'):
            # sombra no chão: o personagem "pisa" no cenário
            base_y = o.e.get('base', 1180) + sdy; sw = o.alt * 0.5 if getattr(o, 'R', None) else im.width * 0.62
            sh = Image.new('RGBA', (int(sw), 44), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((0, 0, sw - 1, 43), fill=(0, 0, 0, 55))
            put(fr, sh, cx + dx, base_y - 6, 1.0 - 0.04 * math.sin(2 * math.pi * (0.42 * T + o.fase)), al * qs)
        if isinstance(o, (Steady, Personagem)):
            an = o.e.get('anim', 'respira'); ta = t - o.t0 - ENT if o.novo else t
            rot = 2.5 * math.sin(2 * math.pi * (0.55 * T + o.fase)); bob *= 1.4
            if an == 'treme' and 0 <= ta < 0.9: dx += 16 * math.sin(2 * math.pi * 11 * ta) * (1 - ta / 0.9)
            if an == 'pula' and 0 <= ta < 0.7: dy -= 110 * math.sin(math.pi * ta / 0.7)
            if an == 'parado': rot, bob = 0, bob * 0.3
            if getattr(o, 'R', None): rot, bob = 0, 0          # o corpo articulado já respira sozinho
        if isinstance(o, Balao) and qe >= 1: bob *= 0.6
        if isinstance(o, Selo) and qe >= 1:
            sc *= 1 + 0.035 * math.sin(2 * math.pi * (0.9 * T + o.fase))
        if isinstance(o, (Barras, Linhas, Medidor)): bob *= 0.4
        if isinstance(o, (Topo, Setas, Particulas, Destaque, Cartao, Etiqueta)): bob *= 0.25
        if isinstance(o, (Steady, Personagem)) and qe >= 1 and not getattr(o, 'R', None):      # respiração com squash leve (não só balanço)
            br = 0.012 * math.sin(2 * math.pi * (0.55 * T + o.fase)); sx *= 1 - br; sy *= 1 + br
        if isinstance(o, (Steady, Personagem)): dy += im.height * sc * (1 - sy) / 2     # pés no chão ao achatar
        o.ult = (cx + dx, cy + dy + bob + sdy, im.width * sc * ssc)
        put(fr, im, cx + dx, cy + dy + bob + sdy, sc * ssc, al * qs, rot, sx, sy)
    return fr


def cam_cena(c):
    cm = c.get('camera') or {}
    return (cm.get('zoom', 1.0), cm.get('x', W / 2), cm.get('y', 760))


def camera(fr, k, t, T, fator=1.0, rgba=False):
    """Câmera sempre andando (zoom e deriva lentos) + 'soco' de zoom no começo de cada cena.
    Desde 20/12/2026: "camera" da cena {zoom, x, y} = a câmera chega perto daquele ponto, vindo suavemente de onde
    a cena anterior estava (como as referências que "entram" no telhado); "corte": "zoom" (atravessa com zoom
    rápido) | "lateral" (chicote para o lado, com borrão) | "suave" (sem soco); tremor curto em todo impacto."""
    import cv2, numpy as np
    c = k['c']; z1, x1, y1 = cam_cena(c); z0, x0, y0 = k.get('cam_prev', (z1, x1, y1))
    m = ease(min(1.0, t / c.get('camera', {}).get('tempo', 0.9))) if (z0, x0, y0) != (z1, x1, y1) else 1.0
    z = z0 + (z1 - z0) * m; px = x0 + (x1 - x0) * m; py = y0 + (y1 - y0) * m
    corte = c.get('corte', 'soco')
    s = z * (1.035 + 0.025 * math.sin(2 * math.pi * T / 9.0))
    if corte == 'soco': s += 0.045 * (1 - ease(min(1.0, t / 0.45)))
    if corte == 'zoom': s *= 1 + 0.6 * (1 - ease(min(1.0, t / 0.35)))
    ox, oy = 14 * math.sin(2 * math.pi * T / 13.0), 10 * math.sin(2 * math.pi * T / 11.0)
    if corte == 'lateral': ox += W * 0.55 * (1 - ease(min(1.0, t / 0.3)))
    for ti in k.get('tremores', []):
        u = t - ti
        if 0 <= u < 0.35: a_ = 18 * (1 - u / 0.35); ox += a_ * math.sin(2 * math.pi * 23 * u); oy += a_ * math.cos(2 * math.pi * 19 * u)
    # zoom em torno do ponto de interesse, que vai para o centro da tela conforme o zoom cresce
    tx = (W / 2 - px) * (1 - 1 / max(z, 1e-3)) if z > 1 else 0; ty = (760 - py) * (1 - 1 / max(z, 1e-3)) if z > 1 else 0
    cx, cy = px, py
    if fator != 1.0: s = 1 + (s - 1) * fator; ox *= fator; oy *= fator; tx *= fator; ty *= fator
    M = np.float32([[s, 0, (1 - s) * cx + ox + tx * s], [0, s, (1 - s) * cy + oy + ty * s]])
    if rgba:
        a = np.asarray(fr.convert('RGBA'))
        out = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    else:
        a = np.asarray(fr.convert('RGB'))
        out = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if corte == 'lateral' and t < 0.3:
        kb = int(3 + 60 * (1 - t / 0.3)); out = cv2.blur(out, (kb, 1))
    if corte == 'zoom' and t < 0.25:
        out = cv2.addWeighted(out, 0.7, cv2.GaussianBlur(out, (0, 0), 6), 0.3, 0)
    return Image.fromarray(out)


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


def legenda_karaoke(bl, atual):
    """Trecho inteiro na tela com a palavra falada agora em amarelo e levemente maior (como a fazenda de patos)."""
    toks = [(w.upper().rstrip(':;'), h) for _, (w, h) in bl]
    size = 96; f = A(size)
    larg = lambda f, size: sum(tw(t, A(int(size * 1.08))) for t, _ in toks) + (tw(' ', f) + int(size * 0.14)) * (len(toks) - 1)
    while size > 56 and larg(f, size) > 980: size -= 4; f = A(size)
    sp = tw(' ', f) + int(size * 0.14)  # folga: o contorno não cola na vizinha
    fa = A(int(size * 1.08))
    slot = [tw(t, fa) for t, _ in toks]  # cada palavra reserva a largura da versão ampliada: espaço igual dos dois lados
    tot = sum(slot) + sp * (len(toks) - 1)
    im = Image.new('RGBA', (int(tot + 60), int(size * 2.0)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
    for j, (t, h) in enumerate(toks):
        on = j == atual
        ff = fa if on else f
        d.text((x + slot[j] / 2, size * 1.0), t, font=ff, fill=(GOLD_L if (on or h) else WHITE) + (255,), anchor='mm',
               stroke_width=9, stroke_fill=NAVY + (255,))
        x += slot[j] + sp
    return im


def legenda(fr, k, t):
    ativo = None
    for b in k['blocos']:
        if k['ts'][b[0][0]] <= t: ativo = b
    if ativo:
        cap_y = k['c'].get('legenda_y', LEG.get('y', CAP_Y))
        if LEG['estilo'] == 'karaoke':
            atual = max([j for j, (i, _) in enumerate(ativo) if k['ts'][i] <= t] or [0])
            im = legenda_karaoke(ativo, atual); q = (t - k['ts'][ativo[0][0]]) / 0.12
            put(fr, im, W / 2, cap_y, 1.08 - 0.08 * ease(q) if q < 1 else 1.0)
            return fr
        im = legenda_img(ativo); q = (t - k['ts'][ativo[0][0]]) / 0.14
        sc = 1.14 - 0.14 * ease(q) if q < 1 else 1.0
        put(fr, im, W / 2, cap_y + (18 * (1 - ease(q)) if q < 1 else 0), sc)
    return fr


_fms = {}
def fundo_cena(bg, k, fm):
    """Papel creme (padrão) ou cenário ilustrado da cena ("cenario": sala | noite | rua | escritorio).
    27/12/2026: o cenário fica levemente desfocado (profundidade: personagens e números "saltam" na frente) e tem
    movimento próprio (estrelas piscando, nuvens andando, poeira na luz do abajur). "foco": false desliga o desfoque."""
    nome = k['c'].get('cenario')
    if not nome: return fm
    foco = k['c'].get('foco', True)
    kk = (nome, foco)
    if kk not in _fms:
        base = cenario_img(nome).convert('RGBA')
        if foco: base = base.filter(ImageFilter.GaussianBlur(2.2))
        _fms[kk] = lambda T, b=base, n=nome: cenario_vivo(n, b.copy(), T)
    return _fms[kk]


def cenario_vivo(nome, fr, T):
    """Movimento secundário do cenário, desenhado por cima da base a cada quadro."""
    import random
    d = ImageDraw.Draw(fr, 'RGBA')
    if nome in ('sala', 'noite'):
        rnd = random.Random(11); n = 9 if nome == 'sala' else 40
        for i in range(n):
            if nome == 'sala': sx, sy = rnd.randint(110, 410), rnd.randint(350, 740)
            else: sx, sy = rnd.randint(0, W), rnd.randint(80, 900)
            a = 0.5 + 0.5 * math.sin(2 * math.pi * (T * rnd.uniform(0.3, 0.9) + rnd.random()))
            r = 2 + 4 * a
            d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(255, 250, 225, int(90 + 160 * a)))
            if a > 0.85: d.line((sx - 12, sy, sx + 12, sy), fill=(255, 250, 225, 150), width=2); d.line((sx, sy - 12, sx, sy + 12), fill=(255, 250, 225, 150), width=2)
    if nome == 'sala':     # poeira flutuando na luz do abajur
        rnd = random.Random(5)
        for i in range(14):
            bx, by = rnd.uniform(760, 1060), rnd.uniform(700, 1100); sp = rnd.uniform(6, 16)
            x = bx + 18 * math.sin(T * 0.6 + i); y = by - (T * sp) % 380
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 236, 190, 150))
    if nome == 'rua':      # nuvens andando
        for cx0, cy, v in ((180, 260, 14), (720, 180, 9), (930, 380, 18)):
            cx = (cx0 + T * v) % (W + 400) - 200
            for dx, r in ((-60, 56), (0, 78), (64, 58)): d.ellipse((cx + dx - r, cy - r, cx + dx + r, cy + r), fill=(255, 255, 255, 235))
    if nome == 'escritorio':   # gráfico do quadro pulsando
        a = 0.5 + 0.5 * math.sin(2 * math.pi * T / 1.6); r = 12 + 8 * a
        d.ellipse((900 - r, 380 - r, 900 + r, 380 + r), fill=(62, 124, 89, int(120 + 100 * a)))
    return fr


def quadro(bg, k, t, legenda_on=True, T=None, fm=None):
    T = t if T is None else T
    fm = fundo_cena(bg, k, fm or fundo_movel(bg))
    if k['c'].get('cenario') and k['c'].get('paralaxe', True):
        # profundidade (27/12/2026): o cenário anda 50% do que a câmera anda; personagens e números, 100%
        vazio = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        camada = visual(lambda TT: vazio.copy(), k, t, T)
        fr = camera(fm(T), k, t, T, fator=0.5)
        fr = fr.convert('RGBA'); fr.alpha_composite(camera(camada, k, t, T, rgba=True))
    else:
        fr = camera(visual(fm, k, t, T), k, t, T)
    fr = luz(fr, k['c'].get('luz'), T).convert('RGBA')
    if legenda_on: legenda(fr, k, t)
    fr = fr.convert('RGB')
    if ACAB.get('grao', 0.10): fr = grao(fr, T)
    return fr


ACAB = {}
_grao = []
def grao(fr, T):
    """Acabamento de cinema (27/12/2026): granulado fino animado, tira o aspecto de slide chapado.
    Ajuste no roteiro com "acabamento": {"grao": 0.10} (0 desliga)."""
    import numpy as np
    if not _grao:
        rng = np.random.default_rng(7)
        for _ in range(6):
            g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
            _grao.append(np.asarray(Image.fromarray(np.clip(128 + g * 30, 0, 255).astype(np.uint8)).resize((W, H))).astype(np.int16) - 128)
    k = ACAB.get('grao', 0.10); g = (_grao[int(T * FPS) % len(_grao)] * k).astype(np.int16)
    a = np.asarray(fr).astype(np.int16) + g[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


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


CORT_N = 10      # quadros da transição "cortina" (0,33 s)
_xy = []
def cortina(ant, cur, q):
    """Transição da marca (27/12/2026), quando o cenário muda: uma faixa diagonal azul-marinho com borda dourada
    varre a tela e revela a cena nova. Na cena: "transicao": "auto" (padrão) | "cortina" (sempre) | "corte" (nunca)."""
    import numpy as np
    if not _xy:
        yy, xx = np.mgrid[0:H, 0:W]; _xy.append((xx + (yy - H / 2) * 0.35).astype(np.float32))
    d = _xy[0]; e = -500 + (W + 1100) * (1 - (1 - q) ** 2.2)
    out = np.where((d < e)[..., None], cur, ant)
    out = np.where(((d >= e) & (d < e + 140))[..., None], np.array(NAVY, np.uint8), out)
    out = np.where(((d >= e + 140) & (d < e + 158))[..., None], np.array(GOLD_L, np.uint8), out)
    return out.astype(np.uint8)


def render(rot_path, out, check=False):
    rot = json.load(open(rot_path, encoding='utf-8')); pasta = os.path.dirname(os.path.abspath(rot_path))
    lg = rot.get('legenda') or {}
    ACAB.clear(); ACAB.update(rot.get('acabamento') or {})
    LEG.update({'palavras': lg.get('palavras', 3), 'estilo': lg.get('estilo', 'blocos'), 'y': lg.get('y', CAP_Y)})
    cenas, voz = preparar(rot, pasta); montar(cenas); bg = fundo()
    prev = None
    for k in cenas:
        if prev is not None: k['cam_prev'] = prev
        prev = cam_cena(k['c'])
        k['tremores'] = [o.t0 + 0.08 for o in k['els'] if o.novo and (o.e.get('impacto') or
                         (o.e.get('tipo') == 'selo' and (o.e.get('cor', 'vermelho') == 'vermelho')))]
        k['tremores'] += [o.t0 + o.t_trava for o in k['els'] if isinstance(o, Botao) and hasattr(o, 't_trava')]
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
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24',
                          '-pix_fmt', 'yuv420p', mudo], stdin=subprocess.PIPE)
    falas, T = [], 0.0
    import numpy as np
    ultimo = None; cen_ant = '-'
    for k in cenas:
        if k['mp3']: falas.append((T, k['mp3']))
        n = int(round(k['dur'] * FPS))
        c = k['c']; cen = c.get('cenario')
        tr = c.get('transicao', 'auto')
        cort = ultimo is not None and (tr == 'cortina' or (tr == 'auto' and cen != cen_ant and
                                                           c.get('corte', 'soco') not in ('lateral', 'zoom')))
        for f in range(n):
            a = np.asarray(quadro(bg, k, f / FPS, T=T + f / FPS, fm=fm))
            if cort and f < CORT_N: a = cortina(ultimo, a, (f + 1) / CORT_N)
            p.stdin.write(a.tobytes())
            if f == n - 1: ultimo = a
        cen_ant = cen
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
            elif tp in ('etiqueta', 'titulo'): ev.append((t0 + 0.05, 'pop'))
            elif tp == 'cartao': ev.append((t0, 'whoosh'))
            elif tp == 'calculadora': ev += [(t0, 'swipe'), (t0 + getattr(o, 't_res', 1.0), 'coin')]
            elif tp == 'contador': ev += [(t0, 'tick'), (t0 + getattr(o, 'dur', 1.4), 'coin')]
            elif tp == 'botao':
                ev.append((t0 + 0.05, 'pop'))
                if hasattr(o, 't_trava'): ev.append((t0 + o.t_trava, 'hit'))
        for o in k.get('els', []):     # item novo na lista fixa do topo (mesmo id)
            if isinstance(o, Topo) and len(o.e.get('itens', [])) > getattr(o, 'novos_de', 0):
                ev += [(T + ti, 'tick') for ti in (getattr(o, 't_itens', None) or [getattr(o, 't_novo', 0)])]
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
