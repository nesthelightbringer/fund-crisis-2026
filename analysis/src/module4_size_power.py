"""Modül 4: PSY testinin yapay veride boyutu ve gücü. Gerçek hisse verisi okumaz.

"Warp-speed" bootstrap (Giacomini, Politis, White 2013): her yapay seri için tek bootstrap yolu üretilir, kritik değer
havuzlanmış dağılımdan alınır. Yalnız boyut/güç ölçümü içindir; gerçek testte her seriye ayrı bootstrap yapılır.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from module4_psy import bootstrap, bsadf, donemler, r0_pencere, sureli_sup

TOHUM, EN_KISA = 20260901, 10
SEMA = {"zaman": ("yok", "zaman"), "ps2020": ("yok", "ps"), "kati": ("tahmin", "zaman"), "ps2020_kati": ("tahmin", "ps")}


def getiri(rng, N, T, sigma=0.045, tur="garch", sd=5):
    """Ortalaması sıfır günlük log getiri."""
    e = rng.standard_t(sd, (N, T)) / np.sqrt(sd / (sd - 2)) if tur != "normal" else rng.standard_normal((N, T))
    if tur == "garch":
        h, r = np.full(N, 1.0), np.empty((N, T))
        for t in range(T):
            r[:, t] = np.sqrt(h) * e[:, t]
            h = 0.05 + 0.10 * r[:, t] ** 2 + 0.85 * h
        e = r
    if tur == "kayma":                                  # son üçte birde oynaklık iki katı
        e[:, 2 * T // 3:] *= 2
    return sigma * e


def fiyat(r, limit=True):
    """Log fiyat. limit: ±%10 günlük sınır; gerçekleşmeyen kısım sonraki güne taşar."""
    m = np.cumsum(r, 1)
    if not limit:
        return m
    p, o = np.empty_like(m), np.zeros(len(m))
    for t in range(m.shape[1]):
        o = o + np.clip(m[:, t] - o, np.log(0.9), np.log(1.1))
        p[:, t] = o
    return p


def limit_payi(y):
    return float((np.abs(np.expm1(np.diff(y, axis=1))) > 0.0945).mean())


def limitli_h0(T, pay, B, rng):
    """B kapısının sıfır hipotezi: sürüklenmesiz GARCH-t gizli fiyat + ±%10 limit; σ, limit günü payı `pay` olacak şekilde ayarlanır."""
    izg = np.arange(0.01, 0.1501, 0.005)
    ort = [limit_payi(fiyat(getiri(np.random.default_rng([TOHUM, i]), 200, T, s))) for i, s in enumerate(izg)]
    return fiyat(getiri(rng, B, T, float(np.interp(pay, np.maximum.accumulate(ort), izg))))


def donem(T, G, L, sekil):
    """Toplam log kazanç ln(G), L gün, sonra plato. konveks: log fiyat da üstel; dogru: sabit hız."""
    d, b = np.zeros(T), T // 3
    w = np.exp(3 * np.arange(L) / L) if sekil == "konveks" else np.ones(L)
    d[b:b + L] = np.log(G) * w / w.sum()
    return d, b


def olc(y, w0, rng, k, semalar, bas=None, gun=EN_KISA):
    F, ilk = bsadf(y, w0, k, True)
    o = {}
    for ad in semalar:
        Fb = bsadf(bootstrap(y, 1, rng, k, *SEMA[ad]), w0, k)
        kd1, kd10 = (np.quantile(sureli_sup(Fb, g), 0.95) for g in (1, gun))
        o[ad] = dict(gsadf=(sureli_sup(F, 1) > kd1).mean(), sureli=(sureli_sup(F, gun) > kd10).mean(), kd1=kd1, kd10=kd10)
        if bas is not None:                             # ilk dönemin gerçek başlangıca gecikmesi (gün)
            g = [(d[0][0] - bas, i[d[0][0]] - bas) for f, i in zip(F, ilk) if (d := donemler(f, kd10, gun))]
            o[ad]["gecikme"], o[ad]["pencere_basi"] = np.percentile(g, [25, 50, 75], axis=0).T.tolist() if g else (None, None)
    return o


def seri_bazli(y, w0, rng, k, semalar, gun, B):
    """Her yapay seriye kendi bootstrap'ı: gerçek testteki yöntem. Yavaştır, seçilmiş senaryolarda kullanılır."""
    p = {(s, g): [] for s in semalar for g in (1, gun)}
    F = bsadf(y, w0, k)
    for i in range(len(y)):
        for s in semalar:
            Fb = bsadf(bootstrap(y[i:i + 1], B, rng, k, *SEMA[s]), w0, k)
            for g in (1, gun):
                p[s, g].append((1 + (sureli_sup(Fb, g) >= sureli_sup(F[i:i + 1], g)).sum()) / (B + 1))
    return {s: dict(gsadf=np.mean(np.array(p[s, 1]) <= 0.05), sureli=np.mean(np.array(p[s, gun]) <= 0.05)) for s in semalar}


