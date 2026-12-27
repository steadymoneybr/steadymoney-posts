"""Steady ARTICULADO (teste de 13/12/2026): a cabeça vem das artes do Gemini (assets/steady/P*.png) e o corpo
(camiseta, bermuda, braços, pernas, luvas e pés) é desenhado aqui, com articulações. Assim ele anda, acena,
aponta, comemora, pensa e dá de ombros com movimento contínuo.

Uso no código:
    rig = Rig()                       # carrega as cabeças
    img, (ax, ay) = rig.quadro('acenar', t, cabeca='feliz', altura=560)
    # img = RGBA do boneco; (ax, ay) = ponto entre os pés dentro da imagem (para posicionar no chão)
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

NAVY = (27, 42, 65, 255); NAVY_D = (18, 29, 46, 255); CINZA = (138, 143, 150, 255); CINZA_D = (112, 117, 124, 255)
PRETO = (20, 20, 22, 255); BRANCO = (255, 255, 255, 255)

# cabeças recortadas das poses já aprovadas
CABECAS = {'feliz': 'P01', 'triste': 'P20', 'neutro': 'P12', 'piscada': 'P10', 'bravo': 'P31', 'duvida': 'P13',
           'sorriso': 'P16'}

# medidas do boneco numa altura de referência de 870 px (as artes têm ~870 px)
NECK_Y = 376              # onde a camiseta começa (a cabeça recortada termina aqui)
SHO_Y, SHO_X = 412, 70    # articulação dos ombros
HIP_Y, HIP_X = 730, 40    # quadril (saída das pernas) — HIP_Y - 30 = barra da bermuda
UPPER, FORE = 120, 118    # braço e antebraço
THIGH, SHIN = 64, 64      # coxa e canela (pernas saem da bermuda em y=700 e vão até ~830)
LW = 8                    # espessura das linhas


def _head(p):
    import steady as st, cv2
    im = st.cut(p + '.png'); a = np.asarray(im)
    navy = (abs(a[:, :, 0].astype(int) - 27) < 25) & (abs(a[:, :, 1].astype(int) - 42) < 25) & \
           (abs(a[:, :, 2].astype(int) - 65) < 30) & (a[:, :, 3] > 200)
    top = np.where(navy.sum(1) > 20)[0][0]
    m = (a[:top, :, 3] > 40).astype(np.uint8)
    n, lab, stt, _ = cv2.connectedComponentsWithStats(m, 8)
    big = 1 + int(np.argmax(stt[1:, 4])); x, y, w, h, _ = stt[big]; keep = np.zeros_like(m)
    for i in range(1, n):
        xi, yi, wi, hi, ar = stt[i]; cx = xi + wi / 2
        if i == big or (x - 10 <= cx <= x + w + 10 and yi + hi <= y + h * 0.35 and ar < stt[big][4] * 0.2):
            keep[lab == i] = 1
    sub = a[:top].copy(); sub[..., 3] = sub[..., 3] * keep
    out = Image.fromarray(sub); bb = out.getbbox(); out = out.crop(bb)
    k = 870 / im.height
    out = out.resize((int(out.width * k), int(out.height * k)), Image.LANCZOS)
    cx = (x + w / 2 - bb[0]) * k          # centro do círculo da cabeça dentro do recorte
    return out, cx, w * k


def lerp(a, b, u): return a + (b - a) * u
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


BASE = dict(x=0.0, bob=0.0, lean=0.0, tilt=0.0, sho=0.0,
            aL=12.0, eL=8.0, aR=12.0, eR=8.0,       # braço: ângulo do ombro (0 = para baixo, 90 = horizontal p/ fora,
            lL=4.0, kL=0.0, lR=4.0, kR=0.0)         # 180 = para cima); e = dobra do cotovelo; l/k = perna e "levantar pé"


def pose(acao, t, alvo=None):
    p = dict(BASE); s = math.sin
    resp = s(2 * math.pi * t / 2.2)
    p['bob'] = 3 * resp; p['aL'] += 2 * resp; p['aR'] += 2 * resp
    if acao == 'andar':
        c = 2 * math.pi * t / 0.62; w = s(c)
        p.update(bob=-10 * abs(s(c)), lean=3 * w, tilt=-2 * w,
                 kL=0.6 * max(0.0, w), kR=0.6 * max(0.0, -w), lL=4 + 6 * max(0, w), lR=4 + 6 * max(0, -w),
                 aL=14 + 14 * max(0, -w), eL=10 + 18 * max(0, -w), aR=14 + 14 * max(0, w), eR=10 + 18 * max(0, w))
    elif acao == 'acenar':
        p.update(aR=128, eR=30 + 30 * s(2 * math.pi * t / 0.5), tilt=-5 + 2 * s(2 * math.pi * t / 1.0), aL=14)
    elif acao == 'apontar':
        lado = alvo or 'direita'
        ang, dob = 100 + 4 * s(2 * math.pi * t / 0.9), 4
        if lado == 'direita': p.update(aR=ang, eR=dob, lean=-4, tilt=-6)
        else: p.update(aL=ang, eL=dob, lean=4, tilt=6)
    elif acao == 'comemorar':
        j = abs(s(2 * math.pi * t / 0.7))
        p.update(aL=132 + 10 * j, eL=8, aR=132 + 10 * j, eR=8, bob=-38 * j, kL=0.35 * j, kR=0.35 * j, lL=10, lR=10)
    elif acao == 'pensar':
        p.update(aR=-14, eR=194, tilt=8 + 2 * s(2 * math.pi * t / 1.6))
    elif acao == 'ombros':
        q = 0.5 + 0.5 * s(2 * math.pi * t / 1.2)
        p.update(aL=48, eL=80 + 10 * q, aR=48, eR=80 + 10 * q, sho=-16 * q, tilt=6 * s(2 * math.pi * t / 2.4))
    return p


def mistura(p1, p2, u): return {k: lerp(p1[k], p2[k], u) for k in p1}


class Rig:
    def __init__(s):
        raw = {n: _head(p) for n, p in CABECAS.items()}
        ref = raw['feliz'][2]; s.cab = {}
        for n, (im, cx, w) in raw.items():     # todas as cabeças com o mesmo tamanho da 'feliz'
            k = ref / w
            s.cab[n] = (im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS), cx * k)

    def desenhar(s, p, cabeca='feliz', altura=560, olha=1):
        """Desenha o boneco na escala de 870 px (2x supersample) e reduz para `altura`."""
        S = 2; Wc, Hc = 1100 * S, 1300 * S
        im = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        ox, oy = Wc / 2, 280 * S + p['bob'] * S     # origem: topo da cabeça em y=0 da escala de 870
        lean = math.radians(p['lean'])
        def P(x, y):   # rotaciona o corpo (inclinação) em torno do quadril
            dx, dy = x, y - HIP_Y
            return (ox + (dx * math.cos(lean) - dy * math.sin(lean)) * S, oy + (HIP_Y + dx * math.sin(lean) + dy * math.cos(lean)) * S)
        def line(a, b, w=LW, c=PRETO):
            d.line([a, b], fill=c, width=int(w * S)); r = w * S / 2
            for q in (a, b): d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=c)

        # pernas (atrás da bermuda)
        for side, ang, k in ((-1, p['lL'], p['kL']), (1, p['lR'], p['kR'])):
            hip = P(side * HIP_X, HIP_Y - 30)
            a = math.radians(ang); tl = THIGH * (1 - 0.45 * k); sl = SHIN * (1 - 0.45 * k)
            knee = (hip[0] + side * math.sin(a) * tl * S, hip[1] + math.cos(a) * tl * S)
            foot = (knee[0] + side * math.sin(a * 0.5) * sl * S, knee[1] + math.cos(a * 0.5) * sl * S)
            line(hip, knee); line(knee, foot)
            fx, fy = foot[0] + side * 14 * S, foot[1] + 2 * S
            d.ellipse((fx - 34 * S, fy - 13 * S, fx + 34 * S, fy + 13 * S), fill=PRETO)
        # bermuda
        sh = [P(-64, 592), P(64, 592), P(66, 704), P(8, 708), P(0, 650), P(-8, 708), P(-66, 704)]
        d.polygon(sh, fill=CINZA, outline=PRETO); d.line(sh + [sh[0]], fill=PRETO, width=3 * S)
        # camiseta (tronco)
        sy = SHO_Y + p['sho'] * 0.3
        tr = [P(-62, 470), P(-SHO_X - 6, sy - 10), P(-34, NECK_Y), P(34, NECK_Y), P(SHO_X + 6, sy - 10), P(62, 470), P(64, 604), P(-64, 604)]
        d.polygon(tr, fill=NAVY); d.line(tr + [tr[0]], fill=PRETO, width=3 * S)
        # pescoço
        # braços (manga + braço + antebraço + luva)
        def braco(side, a1, e):
            sho = P(side * SHO_X, sy + p['sho'])
            A = math.radians(a1 + p['lean'] * side * -1)
            elb = (sho[0] + side * math.sin(A) * UPPER * S, sho[1] + math.cos(A) * UPPER * S)
            B = A + math.radians(e)
            wri = (elb[0] + side * math.sin(B) * FORE * S, elb[1] + math.cos(B) * FORE * S)
            line(sho, elb); line(elb, wri)
            # manga curta: retângulo arredondado no começo do braço
            mx, my = sho[0] + side * math.sin(A) * 22 * S, sho[1] + math.cos(A) * 22 * S
            ux, uy = side * math.sin(A), math.cos(A); vx, vy = -uy, ux
            hw, hl = 30 * S, 40 * S
            quad = [(mx + vx * hw - ux * hl, my + vy * hw - uy * hl), (mx - vx * hw - ux * hl, my - vy * hw - uy * hl),
                    (mx - vx * hw + ux * hl, my - vy * hw + uy * hl), (mx + vx * hw + ux * hl, my + vy * hw + uy * hl)]
            d.polygon(quad, fill=NAVY); d.line(quad + [quad[0]], fill=PRETO, width=3 * S)
            r = 30 * S; hx, hy = wri[0] + side * math.sin(B) * 14 * S, wri[1] + math.cos(B) * 14 * S
            d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=BRANCO, outline=PRETO, width=4 * S)
            tx, ty = hx + side * math.sin(B - side * 1.1) * 26 * S, hy + math.cos(B - side * 1.1) * 26 * S
            d.ellipse((tx - 10 * S, ty - 10 * S, tx + 10 * S, ty + 10 * S), fill=BRANCO, outline=PRETO, width=3 * S)
        altos = []
        for side, a1, e in ((-1, p['aL'], p['eL']), (1, p['aR'], p['eR'])):
            if a1 > 100 or e > 150: altos.append((side, a1, e))   # mão no rosto ou acima da cabeça: desenha por cima
            else: braco(side, a1, e)
        # cabeça
        hd, hcx = s.cab.get(cabeca, s.cab['feliz'])
        hd2 = hd.resize((hd.width * S, hd.height * S), Image.BICUBIC)
        if olha < 0: hd2 = hd2.transpose(Image.FLIP_LEFT_RIGHT); hcx = hd.width - hcx
        # pivô no queixo: gira a cabeça em torno do ponto de encaixe com a camiseta
        piv = P(0, NECK_Y + 6); ang = -p['tilt'] - p['lean']
        big = Image.new('RGBA', (hd2.width * 3, hd2.height * 3), (0, 0, 0, 0))
        px, py = int(hd2.width * 1.5 - hcx * S), int(hd2.height * 2 - hd2.height)
        big.alpha_composite(hd2, (px, py))
        big = big.rotate(ang, center=(hd2.width * 1.5, hd2.height * 2), resample=Image.BICUBIC)
        im.alpha_composite(big, (int(piv[0] - hd2.width * 1.5), int(piv[1] - hd2.height * 2)))
        for args in altos: braco(*args)
        # pé no chão: base em 870 da escala
        foot_y = oy + 860 * S - p['bob'] * S     # chão fixo (o bob sobe o corpo)
        bb = im.getbbox(); im = im.crop((0, 0, Wc, Hc))
        k = altura / (870 * S)
        out = im.resize((int(Wc * k), int(Hc * k)), Image.LANCZOS)
        return out, (Wc * k / 2, (280 + HIP_Y - 30 + THIGH + SHIN + 4) * S * k)

    def quadro(s, acao, t, cabeca='feliz', altura=560, alvo=None, anterior=None, t_troca=None, olha=1):
        p = pose(acao, t, alvo)
        if anterior and t_troca is not None and t - t_troca < 0.25:
            p = mistura(pose(anterior, t, alvo), p, ease((t - t_troca) / 0.25))
        return s.desenhar(p, cabeca, altura, olha)
