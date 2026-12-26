"""Modül 4, POST-HOC teşhis (kilitli tasarımda yok, etiketi değiştirmez). Sonuçlar görüldükten sonra yazıldı.

--panel verilirse gerçek seri teşhisleri (bağımsız denetimin istediği: tavan zinciri çıkarılmış OZATD, limit payına göre kontrol oranları),
verilmezse yapay veri. İki bölüm aynı JSON'da ayrı alanlardadır.

Soru 1: Haftalık test (gecikme 1, en az 2 hafta), OZATD benzeri bir yükselişi görebilir mi?
Soru 2: Tek bir büyük şok, fiyat limiti yüzünden art arda tavanlara yayılırsa günlük A, B, C kapıları ne sıklıkla geçilir?
"""
from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from module4_psy import bootstrap, bsadf, donemler, r0_pencere, sureli_sup
from module4_report import fiyat_hacim
from module4_run import CIKTI, IZGARA, is_hedef, seri, tablo, uretec
from module4_size_power import SEMA, fiyat, getiri

T, B = 493, 199
# ad: (toplam çarpan, süre, son seanstan geriye başlangıç). Süre 1 = tek günde şok, limit onu yayar.
SENARYO = {"surukl_yok": (1, 1, 85), "tek_sok_x4": (4, 1, 85), "tek_sok_x4_sonra_x5_70g": (20, 70, 85), "hizlanan_x20_85g": (20, 85, 85),
           "sabit_hiz_x20_85g": (20, 85, 85)}


def yol(ad, i, sigma):
    G, L, geri = SENARYO[ad]
    d, b = np.zeros(T), T - geri
    if ad == "tek_sok_x4_sonra_x5_70g":
        d[b] = np.log(4)
        d[b + 15:] = np.log(5) / 70                      # ×4 şokun tavan kuyruğu ≈15 seans sürer
    else:
        w = np.exp(3 * np.arange(L) / L) if ad.startswith("hizlanan") else np.ones(L)
        d[b:b + L] = np.log(G) * w / w.sum()
    return fiyat(getiri(uretec("posthoc", ad, i), 1, T, sigma) + d)


def bir(ad, i, sigma):
    y, o = yol(ad, i, sigma), {}
    o["pay"] = float((np.abs(np.expm1(np.diff(y[0]))) > 0.0945).mean())
    for olcek, z, g in (("gunluk", y, 10), *((f"hafta{f}", y[:, (T - 1 - f) % 5: T - f: 5], 2) for f in range(5))):
        w = r0_pencere(z.shape[1])
        S = float(sureli_sup(bsadf(z, w), g)[0])
        o[f"S_{olcek}"] = S
        for kapi, s in (("A", "zaman"), ("C", "kati")):
            D = sureli_sup(bsadf(bootstrap(z, B, uretec("posthoc", ad, i, olcek, s), 1, *SEMA[s]), w), g)
            o[f"{kapi}_{olcek}"] = float((1 + (D >= S).sum()) / (B + 1))
    return ad, o


