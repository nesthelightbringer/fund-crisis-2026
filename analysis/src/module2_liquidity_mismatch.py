"""Modül 2: TLY likidite uyumsuzluğu (DTL, Amihud, karekök fiyat etkisi).

Betimleyici ölçümdür, hipotez testi değildir. Tasarım, sonuçlar hesaplanmadan sabitlendi:
  ANA        31.07.2026 portföyü (KAP'a 03.08.2026'da yüklendi) + 31.07'ye kadar piyasa verisi
  DUYARLILIK 31.08.2026 portföyü (1 Eylül'den önce yayımlandığı doğrulanamadı)
  POST-HOC   17.09 - 15.10.2026 gerçekleşen fiyat ve hacim (hiçbir ana sayıya girmez)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ALFA = (0.10, 0.20)          # günlük hacme katılım
CIKIS = (0.10, 0.25)         # fon toplam değerine göre itfa
ADV_GUN, SIGMA_GUN, AMIHUD_GUN = 20, 60, 60
Y = (0.5, 1.0, 1.5)          # karekök yasası katsayısı
ANA, DUY, KRIZ = map(pd.Timestamp, ("2026-07-31", "2026-08-31", "2026-09-17"))
KESIM = pd.Timestamp("2026-09-01")


def itfa_gunu(deger, kapasite, hedef, yontem):
    """Hedef nakde ulaşmak için iş günü. selale: her hisseden günlük azami; dilim: orantılı satış."""
    if hedef <= 0:
        return 0.0
    if hedef > deger.sum():
        return float("inf")
    if yontem == "dilim":
        return float((deger * hedef / deger.sum() / kapasite).max())
    lo, hi = 0.0, float((deger / kapasite).max())
    for _ in range(100):
        o = (lo + hi) / 2
        lo, hi = (o, hi) if np.minimum(deger, kapasite * o).sum() < hedef else (lo, o)
    return hi


def piyasa(panel, gun):
    """Yalnız `gun` ve öncesi satırlardan ADV, oynaklık."""
    g = panel[panel.tarih <= gun].groupby("kod")
    ozet = g.tail(ADV_GUN).groupby("kod").agg(adv=("hacim", "mean"), adv_medyan=("hacim", "median"), gun=("hacim", "size"))
    ozet["sigma"] = g.tail(SIGMA_GUN).groupby("kod").r.std()
    son = g.tail(1).set_index("kod")
    ozet["kapanis"], ozet["fiili_dolasim_adet"] = son.kapanis, son.sermaye * son.hao_pd / son.pd
    ozet["sermaye_adet"] = son.sermaye
    return ozet


def tablo(poz, panel, gun):
    t = poz.set_index("kod").join(piyasa(panel, gun))
    t["agirlik_hisse"] = t.deger / t.deger.sum()
    for a in ALFA:
        t[f"dtl_{int(a*100)}"] = t.deger / (a * t.adv)
        t[f"dtl_medyan_{int(a*100)}"] = t.deger / (a * t.adv_medyan)
    t["dolasim_payi"] = t.adet / t.fiili_dolasim_adet
    t["sermaye_payi"] = t.adet / t.sermaye_adet
    t["Q_V"] = t.deger / t.adv
    for y in Y:
        t[f"etki_{y}"] = 1 - np.exp(-y * t.sigma * np.sqrt(t.Q_V))
    return t.sort_values("deger", ascending=False)


def fon_ozeti(t, b):
    ftd = b.fon_toplam_degeri
    w = t.deger / ftd
    brut = b.b_ters_repo + np.nan_to_num(b.b_mevduat) + b.hazir_deger
    net = brut + b.alacak + b.b_repo + b.borc
    o = dict(fon_toplam_degeri=ftd, hisse_orani=t.deger.sum() / ftd, ilk5=w.nlargest(5).sum(),
             yuzde5_ustu_toplam=w[w > 0.05].sum(), hhi_hisse=(t.agirlik_hisse**2).sum(),
             etkin_hisse_sayisi=1 / (t.agirlik_hisse**2).sum(),
             brut_tampon=brut / ftd, net_tampon=net / ftd, repo_borcu=-b.b_repo / ftd,
             tarihsiz_not="net tampon = ters repo + mevduat + hazır değer + alacak - repo - borç",
             etki_agirlikli={str(y): (t.agirlik_hisse * t[f"etki_{y}"]).sum() for y in Y})
    for a in ALFA:
        kap = a * t.adv
        k = f"alfa_{int(a*100)}"
        o[k] = dict(dtl_agirlikli=(t.agirlik_hisse * t.deger / kap).sum(), dtl_azami=(t.deger / kap).max(),
                    **{f"satilan_pay_{g}g": np.minimum(t.deger, kap * g).sum() / t.deger.sum() for g in (3, 10, 20)})
        for c in CIKIS:
            for ad, tampon in (("net", net), ("brut", brut), ("tamponsuz", 0.0)):
                o[k][f"cikis{int(c*100)}_{ad}"] = {
                    y: itfa_gunu(t.deger, kap, c * ftd - tampon, y) for y in ("selale", "dilim")}
        o[k]["3_gunde_karsilanan_cikis_net"] = (np.minimum(t.deger, kap * 3).sum() + net) / ftd
    return o


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", type=Path, required=True, help="kod,tarih,kapanis,kapanis_d,min,max,hacim,pd,hao_pd,sermaye")
    ap.add_argument("--tefas-dir", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).parents[1] / "data/processed")
    a = ap.parse_args()
    P = pd.read_csv(a.out_dir / "module2_positions.csv", parse_dates=["tarih"])
    P = P[P.deger > 1e6]
    B = pd.read_csv(a.out_dir / "module2_balance.csv", parse_dates=["tarih"]).set_index(["fon", "tarih"])
    K = pd.read_csv(a.out_dir / "module2_repo_collateral.csv", parse_dates=["tarih"])
    d = pd.read_parquet(a.panel, columns=["kod", "tarih", "kapanis", "kapanis_d", "min", "max", "hacim", "pd", "hao_pd", "sermaye"],
                        filters=[("tarih", ">=", pd.Timestamp("2025-07-01")), ("kapanis", ">", 0)])
    d = d.sort_values(["kod", "tarih"])
    d["r"] = np.log(d.kapanis_d / d.groupby("kod").kapanis_d.shift())
    # Tek fiyattan taban: gün boyu tek fiyat ve ~%10 düşüş (alıcı yok).
    d["kilit_taban"] = (d["min"] == d["max"]) & (np.expm1(d.r) < -0.09)
    d["illiq"] = np.where(d.hacim > 0, d.r.abs() / (d.hacim / 1e9), np.nan)   # mutlak getiri / milyar TL

    S: dict = {}
    tly = {g: P[(P.fon == "TLY") & (P.tarih == g)] for g in (ANA, DUY)}
    T = {g: tablo(tly[g], d, g) for g in tly}
    for ad, g in (("ana_31tem", ANA), ("duyarlilik_31agu", DUY)):
        S[ad] = fon_ozeti(T[g], B.loc[("TLY", g)])
        T[g].drop(columns=["fon"]).to_csv(a.out_dir / f"module2_dtl_{ad}.csv")

    # Kurucu düzeyi: TLY + TMV + THF + DOH (T3B raporu bulunamadı; alt sınır)
    S["kurucu_toplami"] = {}
    for ad, g in (("31tem", ANA), ("31agu", DUY)):
        x = P[(P.tarih == g)].groupby("kod")[["adet", "deger"]].sum().join(piyasa(d, g))
        x["tly_adet"] = tly[g].set_index("kod").adet
        x["repo_teminati_adet"] = K[K.tarih == g].set_index("kod").teminat_adet
        x["dolasim_payi"] = x.adet / x.fiili_dolasim_adet
        x["teminat_dolasim_payi"] = x.repo_teminati_adet / x.fiili_dolasim_adet
        x["dtl_20"] = x.deger / (0.2 * x.adv)
        S["kurucu_toplami"][ad] = x.nlargest(8, "deger")[["adet", "tly_adet", "dolasim_payi", "teminat_dolasim_payi", "dtl_20"]].T.to_dict()
    S["tp2_dstkf_repo"] = {}
    for _, k in K[K.kod == "DSTKF"].iterrows():
        f = d[(d.kod == k.kod) & (d.tarih <= k.tarih)].kapanis.iloc[-1]
        S["tp2_dstkf_repo"][str(k.tarih.date())] = dict(repo_tutari=k.repo_tutari, faiz=k.ort_faiz, teminat_degeri=k.teminat_adet * f,
            teminat_bolu_borc=k.teminat_adet * f / k.repo_tutari, fon_payi=k.repo_tutari / B.loc[("TP2", k.tarih)].fon_toplam_degeri)

    # Amihud: üç pencere, evren yüzdeliği (100 = en likit olmayan)
    ilk5 = list(T[ANA].index[:5]) + ["TRHOL"] * ("TRHOL" not in T[ANA].index[:5])
    pencere = {"ocak_2026_sonu": d[d.tarih <= "2026-01-30"].groupby("kod").tail(AMIHUD_GUN),
               "kesim_oncesi": d[d.tarih <= KESIM].groupby("kod").tail(AMIHUD_GUN), "kriz": d[d.tarih >= KRIZ]}
    A = {}
    for ad, x in pencere.items():
        g = x.groupby("kod").illiq
        m = g.median()[g.count() >= (40 if ad != "kriz" else 15)]
        A[ad], A[ad + "_yuzdelik"] = m, m.rank(pct=True) * 100
    A = pd.DataFrame(A)
    A["kriz_kat"] = A.kriz / A.kesim_oncesi
    S["amihud"] = dict(birim="|günlük log getiri| / milyar TL, medyan", hisseler=A.loc[ilk5].T.to_dict(),
                       evren_medyan_kriz_kati=A.kriz_kat.median(), evren_n=int(A.kriz_kat.notna().sum()))

    # Taban kilitleri
    s = d[d.kod.isin(ilk5)]
    S["taban_kilidi_kesim_oncesi"] = {k: [str(z.date()) for z in x.tarih] for k, x in s[(s.kilit_taban) & s.tarih.between("2026-07-01", KESIM)].groupby("kod")}
    # Post-hoc
    kr = s[s.tarih >= KRIZ]
    S["post_hoc_kriz"] = {}
    for k, x in kr.groupby("kod"):
        once = s[(s.kod == k) & (s.tarih < KRIZ)].kapanis.iloc[-1]
        adet = (x.hacim / x.kapanis).sum()
        poz = T[DUY].adet.get(k, np.nan)
        S["post_hoc_kriz"][k] = dict(seans=len(x), taban_kilidi=int(x.kilit_taban.sum()), fiyat_16eyl=once, son_fiyat=x.kapanis.iloc[-1],
            son_gun=str(x.tarih.iloc[-1].date()), dusus=x.kapanis.iloc[-1] / once - 1, islem_adedi=adet,
            tum_hacim_bolu_tly_pozisyonu=adet / poz, model_etki_y1=T[DUY]["etki_1.0"].get(k, np.nan),
            dususu_aciklayan_y=-np.log(x.kapanis.iloc[-1] / once) / (T[DUY].sigma.get(k, np.nan) * np.sqrt(T[DUY].Q_V.get(k, np.nan))),
            medyan_hacim_bolu_adv=x.hacim.median() / T[DUY].adv.get(k, np.nan))
    # DTL varsayımının sınanması: Ağustos'ta gerçekten ne kadar satıldı?
    au = s[(s.tarih > ANA) & (s.tarih <= DUY)]
    v = (au.hacim / au.kapanis).groupby(au.kod).sum()
    deg = T[DUY].adet.reindex(ilk5).fillna(0) - T[ANA].adet.reindex(ilk5)
    S["agustos_pozisyon_degisimi"] = {k: dict(degisim_adet=deg[k], degisim_yuzde=deg[k] / T[ANA].adet[k], hacme_orani=abs(deg[k]) / v[k]) for k in ilk5}

    # Gerçekleşen net itfa
    N = pd.concat([pd.read_parquet(f, columns=["fonKodu", "tarih", "fiyat", "tedPaySayisi"]) for f in sorted(a.tefas_dir.glob("info_YAT_*.parquet"))[-5:]])
    N = N[N.fonKodu == "TLY"].assign(tarih=lambda x: pd.to_datetime(x.tarih)).drop_duplicates("tarih").set_index("tarih").sort_index()
    N = N[N.fiyat > 0].loc["2026-07-01":]
    N["akim"] = N.tedPaySayisi.diff() * N.fiyat
    e = N.loc["2026-09-01":"2026-09-16"]
    S["gerceklesen_akim"] = dict(donem="31 Ağu → 16 Eyl", pay_degisimi=N.tedPaySayisi["2026-09-16"] / N.tedPaySayisi["2026-08-31"] - 1,
        net_akim=e.akim.sum(), en_kotu_gun=str(e.akim.idxmin().date()), en_kotu_gun_pay=N.tedPaySayisi.pct_change()[e.akim.idxmin()])

    # Denetimler
    boz = d.copy(); m = boz.tarih > ANA
    boz.loc[m, ["hacim", "kapanis", "kapanis_d", "r", "pd", "hao_pd"]] = 1.2345
    c = {"sizinti_ana_tablo_degismedi": tablo(tly[ANA], boz, ANA).equals(T[ANA]),
         # Panelde fiyatı olan her satır eşleşmeli; panelde olmayan kodlar ayrıca listelenir ve önemsiz olmalı.
         "rapor_fiyati_borsa_kapanisina_esit": bool(all((abs(t.fiyat / t.kapanis - 1).dropna() < 1e-6).all() for t in T.values())),
         "panelde_olmayan_agirlik_binde_1_alti": bool(all(t[t.kapanis.isna()].deger.sum() / t.deger.sum() < 1e-3 for t in T.values())),
         "adet_carpi_fiyat_degere_esit": bool((abs(P.adet * P.fiyat / P.deger - 1) < 1e-3).all()),
         "tly_hisse_toplami_mutabik": bool((B.loc["TLY"].hisse_mutabakat_farki < 1e-6).all()),
         "tly_bilanco_kapaniyor": bool((abs(B.loc["TLY"][["portfoy_degeri", "hazir_deger", "alacak", "borc"]].sum(axis=1) / B.loc["TLY"].fon_toplam_degeri - 1) < 1e-6).all()),
         "adv_20_gun_tam_ilk6": bool((T[ANA].gun.reindex(ilk5) == ADV_GUN).all())}
    S["panelde_olmayan"] = {str(g.date()): t[t.kapanis.isna()].deger.to_dict() for g, t in T.items()}
    S["acceptance_checks"] = {**c, "tumu_gecti": all(c.values())}
    (a.out_dir / "module2_results.json").write_text(json.dumps(S, ensure_ascii=False, indent=1, default=float), encoding="utf8")
    print(json.dumps(S, ensure_ascii=False, indent=1, default=lambda x: round(float(x), 4)))


if __name__ == "__main__":
    main()
