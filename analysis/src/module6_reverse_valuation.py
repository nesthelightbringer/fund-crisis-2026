"""Modül 6, Aşama 2: DSTKF tersine değerleme (tasarım: MODULE6.md, bölüm 4). Tutarlar bin TL.

Betimleyicidir; fiyat hedefi veya yatırım tavsiyesi değildir.
"""
import csv
import json
from datetime import date
from pathlib import Path
from statistics import median

VERI = Path(__file__).resolve().parents[1] / "data" / "processed"
PAY, BILANCO, KESIM = 333_333_333, date(2026, 6, 30), date(2026, 9, 4)
YARIM = 184 / 365  # 30.06 -> 31.12.2026
NK26, NK27, NK28 = 4140922, 4942249, 7092072  # rapor tahminleri
ERP, G_IZGARA, TEMETTU = 0.055, (0.02, 0.05, 0.08, 0.11), 0.35
RAPOR_RF = (0.24025, 0.20061, 0.16767)  # kümülatif faktörlerden: 29,525 / 25,561 / 22,267 eksi 5,5
PATIKA = {
    "rapor": RAPOR_RF,
    "dusuk": tuple(x - 0.04 for x in RAPOR_RF),
    "piyasa": (0.3422,) * 3,
}
KATSAYI_SONUM = (1, .8, .6, .4, .2)


