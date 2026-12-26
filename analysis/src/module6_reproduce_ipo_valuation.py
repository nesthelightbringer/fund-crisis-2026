"""Modül 6, kapı 1: DSTKF halka arz değerleme zincirinin yeniden üretimi.

Girdiler, KAP'taki 1, 7 ve 8 No'lu Gerçekleşme Raporlarında aynıdır (bin TL).
2.320 TL için tersine çözüm bu betikte YOKTUR.
"""
import json
from datetime import date
from pathlib import Path
from statistics import median

OUT = Path(__file__).resolve().parents[1] / "data" / "processed" / "module6_reproduction.json"

NET_KAR = {2023: 1608215, 2024: 2061071, 2025: 3035216, 2026: 4140922, 2027: 4942249, 2028: 7092072}
OZK_2023, OZK_2024_09 = 2586858, 3997227
KUMULE = {2024: 1.38048, 2025: 1.84161, 2026: 2.38535, 2027: 2.99506, 2028: 3.66198}
TEMETTU, G = 0.35, 0.02
DEGERLEME = date(2024, 11, 27)
PAY = 250_000_000
# Rapordaki ara satırlar: özkaynak, özkaynak maliyeti TL, artık değer, indirgenmiş artık değer
RAPOR = {
    2024: (4085054, 1554297, 506774, 491779), 2025: (6398895, 2137428, 897788, 655162),
    2026: (9477492, 2798276, 1342647, 781241), 2027: (12970418, 3315310, 1626939, 804643),
    2028: (18332703, 4082214, 3009859, 7974133),
}
RAPOR_UC, RAPOR_TOPLAM, RAPOR_DEGER = 15147766, 10706960, 14704187
YURT_ICI = {  # piyasa değeri, net kâr 2024/09, özkaynak (mn TL); üstü çizilenler dışarıda
    "Creditwest": (853, 125, 492), "Garanti": (7918, 1330, 2814), "İş Fin. Kir.": (7808, 1737, 7764),
    "Lider": (1675, 617, 1650), "Şeker": (787, 161, 608), "Ulusal": (2060, 881, 1459), "Vakıf": (5810, 1698, 5243),
}
FK_DAHIL, PDDD_DAHIL = ("Garanti", "İş Fin. Kir.", "Şeker", "Vakıf"), ("Creditwest", "Şeker", "Ulusal", "Vakıf")
YD_FK = [8.7, 8.7, 12.3, 12.5, 13.5, 15.2, 271.4, 28, 8.5, 12.8, 9.8, 14, 107.9, 25.4, 38.2, 14.5, 30.7, 8.4,
         13.3, 10.8, 49.3, 11.7, 17.4, 134.7, 15.4, 114.5, 28.1, 8.2]
YD_PDDD = [1.4, 2.1, 4, 1.6, 1.3, 6.6, 13, 2.4, 1.3, .9, 1.5, 1.3, 6.5, 4, 1.7, 1.2, 2.2, 1.7, 1.7, 2, 2.2, 5.2,
           5.4, 2.9, 1.5, 1.8, 5.1, 2.5, 2.5]
NK12, YILLAR = 1887490, range(2024, 2029)


def oranlar():
    ke, onceki = {}, 1.0
    for y in YILLAR:
        ke[y], onceki = KUMULE[y] / onceki - 1, KUMULE[y]
    return ke


def artik_getiri(acilis_ucreti=False, kumulatif_iskonto=False):
    """Varsayılan: raporun mekaniği. Bayraklar iki sapmayı tek tek düzeltir."""
    ke, t0 = oranlar(), (date(2024, 12, 31) - DEGERLEME).days / 365
    ozk, satir, toplam, uc_pd, carpim = OZK_2023, {}, 0.0, 0.0, 1.0
    for i, y in enumerate(YILLAR):
        acilis = ozk
        ozk += NET_KAR[y] - TEMETTU * NET_KAR[y - 1]  # temettü ertesi yıl ödenir
        ucret = ke[y] * (acilis if acilis_ucreti else ozk)
        artik = NET_KAR[y] - ucret
        uc = artik * (1 + G) / (ke[y] - G) if y == 2028 else 0.0
        carpim *= (1 + ke[y]) ** (t0 if i == 0 else 1)
        df = 1 / carpim if kumulatif_iskonto else (1 + ke[y]) ** -(t0 + i)
        satir[y] = dict(ozkaynak=ozk, maliyet=ucret, artik=artik, iskonto=df, pd=(artik + uc) * df)
        toplam += satir[y]["pd"]
        uc_pd += uc * df
    return dict(satir=satir, uc=uc, uc_pd=uc_pd, toplam=toplam, deger=OZK_2024_09 + toplam)