def gercek(panel):
    H, J = tablo(panel), {}
    # 1. OZATD: 27.04 - 18.05.2026 tavan zinciri
    x, b, z0, z1 = H["OZATD"], pd.Timestamp("2024-09-12"), pd.Timestamp("2026-04-27"), pd.Timestamp("2026-05-18")
    y, _ = seri(x, b)
    zn = (y.index >= z0) & (y.index <= z1)
    r = x.r.reindex(y.index).to_numpy()
    d = y.diff().fillna(0)
    pay = lambda m: float((np.abs(r[m][1:]) > 0.0945).mean())
    tek = d.copy()                                      # bütün zincir tek günde: limit yayılması geri alınır
    tek[zn] = 0.0
    tek[z0] = d[zn].sum()
    D = {"zincir_sifir": (d.where(~zn, 0.0).cumsum().to_numpy(), float((np.abs(np.where(zn, 0, r))[1:] > 0.0945).mean())),
         "zincir_tek_gun": (tek[~zn | (tek.index == z0)].cumsum().to_numpy(), pay(~zn | (y.index == z0)))}
    isler = {n: (f"OZATD|posthoc_{n}", v, q) for n, (v, q) in D.items()}
    isler |= {f"{n}_hafta{f}": (f"OZATD|posthoc_{n}_h{f}", *D[n], ("zaman", "kati"), 20260901, None, (1, 2), 1, f) for n in D for f in range(5)}
    with ProcessPoolExecutor(8) as ex:
        R = {n: g.result() for n, g in {n: ex.submit(is_hedef, *a) for n, a in isler.items()}.items()}
    for n in D:
        s, v = R[n]["s"]["10"], pd.Series(D[n][0])
        F = bsadf(v.to_numpy(), r0_pencere(len(v)))[0]
        esik = max(s["q95A"], s["q95B"])
        gun = y.index if n == "zincir_sifir" else y.index[~zn | (y.index == z0)]
        J[n] = dict(kat=float(np.exp(v.iloc[-1])), limit_payi=D[n][1], S10=s["S"], pA=s["pA"], pB=s["pB"], pC=s["pC"], esik=esik,
                    donemler=[[str(gun[i].date()), str(gun[i + 9].date()), str(gun[e].date())] for i, e in donemler(F, esik)],
                    haftalik_pA=[R[f"{n}_hafta{f}"]["s"]["2"]["pA"] for f in range(5)])
    # 2. Kontrol oranları, test penceresindeki limit günü payına göre
    C = pd.read_csv(CIKTI / "module4_controls.csv").merge(pd.read_csv(CIKTI / "module4_control_results.csv"), on=["kod", "pencere_basi"])
    T_ = json.loads((CIKTI / "module4_results.json").read_text(encoding="utf-8"))["hisseler"]
    J["limit_payina_gore"] = {k: [dict(alt=a, ust=u, n=len(g), A=int(g.A.sum()), ABC=int(g.ABC.sum())) for a, u in ((-1, .03), (.03, .10), (.10, 1))
                              for g in [C[(C.kume == k) & (C.limit_payi > a) & (C.limit_payi <= u)]]] for k in ("evren_ortak", "evren_DSTKF")}
    J["en_yakin_30_limit_payi"] = {}
    for k, o in T_.items():
        g = C[C.kume == ("evren_DSTKF" if k == "DSTKF" else "evren_ortak")]
        g = g.loc[(g.limit_payi - o["limit_payi"]).abs().sort_values(kind="stable").index[:30]]
        J["en_yakin_30_limit_payi"][k] = dict(hedef=o["limit_payi"], kontrol_medyan=float(g.limit_payi.median()), aralik=[float(g.limit_payi.min()), float(g.limit_payi.max())],
                                               ustunde=int((g.Z >= o["S10"]["Z"]).sum()), A=int(g.A.sum()), ABC=int(g.ABC.sum()))
    # 3. Yeni halka arzlarda devir hızı düşüşü
    h = C[C.kume == "halka_arz"]
    v = np.array([fiyat_hacim(H[k][H[k].index >= pd.Timestamp(b)])["devir_log"] for k, b in zip(h.kod, h.pencere_basi)])
    hd = {k: fiyat_hacim(H[k][H[k].index >= pd.Timestamp(b)])["devir_log"] for k, b in (("DSTKF", "2025-02-13"), ("OZATD", "2024-09-12"))}
    J["halka_arz_devir"] = dict(n=len(v), medyan_dusus=float(1 - np.exp(np.median(v))), yuzdelik={k: float((v < q).mean()) for k, q in hd.items()})
    return J


def yaz(**alan):
    f = CIKTI / "module4_posthoc.json"
    J = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    f.write_text(json.dumps(J | alan, indent=1, ensure_ascii=False), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ara", type=Path, required=True, help="module4_run.py ara klasörü (limit ızgarası)")
    ap.add_argument("--panel", type=Path)
    ap.add_argument("--N", type=int, default=150)
    ap.add_argument("--sigma", type=float, default=0.033)
    ap.add_argument("--isci", type=int, default=4)
    a = ap.parse_args()
    if a.panel:
        J = gercek(a.panel)
        yaz(gercek_seri=J)
        print(json.dumps(J, indent=1, ensure_ascii=False))
        return
    L = {z["pay"]: z for z in map(json.loads, (a.ara / "limit.jsonl").read_text(encoding="utf-8").splitlines()) if z["T"] == T}
    gp = np.maximum.accumulate([L[q]["gercek_pay"] for q in IZGARA])
    q95 = [np.quantile(L[q]["S"], 0.95) for q in IZGARA]
    with ProcessPoolExecutor(a.isci) as H:
        R = list(H.map(bir, *zip(*[(ad, i, a.sigma) for ad in SENARYO for i in range(a.N)]), chunksize=5))
    J = {}
    for ad in SENARYO:
        z = [o for n, o in R if n == ad]
        k = lambda s: np.array([o[s] for o in z])
        bk = k("S_gunluk") > np.interp(k("pay"), gp, q95)
        A, C = k("A_gunluk") <= 0.05, k("C_gunluk") <= 0.05
        W = np.stack([k(f"A_hafta{f}") for f in range(5)])
        J[ad] = dict(N=len(z), limit_payi=round(float(k("pay").mean()), 3), A=float(A.mean()), B=float(bk.mean()), C=float(C.mean()), ABC=float((A & bk & C).mean()),
                     haftalik_A=float((W <= 0.05).mean()),
                     haftalik_hic_faz=float((W > 0.05).all(0).mean()), gunluk_ABC_haftalik_hic=float((A & bk & C & (W > 0.05).all(0)).mean()))
        print(ad, J[ad], flush=True)
    yaz(uyari="post-hoc teşhis; `sonuc` yalnız yapay veri, `gercek_seri` ham panel", T=T, B=B, sigma=a.sigma, sonuc=J)


if __name__ == "__main__":
    main()
