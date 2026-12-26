"""Modül 4, Aşama 2: PSY kapıları (A, B, C), kontrol oranları ve duyarlılıklar. Tasarım: MODULE4.md, K1-K13.

Aşamalar sırayla: kontrol_a, limit, kontrol_c, hedef, duyarlilik. Her birim ara klasöre yazılır; yarıda kesilen koşu kaldığı yerden sürer.
Rastgele sayılar birimin adından türetilir: sonuç, işlemci sayısından ve sıradan bağımsızdır.
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse
import json
import zlib
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

from module4_data_audit import BAS, HEDEF, KIYAS, SON, oku, pencere_basi, tam
from module4_psy import bootstrap, bsadf, donemler, r0_pencere, sureli_sup
from module4_size_power import EN_KISA, SEMA, TOHUM, limit_payi, limitli_h0

B_HEDEF, B_KONTROL, PARCA = 1999, 499, 100
IZGARA = (0.0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.125, 0.15, 0.175, 0.20, 0.25)
CIKTI = Path(__file__).parents[1] / "data/processed"


def uretec(*ad, tohum=TOHUM):
    return np.random.default_rng([tohum, zlib.crc32("|".join(map(str, ad)).encode())])


def ozet_dagilim(yollar_uret, B, w0, k, gunler):
    """B yolun S istatistikleri: {gun: dizi}. Bellek için parça parça."""
    o = {g: [] for g in gunler}
    kalan = B
    while kalan:
        n = min(PARCA, kalan)
        F = bsadf(yollar_uret(n), w0, k)
        for g in gunler:
            o[g].append(sureli_sup(F, g))
        kalan -= n
    return {g: np.concatenate(v) for g, v in o.items()}


def p_degeri(S, yildiz):
    return float((1 + (yildiz >= S).sum()) / (len(yildiz) + 1))


# ---------- seriler ----------

def tablo(panel):
    d, _ = oku(panel)
    return {k: x.set_index("tarih") for k, x in d.groupby("kod")}


def seri(x, bas, son=SON, tur="goreli", endeks=None, haric=None):
    """Log fiyat dizisi ve limit günü payı. Hacimsiz gün çıkarılır."""
    x = x[(x.index >= bas) & (x.index <= son) & (x.hacim > 0)]
    y = np.log(x.kapanis_d)
    if tur == "goreli":
        y = y - np.log(x.xu100 if endeks is None else endeks.reindex(x.index))
    if haric is not None:                               # o günün getirisi seriden silinir
        f = y.diff()
        f[haric] = 0.0
        y = f.fillna(0).cumsum()
    r = x.r.iloc[1:]
    return y, float((r.abs() > 0.0945).mean())


# ---------- işçiler ----------

def is_a(ad, y, sema, B, tohum=TOHUM, k=1, w0=None, gunler=(1, EN_KISA)):
    w0 = w0 or r0_pencere(len(y))
    F = bsadf(y, w0, k)
    rng = uretec(ad, sema, tohum=tohum)
    D = ozet_dagilim(lambda n: bootstrap(y, n, rng, k, *SEMA[sema]), B, w0, k, gunler)
    o = {}
    for g in gunler:
        S, m, q = float(sureli_sup(F, g)[0]), *np.quantile(D[g], (0.5, 0.95))
        o[str(g)] = dict(S=S, medyan=float(m), q95=float(q), p=p_degeri(S, D[g]), Z=float((S - m) / (q - m)))
    return dict(ad=ad, T=len(y), w0=w0, B=B, **{"s": o})


def is_limit(T, pay):
    rng = uretec("limit", T, pay)
    yol = limitli_h0(T, pay, B_HEDEF, rng)
    F = [bsadf(yol[i:i + PARCA], r0_pencere(T), 1) for i in range(0, B_HEDEF, PARCA)]
    return dict(ad=f"{T}|{pay}", T=T, pay=pay, gercek_pay=limit_payi(yol), S=np.sort(np.concatenate([sureli_sup(f, EN_KISA) for f in F])).round(6).tolist())


def is_hedef(ad, y, pay, sema=("zaman", "kati"), tohum=TOHUM, w0=None, gunler=(1, EN_KISA), k=1, faz=None):
    """Üç kapı. faz: haftalık seri için sondan atlanan gün sayısı (y günlük verilir)."""
    T = len(y)
    al = (lambda a: a) if faz is None else (lambda a: a[..., (T - 1 - faz) % 5: T - faz: 5])
    z = al(np.asarray(y))
    w = w0 or r0_pencere(len(z))
    A, C = (is_a(ad, z, s, B_HEDEF, tohum, k, w, gunler) for s in sema)
    yol = limitli_h0(T, pay, B_HEDEF, uretec(ad, "limit", tohum=tohum))
    D = {g: [] for g in gunler}
    for i in range(0, B_HEDEF, PARCA):
        F = bsadf(al(yol[i:i + PARCA]), w, k)
        for g in gunler:
            D[g].append(sureli_sup(F, g))
    o = {}
    for g in gunler:
        L, a = np.concatenate(D[g]), A["s"][str(g)]
        o[str(g)] = dict(S=a["S"], pA=a["p"], pB=p_degeri(a["S"], L), pC=C["s"][str(g)]["p"], Z=a["Z"], medyanA=a["medyan"],
                         q95A=a["q95"], q95B=float(np.quantile(L, 0.95)), q95C=C["s"][str(g)]["q95"])
    return dict(ad=ad, T=len(z), w0=w, limit_payi=pay, h0_limit_payi=limit_payi(yol), B=B_HEDEF, s=o)


# ---------- koşturucu ----------

def kos(ara, asama, isler, isci):
    """isler: {ad: (fonksiyon, argümanlar)}. Biten birimler satır satır yazılır."""
    f = ara / f"{asama}.jsonl"
    bitti = {}
    if f.exists():
        for s in f.read_text(encoding="utf-8").splitlines():
            try:
                z = json.loads(s)
                bitti[z["ad"]] = z
            except json.JSONDecodeError:                # yarım kalan son satır
                pass
    kalan = {a: v for a, v in isler.items() if a not in bitti}
    print(asama, "toplam", len(isler), "kalan", len(kalan), flush=True)
    if kalan:
        with ProcessPoolExecutor(isci) as H, f.open("a", encoding="utf-8") as c:
            G = [H.submit(fn, *a) for fn, a in kalan.values()]
            for i, g in enumerate(as_completed(G), 1):
                z = g.result()
                bitti[z["ad"]] = z
                c.write(json.dumps(z) + "\n")
                c.flush()
                if i % 50 == 0 or i == len(G):
                    print(asama, i, "/", len(G), flush=True)
    return {a: bitti[a] for a in isler}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", type=Path, required=True)
    ap.add_argument("--ara", type=Path, required=True, help="ara sonuç klasörü (repo dışı)")
    ap.add_argument("--isci", type=int, default=4)
    a = ap.parse_args()
    a.ara.mkdir(parents=True, exist_ok=True)
    H = tablo(a.panel)
    K = pd.read_csv(CIKTI / "module4_controls.csv", parse_dates=["pencere_basi"])
    tek = K.drop_duplicates(["kod", "pencere_basi"])[["kod", "pencere_basi"]]
    S = {f"{k}|{b.date()}": seri(H[k], b) for k, b in tek.itertuples(index=False)}

    KA = kos(a.ara, "kontrol_a", {n: (is_a, (n, y.to_numpy(), "zaman", B_KONTROL)) for n, (y, _) in S.items()}, a.isci)
    gecen = [n for n, z in KA.items() if z["s"]["10"]["p"] < 0.05]
    kos(a.ara, "limit", {f"{T}|{q}": (is_limit, (T, q)) for T in (385, 493) for q in IZGARA}, a.isci)
    kos(a.ara, "kontrol_c", {n: (is_a, (n, S[n][0].to_numpy(), "kati", B_KONTROL)) for n in gecen}, a.isci)

    bas = {k: pencere_basi(H[k].reset_index()) for k in HEDEF + KIYAS}
    J = {}
    for k in HEDEF + KIYAS:
        y, q = seri(H[k], bas[k])
        yn, _ = seri(H[k], bas[k], tur="nominal")
        J[f"{k}|ana"] = (is_hedef, (f"{k}|ana", y.to_numpy(), q))
        J[f"{k}|nominal"] = (is_hedef, (f"{k}|nominal", yn.to_numpy(), q))
        J[f"{k}|tohum2"] = (is_hedef, (f"{k}|tohum2", y.to_numpy(), q, ("zaman", "kati"), TOHUM + 1))
    kos(a.ara, "hedef", J, a.isci)

    evren = K[K.kume == "evren_ortak"].kod
    med = pd.concat([H[k].r[H[k].index >= BAS - pd.Timedelta(days=10)].rename(k) for k in evren], axis=1).median(axis=1)
    med = np.exp(np.log1p(med).cumsum())
    J = {}
    for k in HEDEF + KIYAS:
        y, q = seri(H[k], bas[k])
        y = y.to_numpy()
        J[f"{k}|1_ps2020"] = (y, q, ("ps2020", "ps2020_kati"))
        J[f"{k}|2_r0_60"] = (y, q, ("zaman", "kati"), TOHUM, 60)
        J[f"{k}|3_sure_5_20"] = (y, q, ("zaman", "kati"), TOHUM, None, (5, 20))
        for ad, son in (("4_bitis_28.08", "2026-08-28"), ("4_bitis_31.07", "2026-07-31")):
            v, p = seri(H[k], bas[k], pd.Timestamp(son))
            J[f"{k}|{ad}"] = (v.to_numpy(), p)
        if H[k].ilk.iloc[0] > pd.Timestamp("2024-08-01"):
            v, p = seri(H[k], H[k].ilk.iloc[0])
            J[f"{k}|5_arz_kilidi_dahil"] = (v.to_numpy(), p)
        v, p = seri(H[k], bas[k], endeks=med)
        J[f"{k}|6_medyan_endeks"] = (v.to_numpy(), p)
        if k == "TRHOL":
            v, p = seri(H[k], bas[k], haric=pd.Timestamp("2025-09-03"))
            J[f"{k}|7_0309_haric"] = (v.to_numpy(), p)
        for f in range(5):
            J[f"{k}|8_haftalik_faz{f}"] = (y, q, ("zaman", "kati"), TOHUM, None, (1, 2), 1, f)
    kos(a.ara, "duyarlilik", {n: (is_hedef, (n, *v)) for n, v in J.items()}, a.isci)

    # Fonlu hisseler DSTKF penceresinde (sonuç itirazı 2; kendi pencereleri DSTKF ile kıyaslanamaz)
    b, takvim = bas["DSTKF"], np.unique(np.concatenate([x.index.to_numpy() for x in H.values()]))
    kos(a.ara, "fonlu_dstkf", {f"{k}|{b.date()}": (is_a, (f"{k}|{b.date()}", seri(H[k], b)[0].to_numpy(), "zaman", B_KONTROL))
                               for k in K[K.kume == "fonlu"].kod if tam(H[k].reset_index(), b, takvim)}, a.isci)

    # Tarihleme girdisi: hedeflerin BSADF dizisi
    kos_b = [seri(H[k], bas[k])[0] for k in HEDEF + KIYAS]
    pd.concat([pd.DataFrame(dict(kod=k, tarih=y.index, goreli_log=y.to_numpy(), bsadf=bsadf(y.to_numpy(), r0_pencere(len(y)), 1)[0]))
               for k, y in zip(HEDEF + KIYAS, kos_b)]).to_csv(CIKTI / "module4_bsadf_targets.csv", index=False, float_format="%.6f")
    print("BITTI", flush=True)


if __name__ == "__main__":
    main()
