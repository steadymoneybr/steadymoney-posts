"""Efeitos sonoros sintetizados (sem arquivos de terceiros, sem direitos autorais) para os vídeos da Steady Money.

eventos = [(tempo_s, tipo)], tipo em: whoosh, pop, tick, coin, hit, swipe.
gerar(eventos, total_s, caminho_wav) escreve uma faixa mono 44,1 kHz com os efeitos nos tempos certos.
Volume pensado para ficar por baixo da narração (a mixagem final ainda aplica volume)."""
import math, random, wave
import numpy as np

SR = 44100


def _env(n, ataque, queda):
    t = np.arange(n) / SR
    a = np.clip(t / max(ataque, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(0, t - ataque) / max(queda, 1e-4))


def _lowpass(x, k):
    k = max(1, int(k)); c = np.cumsum(np.insert(x, 0, 0.0))
    y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(len(x) - len(y))])


def whoosh(dur=0.38, alto=0.55):
    n = int(SR * dur); rng = np.random.default_rng(7)
    ruido = rng.standard_normal(n)
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t) ** 1.6
    lo = _lowpass(ruido, 18); hi = ruido - _lowpass(ruido, 4)
    mix = lo * (1 - t) + hi * 0.35 * t          # varredura: grave → agudo
    return alto * env * mix / (np.abs(mix).max() + 1e-9)


def swipe(dur=0.24, alto=0.45):
    return whoosh(dur, alto)


def pop(alto=0.6):
    n = int(SR * 0.09); t = np.arange(n) / SR
    f = 620 * np.exp(-t * 18) + 260
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return alto * s * _env(n, 0.003, 0.035)


def tick(alto=0.45):
    n = int(SR * 0.045); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 1450 * t) + 0.4 * np.sin(2 * np.pi * 2900 * t)
    return alto * s * _env(n, 0.001, 0.012) / 1.4


def coin(alto=0.42):
    n = int(SR * 0.42); t = np.arange(n) / SR
    s = np.zeros(n)
    for atraso, fr in ((0.0, 1975.5), (0.07, 2637.0)):
        m = t >= atraso; tt = t[m] - atraso
        s[m] += (np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * fr * 2.01 * tt)) * np.exp(-tt / 0.12)
    return alto * s / (np.abs(s).max() + 1e-9)


def hit(alto=0.75):
    n = int(SR * 0.5); t = np.arange(n) / SR
    f = 95 * np.exp(-t * 6) + 45
    corpo = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16)
    rng = np.random.default_rng(3)
    estalo = _lowpass(rng.standard_normal(n), 3) * np.exp(-t / 0.02)
    s = corpo + 0.35 * estalo
    return alto * s / (np.abs(s).max() + 1e-9)


SONS = {'whoosh': whoosh, 'swipe': swipe, 'pop': pop, 'tick': tick, 'coin': coin, 'hit': hit}


def gerar(eventos, total, caminho):
    n = int(SR * (total + 1)); faixa = np.zeros(n)
    ultimo = -9.0
    for t0, tipo in sorted(eventos):
        if tipo not in SONS or t0 < 0 or t0 > total: continue
        if t0 - ultimo < 0.11 and tipo in ('pop', 'tick'): continue   # não amontoar
        s = SONS[tipo](); i = int(t0 * SR); j = min(n, i + len(s))
        faixa[i:j] += s[:j - i]; ultimo = t0
    faixa = np.clip(faixa, -1, 1)
    with wave.open(caminho, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((faixa[:int(SR * total)] * 32000).astype(np.int16).tobytes())
    return caminho