def senaryolar(bolum):
    if bolum == "boyut":
        for ad, tur, lim, mu in (("normal", "normal", False, 0), ("garch_t", "garch", False, 0),
                                 ("oynaklik_kaymasi", "kayma", False, 0), ("limit_garch", "garch", True, 0),
                                 ("limit_kayma", "kayma", True, 0), ("limit_garch_surukl_0.001", "garch", True, 0.001)):
            yield ad, tur, lim, mu, None
    else:
        for mu in (0.005, 0.01):
            yield f"sabit_suruklenme_{mu}", "garch", True, mu, None
        for sekil in ("konveks", "dogru"):
            for G, L in ((2, 60), (4, 60), (4, 120), (10, 120), (10, 240), (40, 240)):
                yield f"{sekil}_x{G}_{L}g", "garch", True, (G, L, sekil), 1


def limit_kapisi(T, N, rng):
    """B kapısının boyutu ve gücü. Eşik, aynı limit payına ayarlı bağımsız H0 serilerinden."""
    w0, O = r0_pencere(T), []
    sup = lambda y: sureli_sup(bsadf(y, w0, 1), EN_KISA)
    H = {q: np.quantile(sup(limitli_h0(T, q, N, rng)), 0.95) for q in (0.05, 0.10, 0.15, 0.20)}
    L = lambda *a: donem(T, *a)[0]
    for ad, sigma, tur, d in (("garch", 0.07, "garch", 0), ("oynaklik_kaymasi", 0.05, "kayma", 0), ("normal", 0.065, "normal", 0),
                              ("garch_surukl_0.001", 0.07, "garch", 0.001), ("sabit_suruklenme_0.01", 0.07, "garch", 0.01),
                              *((f"{s}_x{G}_{g}g", 0.07, "garch", L(G, g, s)) for s in ("konveks", "dogru") for G, g in ((4, 60), (10, 120), (10, 240), (40, 240)))):
        y = fiyat(getiri(rng, N // 2, T, sigma, tur) + d)
        q = limit_payi(y)
        O.append(dict(ad=ad, limit_gunu=round(q, 3), red=round(float((sup(y) > np.interp(q, list(H), list(H.values()))).mean()), 3)))
        print(O[-1], flush=True)
    return dict(T=T, N=N, esik={str(q): round(float(v), 3) for q, v in H.items()}, sonuc=O)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bolum", choices=["boyut", "guc", "limit"])
    ap.add_argument("--T", type=int, default=385)
    ap.add_argument("--N", type=int, default=1000)
    ap.add_argument("--k", type=int, nargs="+", default=[1])
    ap.add_argument("--sema", nargs="+", default=["zaman", "kati"])
    ap.add_argument("--sec", type=int, nargs=2, default=[0, 99], help="senaryo aralığı (kısa parçalar için)")
    ap.add_argument("--sigma", type=float, default=0.045)
    ap.add_argument("--haftalik", action="store_true", help="5 günde bir gözlem, süre kuralı 2 hafta")
    ap.add_argument("--seri", type=int, default=0, metavar="B", help="warp-speed yerine seri başına B bootstrap")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.bolum == "limit":
        a.out.write_text(json.dumps(limit_kapisi(a.T, a.N, np.random.default_rng([TOHUM, 99])), indent=1), encoding="utf-8")
        return
    w0, S, t0 = r0_pencere(a.T), [], time.perf_counter()
    for i, (ad, tur, lim, mu, _) in enumerate(senaryolar(a.bolum)):
        if not a.sec[0] <= i < a.sec[1]:
            continue
        rng = np.random.default_rng([TOHUM, a.T, i])
        d, bas = donem(a.T, *mu) if isinstance(mu, tuple) else (mu, None)
        y = fiyat(getiri(rng, a.N, a.T, a.sigma, tur) + d, lim)
        limit = limit_payi(y)
        if a.haftalik:
            y, bas, w0 = y[:, (a.T - 1) % 5::5], None, r0_pencere(len(range((a.T - 1) % 5, a.T, 5)))
        for k in a.k:
            gun = 2 if a.haftalik else EN_KISA
            R = seri_bazli(y, w0, rng, k, a.sema, gun, a.seri) if a.seri else olc(y, w0, rng, k, a.sema, bas, gun)
            for s, v in R.items():
                S.append(dict(ad=ad, limit_gunu=round(float(limit), 3), B=a.seri, T=a.T, haftalik=a.haftalik, N=a.N, sigma=a.sigma, k=k, sema=s, **{q: np.round(z, 3).tolist() if z is not None else None for q, z in v.items()}))
                print(json.dumps(S[-1], ensure_ascii=False), flush=True)
    anahtar = lambda z: (z["ad"], z["T"], z["haftalik"], z["sigma"], z["k"], z["sema"], z["B"])
    eski = json.loads(a.out.read_text(encoding="utf-8"))["sonuc"] if a.out.exists() else []
    S = list(({anahtar(z): z for z in eski} | {anahtar(z): z for z in S}).values())      # parça parça koşulabilir
    a.out.write_text(json.dumps(dict(tohum=TOHUM, sonuc=S), indent=1, ensure_ascii=False), encoding="utf-8")
    print("sure", round(time.perf_counter() - t0), "sn")


if __name__ == "__main__":
    main()
