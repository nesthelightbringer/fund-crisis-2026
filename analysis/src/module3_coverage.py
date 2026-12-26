"""Modül 3, adım 2: kapsam kapısı ve teminat tabloları (simülasyon yok).

Kapsam = raporu okunan fonların TEFAS `portfoyBuyukluk` toplamı / tüm etiketli fonlar (aynı gün).
Rapor durumu KAP bildirim dizininden gelir (--kap-index: fundCode, period, publishDate, attachmentCount, disclosureIndex).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

import module1_fragility_scanner as m1

GUN = {"2026-07-31": (7,), "2026-08-31": (8, 34)}      # 34: Tebliğ değişikliği sonrası haftalık raporun ilk haftası
KESIM = pd.Timestamp("2026-09-01")
ESIK = 0.90
MUAFIYET_METNI_OKUNAN = {"2026-07-31": {"PCS"}, "2026-08-31": {"T3B"}}   # bildirim metni tek tek açılanlar
GYF = {"UKA", "TPKGY"}                                  # aynı kâğıt: TRYTALP00036 (TLV Temmuz'da TRYTALP0036 basılı)


def main() -> None:
    ap = argparse.ArgumentParser()
    for x in ("--tefas-dir", "--kap-index", "--panel"):
        ap.add_argument(x, type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).parents[1] / "data/processed")
    a = ap.parse_args()
    L = m1.load_labels().set_index("kod").spk_kurucu
    I = pd.concat([pd.read_parquet(f, columns=["fonKodu", "tarih", "portfoyBuyukluk"]) for f in sorted(a.tefas_dir.glob("info_YAT_*.parquet"))[-5:]])
    I["tarih"] = pd.to_datetime(I.tarih)
    B = pd.read_csv(a.out_dir / "module3_balance.csv").query("mutabik")
    N = pd.read_csv(a.kap_index)
    N = N[N.subject.str.contains("Portföy Da")].assign(t=lambda x: pd.to_datetime(x.publishDate, dayfirst=True))
    d = pd.read_parquet(a.panel, columns=["kod", "tarih", "kapanis"])
    A = pd.concat([pd.read_parquet(f, columns=["fonKodu", "tarih", "hs", "r", "bpp", "tpp"]) for f in sorted(a.tefas_dir.glob("dist_YAT_*.parquet"))[-5:]])
    A["tarih"] = pd.to_datetime(A.tarih)
    S, satir = {}, []
    for g, per in GUN.items():
        w = I[I.tarih == g].drop_duplicates("fonKodu").set_index("fonKodu").portfoyBuyukluk.astype(float).reindex(L.index)
        n = N[N.period.isin(per) & (N.t >= "2026-08-01")].sort_values("t").drop_duplicates("fundCode").set_index("fundCode")
        okunan = set(B[(B.tarih == g) & B.mutabik].fon)
        for k in L.index:
            if k in okunan:
                s = "okundu"
            elif k in n.index and n.attachmentCount[k] > 0:
                s = "yayımlandı, indirilemedi"
            elif k in MUAFIYET_METNI_OKUNAN[g]:
                s = "eksiz bildirim, muafiyet metni okundu"
            elif k in n.index:
                s = "eksiz bildirim, metni açılmadı"
            else:
                s = "bildirim bulunamadı" if w.notna()[k] else "TEFAS'ta yok"
            satir.append(dict(tarih=g, kod=k, kurucu=L[k], portfoy_buyukluk=w[k], durum=s,
                              bildirim=n.disclosureIndex.get(k), yayin=n.publishDate.get(k)))
        x = pd.DataFrame([r for r in satir if r["tarih"] == g])
        y = A[A.tarih == g].drop_duplicates("fonKodu").set_index("fonKodu")[["hs", "r", "bpp", "tpp"]].apply(pd.to_numeric, errors="coerce").fillna(0)
        y = x.set_index("kod")[["kurucu", "portfoy_buyukluk", "durum"]].join(y)
        y["hisse_tl"] = y.portfoy_buyukluk * y.hs / 100
        y["borc_tl"] = -y.portfoy_buyukluk * y[["r", "bpp", "tpp"]].clip(upper=0).sum(axis=1) / 100
        y["okundu"] = y.durum == "okundu"
        v = y.groupby(["kurucu", "okundu"])[["hisse_tl", "borc_tl"]].sum().unstack(fill_value=0)
        hisse = dict(okunan_hisse_tl=y[y.okundu].hisse_tl.sum(), okunmayan_hisse_tl=y[~y.okundu].hisse_tl.sum(), okunmayan_borc_tl=y[~y.okundu].borc_tl.sum(),
                     hisse_kapsami=y[y.okundu].hisse_tl.sum() / y.hisse_tl.sum(),
                     kurucu={k: dict(okunan=r[("hisse_tl", True)], okunmayan=r[("hisse_tl", False)], okunmayan_borc=r[("borc_tl", False)]) for k, r in v.iterrows()})
        p = x.groupby("durum").portfoy_buyukluk.sum() / x.portfoy_buyukluk.sum()
        kaps = float(p.get("okundu", 0))
        yay = pd.to_datetime(x[x.durum == "okundu"].yayin, dayfirst=True)
        S[g] = dict(toplam_tl=x.portfoy_buyukluk.sum(), kapsam=kaps, yayimlanan_tavan=kaps + float(p.get("yayımlandı, indirilemedi", 0)),
                    karar="tam ağ" if kaps >= ESIK else "alt sınır", durum_payi=p.to_dict(), durum_fon=x.durum.value_counts().to_dict(),
                    kurucu_kapsami=(x[x.durum == "okundu"].groupby("kurucu").portfoy_buyukluk.sum() / x.groupby("kurucu").portfoy_buyukluk.sum()).fillna(0).to_dict(),
                    tefas_hisse=hisse,
                    ilk_yayin=str(yay.min()), son_yayin=str(yay.max()), kesimden_sonra_yayimlanan=int((yay >= KESIM).sum()))
    pd.DataFrame(satir).to_csv(a.out_dir / "module3_coverage.csv", index=False)

    F = pd.read_csv(a.out_dir / "module3_funding.csv")
    F = F[F.bolum.isin(["ters_repo", "sozlesme"]) & (F.deger > 0)].copy()
    F["teminat"] = F.kod.where(~F.kod.isin(GYF), "TPKGY/UKA")
    F["fiyat"] = [d[(d.kod == k) & (d.tarih == t)].kapanis.squeeze() if ((d.kod == k) & (d.tarih == t)).any() else None for k, t in zip(F.kod, F.tarih)]
    F["teminat_bolu_borc"] = F.teminat_adet * pd.to_numeric(F.fiyat) / F.deger
    F["satir_medyan_orani"] = F.medyan_teminat_adet_tl * pd.to_numeric(F.fiyat)
    F["fon_payi"] = F.deger / F.merge(B[["fon", "tarih", "fon_toplam_degeri"]], on=["fon", "tarih"], how="left").fon_toplam_degeri.values
    F[["tarih", "fon", "teminat", "deger", "teminat_adet", "fiyat", "teminat_bolu_borc", "satir_medyan_orani", "ort_faiz", "fon_payi"]].to_csv(a.out_dir / "module3_collateral.csv", index=False)
    (a.out_dir / "module3_data_audit.json").write_text(json.dumps(S, ensure_ascii=False, indent=1, default=float), encoding="utf8")
    print(json.dumps(S, ensure_ascii=False, indent=1, default=float))
    z = F[F.teminat.isin(["TPKGY/UKA", "DSTKF", "PASEU", "IEYHO", "EREGL", "THYAO"]) & (F.deger > 1e8)]
    print(z.sort_values(["teminat", "tarih", "deger"])[["teminat", "tarih", "fon", "deger", "teminat_bolu_borc", "ort_faiz", "fon_payi"]].to_string())


if __name__ == "__main__":
    main()