def ders_kitabi():
    """Aynı projeksiyon, temiz artık: 30.09.2024 özkaynağından başlar, 27.11.2024'e taşınır.

    Son çeyrek kârı, 2024 tahmini eksi 2023 sonu -> 30.09.2024 özkaynak artışıdır (temettü ve diğer
    kapsamlı gelir sıfır varsayımıyla yaklaşık). Temettü iskonto modeliyle eşitliği de döndürür.
    """
    ke, bas = oranlar(), date(2024, 9, 30)
    ozk, carpim, ri, temettu_pd = OZK_2024_09, 1.0, 0.0, 0.0
    for y in YILLAR:
        kar = NET_KAR[y] - (OZK_2024_09 - OZK_2023) if y == 2024 else NET_KAR[y]
        sure = (date(2024, 12, 31) - bas).days / 365 if y == 2024 else 1.0
        temettu = 0.0 if y == 2024 else TEMETTU * NET_KAR[y - 1]
        buyut = (1 + ke[y]) ** sure
        artik = kar - (buyut - 1) * ozk
        carpim *= buyut
        ri, temettu_pd, ozk = ri + artik / carpim, temettu_pd + temettu / carpim, ozk + kar - temettu
    uc_pd = artik * (1 + G) / (ke[2028] - G) / carpim
    tasi = (1 + ke[2024]) ** ((DEGERLEME - bas).days / 365)
    return (OZK_2024_09 + ri + uc_pd) * tasi, (temettu_pd + ozk / carpim + uc_pd) * tasi


def main():
    m, adim = artik_getiri(), []

    def ekle(ad, model, rapor, birim="bin TL"):
        adim.append(dict(adim=ad, model=round(model, 4), rapor=rapor, fark=round(model - rapor, 4), birim=birim))

    for y in YILLAR:
        for k, r in zip(("ozkaynak", "maliyet", "artik", "pd"), RAPOR[y]):
            ekle(f"{y} {k}", m["satir"][y][k], r)
    ekle("uç değer", m["uc"], RAPOR_UC)
    ekle("indirgenmiş artık getiri toplamı", m["toplam"], RAPOR_TOPLAM)
    ekle("artık getiri özkaynak değeri", m["deger"], RAPOR_DEGER)
    ekle("yurt içi F/K medyanı", median(YURT_ICI[k][0] / YURT_ICI[k][1] for k in FK_DAHIL), 4429220 / .5 / NK12, "x")
    ekle("yurt içi PD/DD medyanı", median(YURT_ICI[k][0] / YURT_ICI[k][2] for k in PDDD_DAHIL),
         1351830 / .25 / OZK_2024_09, "x")
    ekle("yurt içi büyümeye göre düzeltilmiş F/K (5,7 × 2,4)", 5.7 * 2.4, 6490920 / .25 / NK12, "x")
    ekle("yurt içi toplam (raporun ağırlıklı satırları)", 1351830 + 6490920 + 4429220, 12271970)
    ekle("yurt dışı F/K medyanı (basılı tablo)", median(YD_FK), 13180165 / .5 / NK12, "x")
    ekle("yurt dışı PD/DD medyanı (basılı tablo)", median(YD_PDDD), 3862158 / .5 / OZK_2024_09, "x")
    ekle("yurt dışı toplam (raporun ağırlıklı satırları)", 3862158 + 13180165, 17042323)
    pazar = (12271969890 + 17042322800) / 2
    ekle("pazar yaklaşımı", pazar, 14657146345, "TL")
    agirlikli = (14704186813 + pazar) / 2
    ekle("ağırlıklandırılmış değer", agirlikli, 14680666579, "TL")
    ekle("iskontolu değer", agirlikli * .8, 11744533263, "TL")
    ekle("halka arz fiyatı", round(agirlikli * .8 / PAY, 2), 46.98, "TL")
    ekle("halka arz büyüklüğü", 46.98 * 83333333, 3914999984, "TL")
    ekle("arz sonrası piyasa değeri", 46.98 * 333333333, 15659999984, "TL")

    # Uçtan uca: yalnız modelin kendi artık getiri değeri ve raporun pazar değeriyle
    uctan = (m["deger"] * 1000 + pazar) / 2 * .8 / PAY
    fark = dict(rapor_mekanigi=m["deger"])
    fark["acilis_ozkaynagi"] = artik_getiri(acilis_ucreti=True)["deger"]
    fark["kumulatif_iskonto"] = artik_getiri(kumulatif_iskonto=True)["deger"]
    fark["ders_kitabi"], ders_temettu = ders_kitabi()
    ri = {a["adim"]: a for a in adim}
    kabul = dict(
        artik_getiri_1e5=abs(ri["artık getiri özkaynak değeri"]["fark"]) / RAPOR_DEGER < 1e-5,
        ara_satirlar_1e4=all(abs(a["fark"]) / abs(a["rapor"]) < 1e-4 for a in adim[:21]),
        zincir_1_TL=all(abs(a["fark"]) < 1 for a in adim if a["birim"] == "TL"),
        uctan_uca_46_98=round(uctan, 2) == 46.98,
        ders_kitabi_temettu_esitligi=abs(fark["ders_kitabi"] - ders_temettu) < 1e-3)
    sonuc = dict(kabul=kabul, uctan_uca_fiyat=uctan, uc_deger_payi=m["uc_pd"] / m["deger"], adimlar=adim,
                 ozkaynak_maliyeti=oranlar(), mekanik_duyarlilik_bin_TL=fark)
    OUT.write_text(json.dumps(sonuc, ensure_ascii=False, indent=2), encoding="utf-8")
    for a in adim:
        print(f"{a['adim']:<52}{a['model']:>20,.4f}{a['rapor']:>20,.4f}{a['fark']:>14,.4f} {a['birim']}")
    print(kabul, f"uçtan uca {uctan:.4f} TL, uç değer payı {sonuc['uc_deger_payi']:.1%}")
    for k, v in fark.items():
        print(f"  {k:<20}{v:>16,.0f}  {v / m['deger'] - 1:+.1%}")


if __name__ == "__main__":
    main()
