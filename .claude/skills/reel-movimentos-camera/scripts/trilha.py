"""python trilha.py PASTA  ->  PASTA/trilha.wav, composta a partir de roteiro.json (feito por renderizar.cjs)."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

P = Path(sys.argv[1]); J = json.loads((P / "roteiro.json").read_text(encoding="utf-8"))
R, T, B = 48000, float(J["dur"]), 60 / J["bpm"]
N = int(R * T); rg = np.random.default_rng(7)
V, F = J["virada"], J["fim"]  # onde o ritmo entra e onde comeca a chamada final


def f(x, c, k="low"): return sosfilt(butter(2, c, k, fs=R, output="sos"), x)
def tt(d): return np.arange(max(1, int(d * R))) / R
def nota(n): return 440 * 2 ** ((n - 69) / 12)
def ruido(n): return rg.normal(size=n)


def add(b, t, x, g=1.0, pan=0.0):
    i = int(t * R)
    if i < 0: x, i = x[-i:], 0
    x = x[:max(0, N - i)]
    b[0, i:i + len(x)] += x * g * min(1, 1 - pan); b[1, i:i + len(x)] += x * g * min(1, 1 + pan)


def bumbo():
    t = tt(.38); return np.sin(2 * np.pi * (46 * t + 3.5 * (1 - np.exp(-t / .032)))) * np.exp(-t / .13)
def palma():
    t = tt(.25); return f(ruido(len(t)), [900, 6000], "band") * np.exp(-t / .06) * .8
def chimbal():
    t = tt(.12); return f(ruido(len(t)), 8000, "high") * np.exp(-t / .03)
def serra(fr, d, c):
    t = tt(d); return f(sum(2 * ((fr * (1 + k * .004) * t + rg.random()) % 1) - 1 for k in (-1, 0, 1)) / 3, c)
def corda(fr):
    t = tt(.5); return (np.sin(2 * np.pi * fr * t) + .4 * np.sin(4 * np.pi * fr * t) * np.exp(-t / .07)) * np.exp(-t / .16) * np.minimum(1, t / .002)
def sopro(d):
    t = tt(d); k = t / d; n = ruido(len(t)); return (f(n, [300, 1200], "band") * (1 - k) + f(n, [1500, 7000], "band") * k) * k ** 2.2
def impacto():
    t = tt(1.2); return np.sin(2 * np.pi * (36 * t + 6.3 * (1 - np.exp(-t / .09)))) * np.exp(-t / .38)
def sino(fr):
    t = tt(1.4); return np.sin(2 * np.pi * fr * t + 1.6 * np.exp(-t / .3) * np.sin(2 * np.pi * fr * 2.76 * t)) * np.exp(-t / .4)


bat, mus, eco, duck = np.zeros((2, N)), np.zeros((2, N)), np.zeros((2, N)), np.ones(N)
AC = [(41, (60, 65, 69, 72)), (43, (62, 67, 71, 74)), (45, (60, 64, 69, 76)), (36, (60, 64, 67, 72))]
# gancho: tensao baixa ate a virada
if V > .5:
    t = tt(V); add(mus, 0, (serra(55, V, 260) + .5 * serra(58.3, V, 200)) * np.minimum(1, (V - t) / .1), .3)
    for x in np.arange(0, V - .1, 2 * B): add(bat, x, bumbo(), .55)
    add(bat, V - .7, sopro(.7), .5)
# ritmo
for i, x in enumerate(np.arange(V, F - .01, B)):
    add(bat, x, bumbo(), .95); a = int(x * R); e = 1 - .55 * np.exp(-tt(.4) / .1); m = min(len(e), N - a); duck[a:a + m] = np.minimum(duck[a:a + m], e[:m])
    if i % 2: add(bat, x, palma(), .42)
    add(bat, x + B / 2, chimbal(), .22, .15); add(bat, x + B / 4, chimbal(), .1, -.2)
for i, s in enumerate(np.arange(V, T - .05, 4 * B)):
    baixo, ac = AC[i % 4]; L = min(4 * B, T - s); t = tt(L)
    for j, n in enumerate(ac): add(mus, s, serra(nota(n), L, 1900) * np.minimum(1, np.minimum(t / .02, (L - t) / .04)), .065, (-1) ** j * .45)
    for q in range(int(L / (B / 2))):
        x = s + q * B / 2
        if q % 2 or x >= F: d = tt(B / 2 * .9); add(mus, x, np.tanh(1.6 * np.sin(2 * np.pi * nota(baixo) * d)) * np.minimum(1, np.minimum(d / .004, (d[-1] - d) / .02)), .32)
        add(eco, x, corda(nota(ac[(0, 2, 1, 3, 2, 1, 3, 2)[q % 8]] + 12)), .2, (-1) ** q * .35)
# cortes e acentos do roteiro
for c in J["cortes"]: add(bat, c - .42, sopro(.42), .4); add(bat, c, impacto(), .35)
for i, a in enumerate(J["acentos"]): add(bat, a - .25, sopro(.25), .25); add(eco, a, sino(nota((84, 88, 91)[i % 3])), .2)
add(eco, F + 1, sino(nota(84)), .22); add(eco, F + 1.09, sino(nota(91)), .2)
sala = np.exp(-tt(1.5) / .33)
molhado = np.stack([f(fftconvolve(eco[c] + .12 * mus[c], ruido(len(sala)) * sala)[:N], 250, "high") for c in (0, 1)]) * .035
mix = np.tanh(np.stack([f(c, 28, "high") for c in bat + (mus + eco + molhado) * duck]) * .95)
z = min(N, int(1.5 * R)); mix[:, -z:] *= np.linspace(1, 0, z)
wavfile.write(P / "trilha.wav", R, (mix.T / max(1e-9, np.abs(mix).max()) * .92 * 32767).astype(np.int16))
print(f"trilha.wav: {T:.1f}s, {J['bpm']} bpm, ritmo de {V:.1f}s a {F:.1f}s")
