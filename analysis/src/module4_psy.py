"""Modül 4 çekirdeği: BSADF/GSADF (Phillips, Shi, Yu 2015) ve wild bootstrap. Yalnız numpy, tek çekirdek.

Regresyon: dy_t = a + b*y_{t-1} + c*dy_{t-1} + e_t   (gecikme 0 veya 1; sağ kuyruk, H1: b > 0)
"""
from __future__ import annotations

import numpy as np


def r0_pencere(T: int) -> int:
    """PSY (2015) kuralı: r0 = 0,01 + 1,8/sqrt(T); gözlem sayısına yukarı yuvarlanır."""
    return int(np.ceil(T * (0.01 + 1.8 / np.sqrt(T))))


def bsadf(y: np.ndarray, w0: int, k: int = 1, pencere: bool = False, trend: bool = False):
    """y: (seri, T). Dönen: (seri, T); ilk w0-1 sütun NaN. w0 = pencere uzunluğu (y gözlemi).

    pencere=True: ek olarak her gün için en büyük istatistiği veren pencerenin ilk gözlemi.
    trend=True: regresyona doğrusal zaman terimi eklenir (sabit sürüklenmeye değişmez).
    """
    y = np.atleast_2d(np.asarray(y, float))
    y = y - y.mean(1, keepdims=True)
    N, T = y.shape
    dy = np.diff(y, axis=1)
    v, x = dy[:, k:], y[:, k:-1]                       # satır j, y'nin j+k+1 gözleminde biter
    J = v.shape[1]
    D = ([np.broadcast_to(np.arange(J) / J - 0.5, v.shape)] if trend else []) + ([dy[:, :-1]] if k else []) + [x, v]
    q = len(D)
    cift = [(i, j) for i in range(q) for j in range(i, q)]
    S = np.zeros((q + len(cift), N, J + 1))
    for i, d in enumerate(D + [D[i] * D[j] for i, j in cift]):
        np.cumsum(d, axis=1, out=S[i, :, 1:])
    tol = [1e-12 * (d * d).mean(1, keepdims=True) + 1e-300 for d in D]   # değişmeyen pencere (kilitli fiyat) koruması
    out, ilk = np.full((N, T), np.nan), np.zeros((N, T), int)
    m0 = w0 - k - 1                                    # en kısa pencerede regresyon satırı
    for e in range(m0, J + 1):
        F = S[:, :, e:e + 1] - S[:, :, :e - m0 + 1]
        n = e - np.arange(e - m0 + 1.0)
        C = {ij: F[q + r] - F[ij[0]] * F[ij[1]] / n for r, ij in enumerate(cift)}
        for p in range(q - 2):                         # trend ve gecikmeyi x ile v'den arındır (Frisch-Waugh)
            ters = np.where(C[p, p] > tol[p], 1 / np.maximum(C[p, p], tol[p]), 0.0)
            for i in range(p + 1, q):
                for j in range(i, q):
                    C[i, j] = C[i, j] - C[p, i] * C[p, j] * ters
        xx, vv, xv = C[q - 2, q - 2], C[q - 1, q - 1], C[q - 2, q - 1]
        gecerli = (xx > tol[-2]) & (vv > tol[-1])
        xx = np.where(gecerli, xx, 1.0)
        rss = np.where(gecerli, np.maximum(vv - xv * xv / xx, tol[-1]), 1.0)
        t = np.where(gecerli, xv * np.sqrt((n - q) / (xx * rss)), -np.inf)
        out[:, e + k] = t.max(1)
        if pencere:
            ilk[:, e + k] = t.argmax(1)
    return (out, ilk) if pencere else out


def sifir_model(y: np.ndarray, k: int = 1):
    """H0 (b = 0) altında kesişim, gecikme katsayısı ve artıklar. y: (seri, T)."""
    dy = np.diff(np.atleast_2d(y), axis=1)
    if not k:
        a = dy.mean(1, keepdims=True)
        return a, np.zeros_like(a), dy - a
    v, z = dy[:, 1:], dy[:, :-1]
    mv, mz = v.mean(1, keepdims=True), z.mean(1, keepdims=True)
    c = ((z - mz) * (v - mv)).sum(1, keepdims=True) / ((z - mz) ** 2).sum(1, keepdims=True)
    c = np.clip(c, -0.95, 0.95)
    a = mv - c * mz
    return a, c, np.concatenate([dy[:, :1] - dy.mean(1, keepdims=True), v - a - c * z], axis=1)


def bootstrap(y: np.ndarray, B: int, rng, k: int = 1, suruklenme: str = "yok", yontem: str = "zaman") -> np.ndarray:
    """Her seri için B bootstrap yolu: (seri*B, T).

    yontem     zaman: e_t kendi gününde kalır, işareti rastgele (Rademacher); oynaklık deseni korunur.
               ps:    Phillips-Shi (2020): e iadeli çekilir, N(0,1) ile çarpılır.
    suruklenme yok: sürüklenmesiz rassal yürüyüş. tahmin: serinin kendi ortalama getirisi eklenir (katı H0).
    """
    a, c, e = sifir_model(y, k)
    N, n = e.shape
    e = np.repeat(e, B, axis=0)
    if yontem == "zaman":
        u = e * rng.choice([-1.0, 1.0], size=e.shape)
    else:
        u = np.take_along_axis(e, rng.integers(0, n, e.shape), 1) * rng.standard_normal(e.shape)
    c = np.repeat(c, B, axis=0)[:, 0]
    d = np.empty_like(u)
    d[:, 0] = u[:, 0]
    for t in range(1, n):
        d[:, t] = c * d[:, t - 1] + u[:, t]
    if suruklenme == "tahmin":
        d += np.repeat(np.diff(np.atleast_2d(y), axis=1).mean(1, keepdims=True), B, axis=0)
    return np.concatenate([np.zeros((N * B, 1)), np.cumsum(d, axis=1)], axis=1)


def sureli_sup(F: np.ndarray, gun: int = 10) -> np.ndarray:
    """max_t min(F_{t-gun+1..t}): BSADF'nin en az `gun` gün üst üste aştığı en yüksek düzey. gun=1: GSADF."""
    F = np.where(np.isnan(F), -np.inf, F)
    m = F
    for j in range(1, gun):
        m = np.minimum(m[:, 1:], F[:, :-j])
    return m.max(1)


def donemler(f: np.ndarray, esik: float, gun: int = 10) -> list[tuple[int, int]]:
    """Tek serinin eşiği en az `gun` gün üst üste aştığı [ilk, son] aralıkları."""
    m = np.r_[False, np.nan_to_num(f, nan=-np.inf) > esik, False].astype(int)
    bas, son = np.flatnonzero(np.diff(m) == 1), np.flatnonzero(np.diff(m) == -1) - 1
    return [(int(b), int(s)) for b, s in zip(bas, son) if s - b + 1 >= gun]
