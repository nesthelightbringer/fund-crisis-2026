"""Modül 4, Aşama 1: veri denetimi ve kontrol kümesi seçimi. Test istatistiği veya sonuç hesaplamaz.

Eşleştirme değişkenleri: medyan piyasa değeri, medyan hacim, getiri oynaklığı. Pencereden önce işlem gören hedefte
pencereden önceki 60 seans, pencerede halka arz edilen hedefte pencerenin ilk 60 seansı. Sonraki getiri kullanılmaz.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

HEDEF, KIYAS = ["DSTKF", "OZATD", "TEHOL"], ["TRHOL", "PEKGY"]
BAS, SON = pd.Timestamp("2024-09-12"), pd.Timestamp("2026-08-31")   # OZATD'nin arz kilidinin açıldığı gün; 1 Eylül 2026 dışarıda
ESLESME_GUN, KOMSU, FON_ESIK, EN_AZ_GUN, HATA = 60, 30, 0.05, 0.98, 0.25
ARZ = (pd.Timestamp("2024-08-06"), pd.Timestamp("2025-08-06"))       # DSTKF'nin ilk işlem günü ± 6 ay


def oku(panel: Path):
    ham = pd.read_parquet(panel, columns=["kod", "tarih"], filters=[("tarih", "<=", SON)])
    kucuk = sorted(k for k in ham.kod.unique() if k != k.upper())    # TRHOL'un 03.09.2025 öncesi `trhol` kodunda
    ilk = ham.assign(kod=ham.kod.str.upper()).groupby("kod").tarih.min()
    d = pd.read_parquet(panel, filters=[("tarih", ">=", pd.Timestamp("2024-05-01")), ("tarih", "<=", SON)])
    d["kod"] = d.kod.str.upper()
    assert not d.duplicated(["kod", "tarih"]).any()
    d = d.sort_values(["kod", "tarih"], ignore_index=True)
    g = d.groupby("kod")
    d["ilk"] = d.kod.map(ilk)
    d["r"] = d.kapanis_d / g.kapanis_d.shift() - 1
    d["ar"] = np.log1p(d.r) - np.log(d.xu100 / g.xu100.shift())
    d["carpan"] = (d.kapanis_d / d.kapanis) / (g.kapanis_d.shift() / g.kapanis.shift())
    d["sermaye_k"] = d.sermaye / g.sermaye.shift()
    d["kilit"] = d["min"] == d["max"]
    return d, kucuk


def pencere_basi(x: pd.DataFrame) -> pd.Timestamp:
    """Ortak pencerenin başı; o tarihte arz kilidi sürüyorsa veya hisse yoksa, gün içi fiyatın ilk kez oynadığı gün."""
    if x.ilk.iloc[0] < BAS - pd.Timedelta(days=30):
        return BAS
    return max(BAS, x.tarih[~x.kilit].iloc[0])


def tam(x, b, takvim):
    y = x[x.tarih >= b]
    return len(y) >= EN_AZ_GUN * (takvim >= b).sum() and (y.hacim <= 0).mean() <= 0.02 and x.tarih.iloc[-1] == SON


def ozellik(H, b, once, takvim, bozuk):
    gun = takvim[takvim < b][-ESLESME_GUN:] if once else takvim[takvim >= b][:ESLESME_GUN]
    s = {}
    for k, x in H.items():
        i = x[(x.tarih >= gun[0]) & (x.tarih <= gun[-1])]
        if k not in bozuk and tam(x, b, takvim) and len(i) >= 0.9 * ESLESME_GUN:
            s[k] = (np.log(i.pd.median()), np.log(i.hacim.median()), np.log(i.r.std()))
    return pd.DataFrame(s, index=["pd", "hacim", "oynaklik"]).T


def uzaklik(H, k, b, takvim, bozuk):
    """Bütün adayların `k`'ye standart log uzaklığı (elenecek hisseler dâhil) ve özellikleri."""
    q = ozellik(H, b, b == BAS and H[k].ilk.iloc[0] < BAS - pd.Timedelta(days=90), takvim, bozuk)
    return np.sqrt((((q - q.loc[k]) / q.std()) ** 2).sum(axis=1)), q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", type=Path, required=True)
    ap.add_argument("--tick", type=Path, required=True, help="tick_gunluk.parquet: açılış fiyatı, 64 seans")
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).parents[1] / "data/processed")
    a = ap.parse_args()
    d, kucuk = oku(a.panel)
    takvim = np.sort(d.tarih.unique())
    H = {k: x for k, x in d.groupby("kod")}
    tick = pd.read_parquet(a.tick, columns=["ticker", "tarih", "acilis", "dusuk", "yuksek", "kapanis", "isy_kapanis"])

    J = dict(pencere=[str(BAS.date()), str(SON.date())], takvim_gun=int((takvim >= BAS).sum()), hisseler={})
    basla = {k: pencere_basi(H[k]) for k in HEDEF + KIYAS}
    for k, b in basla.items():
        x = H[k]
        w = x[x.tarih >= b]
        t, ay = tick[tick.ticker == k], w.tarih.dt.to_period("M").nunique()
        s = float(w.ar.std())
        J["hisseler"][k] = dict(
            panelde_ilk_gun=str(x.ilk.iloc[0].date()), pencere_basi=str(b.date()), T=len(w), islem_gunu=int((w.hacim > 0).sum()),
            takvimde_eksik=int((takvim >= b).sum() - len(w)), arz_kilit_gunu=int((x.tarih < b).sum()) if x.ilk.iloc[0] >= BAS - pd.Timedelta(days=30) else 0,
            hacimsiz_gunler=[str(z.date()) for z in w.tarih[w.hacim <= 0]],
            sermaye_olaylari=[dict(tarih=str(z.tarih.date()), carpan=round(z.carpan, 4), duzeltilmis_getiri=round(z.r, 4))
                              for z in w[(w.carpan - 1).abs() > 0.004].itertuples()],
            limit_asan_getiri=[dict(tarih=str(z.tarih.date()), r=round(z.r, 4)) for z in w[w.r.abs() > 0.102].itertuples()],
            tavan_gunu=int((w.r >= 0.0945).sum()), taban_gunu=int((w.r <= -0.0945).sum()),
            tek_fiyat_tavan=int(((w.r >= 0.0945) & w.kilit).sum()), tek_fiyat_taban=int(((w.r <= -0.0945) & w.kilit).sum()),
            hao_pd_bos_gun=int(w.hao_pd.isna().sum()), ay_sonu=int(ay), goreli_getiri_std=round(s, 4),
            ay_sonu_mde=dict(son_gun=round(2.486 * s / ay ** 0.5, 4), son_eksi_ertesi=round(2.486 * s * (2 / (ay - 1)) ** 0.5, 4)),
            acilis_seans=len(t), acilis_aralik=[str(t.tarih.min().date()), str(t.tarih.max().date())],
            acilis_kapanis_uyumsuz_gun=int(((t.kapanis / t.isy_kapanis - 1).abs() > 1e-4).sum()))

    # Kontrol kümesi
    m3 = pd.read_csv(a.out_dir / "module3_stock_exposure.csv").set_index("kod")
    fonlu = set(m3.index[(m3.dolasim_payi >= FON_ESIK) | (m3.teminat_dolasim_payi >= FON_ESIK)]) - set(HEDEF + KIYAS)
    w = d[d.tarih >= BAS]
    bozuk = set(w.kod[w.r.abs() > HATA]) - set(HEDEF + KIYAS)        # limitin çok üstü: düzeltilmemiş sermaye olayı şüphesi

    satir = []
    for k, b in basla.items():
        u, q = uzaklik(H, k, b, takvim, bozuk)
        u = u.drop([c for c in fonlu | set(basla) if c in q.index])
        for s, (c, v) in enumerate(u.nsmallest(KOMSU).items(), 1):
            satir.append(dict(kume=f"eslesen_{k}", kod=c, sira=s, uzaklik=round(v, 3), pencere_basi=b.date(), pd_mlr=round(np.exp(q.pd[c]) / 1e9, 2),
                              hacim_mn=round(np.exp(q.hacim[c]) / 1e6, 1), oynaklik=round(np.exp(q.oynaklik[c]), 4)))
        e = q.loc[u.nsmallest(KOMSU).index]
        J["hisseler"][k].update(eslesme={n: [round(float(np.exp(q[n][k]) / o), 4), round(float(np.exp(e[n].median()) / o), 4)]
                                         for n, o in (("pd", 1e9), ("hacim", 1e6), ("oynaklik", 1))}, aday=len(u), en_uzak=round(u.nsmallest(KOMSU).max(), 3))
    for ad, b in (("evren_ortak", BAS), ("evren_DSTKF", basla["DSTKF"])):
        satir += [dict(kume=ad, kod=c, pencere_basi=b.date()) for c, x in H.items() if tam(x, b, takvim) and c not in fonlu | bozuk | set(basla)
                  and pencere_basi(x) <= b]
    for c, x in H.items():
        if ARZ[0] <= x.ilk.iloc[0] <= ARZ[1] and c not in fonlu | bozuk | set(basla) and tam(x, pencere_basi(x), takvim):
            satir.append(dict(kume="halka_arz", kod=c, pencere_basi=pencere_basi(x).date()))
        if c in fonlu - bozuk and tam(x, pencere_basi(x), takvim):
            satir.append(dict(kume="fonlu", kod=c, pencere_basi=pencere_basi(x).date()))
    C = pd.DataFrame(satir)
    C.to_csv(a.out_dir / "module4_controls.csv", index=False)
    J["kontrol"] = dict(fonlu=sorted(fonlu), bozuk_seri=sorted(bozuk), kume_boyu=C.groupby("kume").size().to_dict(),
                        tekil_eslesen=int(C[C.kume.str.startswith("eslesen")].kod.nunique()),
                        test_edilecek_seri=int(C.drop_duplicates(["kod", "pencere_basi"]).shape[0]))
    x = w[w.r.abs() > 0.102]
    J["evren"] = dict(kod=len(H), kucuk_harfli_kod=kucuk, limit_asan=[dict(kod=z.kod, tarih=str(z.tarih.date()), r=round(z.r, 3),
                      carpan=round(z.carpan, 3), sermaye_k=round(z.sermaye_k, 3)) for z in x.itertuples()],
                      temettu_duzeltmesi=int((((w.carpan - 1).abs() > 0.002) & ((w.sermaye_k - 1).abs() < 1e-6)).sum()))
    (a.out_dir / "module4_data_audit.json").write_text(json.dumps(J, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(J, indent=1, ensure_ascii=False, default=str))
    for k, g in C.groupby("kume"):
        print(k, len(g), " ".join(g.kod[:40]))


if __name__ == "__main__":
    main()
