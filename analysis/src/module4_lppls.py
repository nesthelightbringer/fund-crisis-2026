"""Modül 4, LPPLS "deneme" (Filimonov ve Sornette 2013 doğrusal biçimi). Izgara araması; başlangıç koşulu yoktur.

log p = A + B*(tc-t)^m + (tc-t)^m * [C1*cos(w*ln(tc-t)) + C2*sin(w*ln(tc-t))]
Sabit (tc, m, w) için dört doğrusal katsayı izdüşümle bulunur; taban matrisi seriden bağımsız olduğu için bir kez kurulur.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

PENCERE = tuple(range(60, 241, 20))                     # bitişi sabit, uzunluğu değişen pencereler
TC, M, W = (1, 5, 10, 20, 30, 45, 60), np.arange(0.1, 0.91, 0.1), np.arange(4.0, 15.1, 0.5)


def uyum(Y: np.ndarray, n: int, tc=TC, m=M, w=W) -> list[dict]:
    """Y: (seri, n) log fiyat. Her seri için en iyi ızgara noktası ve nitelik süzgeçleri."""
    g = np.array([(a, b, c) for a in tc for b in m for c in w])
    t = np.arange(n)[None, :]
    d = (n - 1 + g[:, :1] - t).astype(float)
    f = d ** g[:, 1:2]
    X = np.stack([np.ones_like(f), f, f * np.cos(g[:, 2:] * np.log(d)), f * np.sin(g[:, 2:] * np.log(d))], 2)
    Q, R = np.linalg.qr(X)
    Y = np.atleast_2d(Y)
    q = np.einsum("gtk,st->sgk", Q, Y - Y.mean(1, keepdims=True), optimize=True)
    i = (q ** 2).sum(2).argmax(1)
    o = []
    for s, j in enumerate(i):
        A, B, C1, C2 = np.linalg.solve(R[j], q[s, j])
        a, b, c = g[j]
        C = np.hypot(C1, C2)
        sonum, salinim = b * abs(B) / (c * max(C, 1e-300)), c / (2 * np.pi) * np.log((a + n - 1) / a)
        o.append(dict(tc=float(a), m=float(b), w=float(c), B=float(B), sonum=float(sonum), salinim=float(salinim),
                      tc_sinirda=bool(a in (tc[0], tc[-1])),
                      nitelikli=bool(B < 0 and 0.1 <= b <= 0.9 and 6 <= c <= 13 and sonum >= 0.5 and salinim >= 2.5)))
    return o


def yapay_deneme(N=150, T=240, tohum=5):
    """Yapay veride "nitelikli" uyum oranı: süzgeç, gerçekten hızlanan seriyi rassal yürüyüşten ayırıyor mu?"""
    from module4_size_power import fiyat, getiri
    rng = np.random.default_rng(tohum)
    w = np.exp(3 * np.arange(T) / T)
    O = {}
    for ad, d in (("rassal", 0), ("sabit_0.005", 0.005), ("sabit_0.01", 0.01), ("hizlanan_x10", np.log(10) * w / w.sum())):
        y = fiyat(getiri(rng, N, T, 0.07) + d)
        u = [[(o["nitelikli"], o["tc_sinirda"]) for o in uyum(y[:, -n:], n)] for n in PENCERE]
        u = np.array(u)                                 # (pencere, seri, 2)
        O[ad] = dict(nitelikli_pencere_payi=round(u[..., 0].mean(), 3), en_az_bir=round(u[..., 0].any(0).mean(), 3),
                     tc_sinirda=round(u[..., 1].mean(), 3))
    return O


if __name__ == "__main__":
    cikti = yapay_deneme()
    (Path(__file__).parents[1] / "data/processed/module4_lppls_synthetic.json").write_text(json.dumps(cikti, indent=1), encoding="utf-8")
    print(json.dumps(cikti, indent=1))