def oku(ad):
    with open(VERI / ad, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def yukle():
    s = {(r["kalem"], r["donem"]): float(r["deger_bin_tl"]) for r in oku("module6_company_inputs.csv")}
    f = {r["donem"]: (float(r["donem_net_kari_mn_tl"]) * 1e3, float(r["ozkaynak_mn_tl"]) * 1e3)
         for r in oku("module6_sector_factoring.csv")}
    w = {r["donem"]: (float(r["donem_net_kari_mn_tl"]) * 1e3, float(r["ozkaynak_mn_tl"]) * 1e3)
         for r in oku("module6_sector_wide.csv") if r["grup"].startswith("kalkinma")}
    fiyat = {r["tarih"]: float(r["kapanis_tl"]) for r in oku("module6_prices.csv")}
    k = "net_kar_konsolide"
    return dict(
        h1=s[k, "2026-06A"], ozk=s["ozkaynak_konsolide", "2026-06-30"],
        son12=s[k, "2025-12A"] - s[k, "2025-06A"] + s[k, "2026-06A"],
        sek12=f["2025-12"][0] - f["2025-06"][0] + f["2026-06"][0], sek_ozk=f["2026-06"][1],
        sek_buyume=f["2025-12"][0] / f["2024-12"][0] - 1,
        genis12=w["2025-12"][0] - w["2025-06"][0] + w["2026-06"][0], genis_ozk=w["2026-06"][1],
        ph_ozk=s["ozkaynak_konsolide", "2026-09-30"], ph_9a=s[k, "2026-09A"], ph_9a25=s[k, "2025-09A"],
        ph_sek12=f["2025-12"][0] - f["2025-09"][0] + f["2026-09"][0], k25=s[k, "2025-12A"], fiyat=fiyat)


# ---- dönem yapısı: (yıl payı, özkaynak maliyeti) listesi; kâr ve temettü matrahı çözüme göre kurulur ----
def donem_kisa(rf):
    ke = [x + ERP for x in rf]
    return [(YARIM, ke[0]), (1.0, ke[1]), (1.0, ke[2])], ke[2]


def donem_uzun(rf):
    ke = [x + ERP for x in rf]
    yil = lambda a, b: ((1 + a) * (1 + b)) ** .5 - 1
    return [(1.0, yil(ke[0], ke[1])), (1.0, yil(ke[1], ke[2]))] + [(1.0, ke[2])] * 8, ke[2]


def degerle(kar_fn, donem, ke_uc, g, ozk0, matrah0, temettu, sonum=False):
    """Artık getiri değeri (30.06.2026). kar_fn(i, pay, açılış özkaynağı) -> dönem kârı.

    matrah0: ikinci dönemde dağıtılacak kârın ilk dönem öncesi parçası (kısa ufukta ilk yarı kârı),
    uzun ufukta ilk yıl dağıtılan son 12 ay kârı.
    """
    B, c, ri, akis, acilis = ozk0, 1.0, 0.0, [], None
    uzun = len(donem) > 3
    onceki = matrah0
    for i, (pay, ke) in enumerate(donem):
        kar = kar_fn(i, pay, B)
        dag = temettu * onceki if (uzun or i > 0) else 0.0
        buyut = (1 + ke) ** pay
        c *= buyut
        ri += (kar - (buyut - 1) * B) / c
        acilis, B = B, B + kar - dag
        akis.append(dict(kar=kar, temettu=dag, ozkaynak=B, iskonto=1 / c, acilis=acilis))
        onceki = kar + (matrah0 if (not uzun and i == 0) else 0.0)
    roe = akis[-1]["kar"] / acilis
    artik1 = (roe - ke_uc) * B
    if sonum:
        uc = sum(w * artik1 * (1 + g) ** j / (1 + ke_uc) ** (j + 1) for j, w in enumerate(KATSAYI_SONUM))
    else:
        uc = artik1 / (ke_uc - g)
    return dict(deger=ozk0 + ri + uc / c, ozk0=ozk0, acik=ri, uc=uc / c, akis=akis, roe=roe, ozk_son=B)


def temettu_iskonto(m, ke_uc, g, yil=4000, sonum=False):
    """Bağımsız sınama: temettüler tek tek; uçta dağıtım = kâr - g x özkaynak, 4000 yıl açık toplam.

    Sönümlenen uçta özkaynak yine g ile büyür; kâr = ke x özkaynak + kalan artık getiri.
    """
    v = sum(a["temettu"] * a["iskonto"] for a in m["akis"])
    B, d = m["ozk_son"], m["akis"][-1]["iskonto"]
    for n in range(yil):
        d /= 1 + ke_uc
        w = 1.0 if not sonum else (KATSAYI_SONUM[n] if n < 5 else 0.0)
        v += (ke_uc + w * (m["roe"] - ke_uc) - g) * B * d
        B *= 1 + g
    return v


def coz(f, hedef, alt, ust, n=4000):
    """Tarama + ikiye bölme. Tek yön ve tek kök yoksa None ('çözüm yok')."""
    xs = [alt + (ust - alt) * i / n for i in range(n + 1)]
    ys = [f(x) for x in xs]
    if any(b <= a for a, b in zip(ys, ys[1:])) or not ys[0] < hedef < ys[-1]:
        return None
    i = next(i for i, y in enumerate(ys) if y >= hedef)
    a, b = xs[i - 1], xs[i]
    for _ in range(200):
        o = (a + b) / 2
        a, b = (o, b) if f(o) < hedef else (a, o)
    return (a + b) / 2


def kur(cozum, v, rf, g, temettu=TEMETTU, sonum=False, ozk=None):
    B0 = ozk or v["ozk"]
    if cozum == "S3":
        don, u = donem_uzun(rf)
        return lambda x: degerle(lambda i, p, B: v["son12"] * (1 + x) ** (i + 1), don, u, g, B0, v["son12"], temettu, sonum)
    don, u = donem_kisa(rf)
    if cozum == "S2":
        kar = lambda x: (lambda i, p, B: ((1 + x) ** p - 1) * B)
    else:
        kar = lambda x: (lambda i, p, B: x * (NK26 / 2, NK27, NK28)[i])
    return lambda x: degerle(kar(x), don, u, g, B0, v["h1"], temettu, sonum)


# Arama aralığı kilitli tasarımda yoktu; sonradan açıklanan uygulama tercihidir (MODULE6.md, E7).
ARALIK = {"S1": (0.0, 400.0), "S2": (0.0, 20.0), "S3": (-0.5, 5.0)}


def hucre(cozum, v, patika, g, fiyat=2320.0, gun=(KESIM - BILANCO).days, **kw):
    rf = PATIKA[patika]
    tasi = (1 + rf[0] + ERP) ** (gun / 365)
    pd = fiyat * PAY / 1e3
    m = kur(cozum, v, rf, g, **kw)
    x = coz(lambda z: m(z)["deger"] * tasi, pd, *ARALIK[cozum])
    h = dict(cozum=cozum, patika=patika, g=g, fiyat=fiyat)
    if x is None:
        return dict(h, durum="çözüm yok")
    s, u = m(x), rf[2] + ERP
    if cozum == "S3":
        buy = ((1 + rf[0]) * (1 + rf[1])) ** .5 * ((1 + rf[1]) * (1 + rf[2])) ** .5 * (1 + rf[2]) ** 8
    else:
        buy = (1 + rf[0]) ** .5 * (1 + rf[1]) * (1 + rf[2])
    kar, B = s["akis"][-1]["kar"], s["akis"][-1]["acilis"]
    toplam = s["deger"]
    h.update(durum="çözüldü", x=x, gereken_kar=kar, gereken_ozkaynak=s["ozk_son"], son_roe=s["roe"],
             ilk_uc_yil_kar_buyumesi=s["roe"] * s["ozk_son"] / kar - 1,
             kar_son12_kati=kar / v["son12"], sektor_buyume_carpani=buy,
             oran_a_sabit=kar / v["sek12"], oran_b=kar / (v["sek12"] * buy),
             oran_b_genis=kar / ((v["sek12"] + v["genis12"]) * buy),
             oran_c=None if cozum == "S3" else kar / (v["sek12"] * (1 + v["sek_buyume"]) ** 2.5),
             # Sonradan eklenen betimleme (E3'ün etkisi); K9'a girmez
             oran_b_ilk_uc_yil=s["roe"] * s["ozk_son"] / (v["sek12"] * buy * (1 + rf[2])),
             ozkaynak_sektor_kati_sabit=s["ozk_son"] / v["sek_ozk"],
             ozkaynak_genis_kati_sabit=s["ozk_son"] / (v["sek_ozk"] + v["genis_ozk"]),
             ozkaynak_sektor_kati=s["ozk_son"] / (v["sek_ozk"] * buy),
             ozkaynak_genis_kati=s["ozk_son"] / ((v["sek_ozk"] + v["genis_ozk"]) * buy),
             pay_baslangic=s["ozk0"] / toplam, pay_acik=s["acik"] / toplam, pay_uc=s["uc"] / toplam,
             geri_fiyat_farki_tl=abs(toplam * tasi - pd) * 1e3 / PAY,
             tio_goreli_fark=abs(temettu_iskonto(s, u, g, sonum=kw.get("sonum", False)) / toplam - 1))
    return h


def rapor_mekanigi_k(v, g=0.02):
    """Ek: raporun kendi mekaniği, S1 patikası, ana hücre (E6)."""
    ke = [x + ERP for x in PATIKA["rapor"]]

    def f(k):
        B, onceki, top = v["ozk"], v["h1"], 0.0
        for i, nk in enumerate((NK26 / 2, NK27, NK28)):
            kar = k * nk
            B += kar - (TEMETTU * onceki if i else 0.0)
            onceki = kar + (v["h1"] if i == 0 else 0.0)
            artik = kar - (((1 + ke[0]) ** YARIM - 1) if i == 0 else ke[i]) * B
            uc = artik * (1 + g) / (ke[i] - g) if i == 2 else 0.0
            top += (artik + uc) * (1 + ke[i]) ** -(118 / 365 + i)
        return v["ozk"] + top
    k = coz(f, 2320 * PAY / 1e3, 0.0, 400.0)
    return dict(k=k, gereken_kar_2028=None if k is None else k * NK28)


def tek_kok(cozum, v, h, **kw):
    """Denetim 4: bağımsız tarama; değer aralıkta artan ve hedefi tam bir kez kesiyor mu?"""
    rf = PATIKA[h["patika"]]
    m = kur(cozum, v, rf, h["g"], **kw)
    gun = {2320.0: 66, 2081.0: 62, 1992.0: 27}[h["fiyat"]]
    hedef = h["fiyat"] * PAY / 1e3 / (1 + rf[0] + ERP) ** (gun / 365)
    alt, ust = ARALIK[cozum]
    y = [m(alt + (ust - alt) * i / 997)["deger"] for i in range(998)]
    return all(b > a for a, b in zip(y, y[1:])) and sum((a < hedef) != (b < hedef) for a, b in zip(y, y[1:])) == 1


def ozet(H, alan):
    x = [h[alan] for h in H if h["durum"] == "çözüldü"]
    return dict(min=min(x), medyan=median(x), max=max(x), n=len(x)) if x else None


def etiket(H, alan):
    if any(h["durum"] != "çözüldü" for h in H):
        coz_ = [h for h in H if h["durum"] == "çözüldü"]
        n = sum(h[alan] >= 1 for h in coz_)
        return f"varsayıma bağlı ({n} aşıyor, {len(coz_) - n} aşmıyor, {len(H) - len(coz_)} çözüm yok)"
    n = sum(h[alan] >= 1 for h in H)
    return ("ızgaranın tamamında aşıyor" if n == len(H) else "aşmıyor" if n == 0
            else f"varsayıma bağlı ({n}/{len(H)} hücrede aşıyor)")


def main():
    v = yukle()
    H = {c: [hucre(c, v, p, g) for p in PATIKA for g in G_IZGARA] for c in ("S2", "S3", "S1")}
    ana = {c: next(h for h in H[c] if h["patika"] == "rapor" and h["g"] == .02) for c in H}
    tek = {}
    for c in ("S2", "S3"):
        tek[c] = {
            "temettu_0": hucre(c, v, "rapor", .02, temettu=0.0), "temettu_70": hucre(c, v, "rapor", .02, temettu=.7),
            "sonumlenen_uc": hucre(c, v, "rapor", .02, sonum=True),
            "fiyat_31_agustos": hucre(c, v, "rapor", .02, fiyat=v["fiyat"]["2026-08-31"], gun=62),
            "fiyat_27_temmuz": hucre(c, v, "rapor", .02, fiyat=v["fiyat"]["2026-07-27"], gun=27)}
    # Denetim 4'e takılan hücre: yalnız büyümenin >= 0 olduğu bölgede bilgi amaçlı kök. Hücre çözümsüz kalır.
    m0 = kur("S3", v, PATIKA["rapor"], .02, temettu=0.0)
    t0 = (1 + PATIKA["rapor"][0] + ERP) ** (66 / 365)
    x0 = coz(lambda z: m0(z)["deger"] * t0, 2320 * PAY / 1e3, 0.0, 5.0)
    kar0 = m0(x0)["akis"][-1]["kar"]
    tek["S3"]["temettu_0"]["not"] = dict(
        neden="değer, kârın yılda yaklaşık %38'den hızlı küçüldüğü bölgede tek yönlü değil",
        negatif_olmayan_bolgede_kok=x0, oran_b=kar0 / (v["sek12"] * ana["S3"]["sektor_buyume_carpani"]))
    # Sonuç görüldükten sonra (denetçi önerisi): bütün ızgara sönümlenen uçla. K9 etiketini değiştirmez.
    HS = {c: [hucre(c, v, p, g, sonum=True) for p in PATIKA for g in G_IZGARA] for c in ("S2", "S3")}
    sonum = {c: {a: dict(ozet(HS[c], a), etiket=etiket(HS[c], a)) for a in ("oran_b", "oran_b_genis")} for c in HS}
    # S4: rapor kârları (k = 1), serbest g
    rf = PATIKA["rapor"]
    tasi = (1 + rf[0] + ERP) ** (66 / 365)
    s4 = lambda g: kur("S1", v, rf, g)(1.0)["deger"] * tasi
    m4 = kur("S1", v, rf, .02)(1.0)
    pd = 2320 * PAY / 1e3
    g4 = coz(s4, pd, -0.1, rf[2] + ERP - 1e-6)
    S4 = dict(g_kok=g4, deger_g_yuzde2=s4(.02), pay_basina_tl_g_yuzde2=s4(.02) * 1e3 / PAY,
              paylar_g_yuzde2={k: m4[a] / m4["deger"] for k, a in (("baslangic", "ozk0"), ("acik", "acik"), ("uc", "uc"))},
              durum="çözüm yok" if g4 is None else ("anlamlı çözüm yok (g > %11,14)" if g4 > .1114 else "çözüldü"))
    ozk9, son12_9 = v["ph_ozk"], v["k25"] - v["ph_9a25"] + v["ph_9a"]
    pd9 = v["fiyat"]["2026-11-09"] * PAY / 1e3
    carpan = dict(
        piyasa_degeri=pd, fk_4_7_gereken_kar=pd / 4.7, fk_4_7_sektor_kati=pd / 4.7 / v["sek12"],
        pddd_1_4_gereken_ozkaynak=pd / 1.4, pddd_1_4_sektor_kati=pd / 1.4 / v["sek_ozk"],
        haziran_pddd=pd / v["ozk"], haziran_fk_son12=pd / v["son12"], haziran_fk_yilliklandirilmis_ilk_yari=pd / (2 * v["h1"]),
        eylul_pddd_slayt=pd / ozk9, eylul_fk_slayt=pd / (v["ph_9a"] * 4 / 3),
        piyasa_degeri_sektor_son12_kati=pd / v["sek12"])
    posthoc = dict(kapanis_2026_11_09=v["fiyat"]["2026-11-09"], piyasa_degeri=pd9, pddd=pd9 / ozk9,
                   son12_kar_2026_09=son12_9, fk_son12=pd9 / son12_9, sektor_son12_2026_09=v["ph_sek12"],
                   dusus_4_eylul_9_kasim=v["fiyat"]["2026-11-09"] / 2320 - 1)
    tum = [h for c in H for h in H[c]] + [h for c in tek for h in tek[c].values()]
    c_ = [h for h in tum if h["durum"] == "çözüldü"]
    rep = json.loads((VERI / "module6_reproduction.json").read_text(encoding="utf-8"))
    # Denetim 5: ana rollü ve son 12 ay hesabına giren bütün satırlar. Tarihi belgelenemeyen satır ancak dönemi
    # kesimden en az 180 gün önce bitmişse geçer ve ayrıca listelenir (BDDK gecikmesi yaklaşık 40 gün).
    satir = [("sirket " + r["kalem"] + " " + r["donem"], r["kap_yayim_tarihi"][:10], r["donem"])
             for r in oku("module6_company_inputs.csv") if r["rol"] == "ana"]
    for ad in ("module6_sector_factoring.csv", "module6_sector_wide.csv"):
        satir += [(r.get("grup", "faktoring") + " " + r["donem"], r["yayim_tarihi"], r["donem"])
                  for r in oku(ad) if r["rol"].startswith("ana") or r["rol"].startswith("ikincil")]
    belgesiz = [x[0] for x in satir if not x[1]]
    eski = lambda d: (KESIM - date(int(d[:4]), int(d[5:7]), 28)).days >= 180
    tarih_ok = all(x[1] <= KESIM.isoformat() if x[1] else eski(x[2]) for x in satir)
    ek = {"temettu_0": dict(temettu=0.0), "temettu_70": dict(temettu=.7), "sonumlenen_uc": dict(sonum=True)}
    tekil = [(h, tek_kok(c, v, h)) for c in H for h in H[c]] + \
            [(h, tek_kok(c, v, h, **ek.get(k, {}))) for c in tek for k, h in tek[c].items()]
    kabul = dict(
        yeniden_uretim_kapisi=all(rep["kabul"].values()),
        temettu_iskonto_esitligi=all(h["tio_goreli_fark"] < 1e-9 for h in c_),
        hedef_1_TL_icinde=all(h["geri_fiyat_farki_tl"] < 1 for h in c_),
        tek_yon_tek_kok=all((h["durum"] == "çözüldü") == t for h, t in tekil),
        yayim_tarihi_kesimden_once=tarih_ok,
        uc_paylari_1e=all(abs(h["pay_baslangic"] + h["pay_acik"] + h["pay_uc"] - 1) < 1e-9 for h in c_))
    kabul["tumu_gecti"] = all(kabul.values())
    alan = ("x", "gereken_kar", "oran_a_sabit", "oran_b", "oran_b_genis", "ozkaynak_sektor_kati", "ozkaynak_genis_kati",
            "ozkaynak_sektor_kati_sabit", "ozkaynak_genis_kati_sabit",
            "pay_baslangic", "pay_acik", "pay_uc",
            "ilk_uc_yil_kar_buyumesi", "oran_b_ilk_uc_yil", "kar_son12_kati", "sektor_buyume_carpani")
    out = dict(
        acceptance_checks=kabul,
        denetim_sapmalari=dict(en_buyuk_fiyat_farki_tl=max(h["geri_fiyat_farki_tl"] for h in c_),
                               en_buyuk_tio_goreli_fark=max(h["tio_goreli_fark"] for h in c_),
                               yayim_tarihi_belgesiz=belgesiz), birim="bin TL", cozumsuz_hucre=sum(h["durum"] != "çözüldü" for h in tum),
        girdiler={k: x for k, x in v.items() if not k.startswith("ph_")},
        k9_etiket={c: dict(faktoring=etiket(H[c], "oran_b"), genis=etiket(H[c], "oran_b_genis")) for c in ("S2", "S3")},
        ozet={c: {a: ozet(H[c], a) for a in alan + (() if c == "S3" else ("oran_c",))} for c in H},
        ana_hucre=ana, izgara=H, tek_tek=tek, sonradan_sonumlu_izgara=sonum, S4=S4, rapor_mekanigi=rapor_mekanigi_k(v), carpan=carpan, posthoc=posthoc)
    (VERI / "module6_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(kabul); print(out["k9_etiket"], "çözümsüz", out["cozumsuz_hucre"])
    print(out["denetim_sapmalari"], sonum)


if __name__ == "__main__":
    main()
