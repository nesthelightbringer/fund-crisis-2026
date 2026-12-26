"""Modül 4, Aşama 2: etiketler (K5-K7), betimleyici ölçüler (K8-K11) ve kabul denetimleri. Girdi: module4_run.py ara sonuçları.

Hedef etiketi yalnız kontrol oranlarıyla birlikte yazılır (denetim 5): `etiketle` oranlar olmadan çalışmaz.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from module4_data_audit import BAS, HEDEF, KIYAS, KOMSU, SON, oku, pencere_basi, tam, uzaklik
from module4_lppls import PENCERE, uyum
from module4_psy import bsadf, donemler, r0_pencere
from module4_run import CIKTI, EN_KISA, IZGARA, TOHUM, is_hedef, seri, tablo

KILIT_SHA = "d9b899e3fbe4cb99"
HEPSI = HEDEF + KIYAS


def yukle(ara, ad):
    return {z["ad"]: z for z in map(json.loads, (ara / f"{ad}.jsonl").read_text(encoding="utf-8").splitlines())}


def holm(p):
    s, en, m = sorted(p, key=p.get), 0.0, len(p)
    o = {}
    for i, k in enumerate(s):
        en = max(en, min(1.0, (m - i) * p[k]))
        o[k] = en
    return o


def kapilar(s, pA):
    return dict(A=bool(pA < 0.05), B=bool(s["pB"] < 0.05), C=bool(s["pC"] < 0.05))


def etiketle(g, D, oran):
    """K5 tablosu. `oran` (kontrol oranları) zorunludur."""
    assert oran and all(q in oran for q in ("eslesen", "evren", "halka_arz")), "kontrol oranı olmadan etiket yazılmaz"
    if not g["A"]:
        e = "Patlayıcı davranış gösterilemedi"
    elif not g["B"]:
        e = "Güçlü yükseliş; fiyat limitinin etkisinden ayırt edilemiyor"
    elif not g["C"]:
        e = "Güçlü yükseliş; sabit bir sürüklenmeden ayırt edilemiyor"
    else:
        e = "Patlayıcı fiyat davranışı" + (" ve kontrollerden ayrışıyor" if D else ", ama dönemin genelinden ayrışmıyor")
    return e + ("; bu dönemde test zayıf ayırt ediyor" if oran["evren"]["ABC"] > 0.20 else "")


# ---------- betimleyici ----------

def ay_sonu(ar, rng, son_ay=None, B=10000):
    """ar: göreli log getiri, takvim indeksli. (i) son seans - taban, (ii) son seans - ertesi seans."""
    ar = ar.dropna()
    ay = ar.index.to_period("M")
    v, n = ar.to_numpy(), len(ar)
    ilk = np.r_[False, ay[1:] != ay[:-1]]
    son = np.r_[ay[1:] != ay[:-1], True]                # son gözlem ay sonudur (31.08.2026)
    gr = [np.flatnonzero(ay == a) for a in ay.unique() if son_ay is None or a <= pd.Period(son_ay)]
    kul = np.zeros(n, bool)
    kul[np.concatenate(gr)] = True
    es = np.array([g[-1] for g in gr])
    taban_t, taban_n = v[kul & ~ilk & ~son].sum(), (kul & ~ilk & ~son).sum()
    i = v[es].mean() - taban_t / taban_n
    # permütasyon: her aydan bir seans; taban, seçilen günler dışındaki (ay ilk seansı hariç) günler
    sec = np.stack([rng.choice(g, B) for g in gr], 1)
    aday = kul & ~ilk
    T, N = v[aday].sum(), aday.sum()
    ic = aday[sec]
    pi = v[sec].mean(1) - (T - (v[sec] * ic).sum(1)) / (N - ic.sum(1))
    gr2 = [g[g + 1 < n] for g in gr if g[-1] + 1 < n]
    es2 = np.array([g[-1] for g in gr2])
    fark = v[:-1] - v[1:]
    sec2 = np.stack([rng.choice(g, B) for g in gr2], 1)
    pii = fark[sec2].mean(1)
    ii = fark[es2].mean()
    cey = es[[ar.index[e].month % 3 == 0 for e in es]]
    q = lambda e, p: dict(etki=float(e), p=float((1 + (p >= e).sum()) / (B + 1)), aralik90=np.quantile(p, (.05, .95)).tolist())
    return dict(ay=len(gr), son_gun=q(i, pi), son_eksi_ertesi=q(ii, pii) | dict(ay=len(gr2)),
                ceyrek=dict(n=len(cey), etki=float(v[cey].mean() - taban_t / taban_n)))


def fiyat_hacim(x):
    x = x[x.hacim > 0]
    dv, am = x.hacim / x.pd, x.r.abs() / (x.hacim / 1e9)
    f = lambda s: float(np.log(s.tail(60).median() / s.head(60).median()))
    return dict(devir_ilk=float(dv.head(60).median()), devir_son=float(dv.tail(60).median()), devir_log=f(dv),
                amihud_ilk=float(am.head(60).median()), amihud_son=float(am.tail(60).median()), amihud_log=f(am))


def gece_gun(x, t):
    """Açılış ham fiyattır; düzeltme çarpanıyla ölçeklenir, kapanış resmî (İş Yatırım) kapanıştır."""
    t = t.set_index("tarih").acilis.reindex(x.index)
    ac = t * x.kapanis_d / x.kapanis
    gece, gun = np.log(ac / x.kapanis_d.shift()), np.log(x.kapanis_d / ac)
    m = gece.notna() & gun.notna()
    m &= t.index > t.first_valid_index()                # ilk gün: gecesi dönem dışından başlar
    gece, gun = gece[m], gun[m]
    if len(gece) < 50:
        return None
    tb = gece < np.log(0.9055)
    return dict(taban_acilis=dict(gece=int(tb.sum()), toplam=float(gece[tb].sum())), gece_sayisi=int(len(gece)), varyans_orani=float(gece.var() / gun.var()), gece_toplam=float(gece.sum()), gun_toplam=float(gun.sum()))


def yuzdelik(v, dizi):
    dizi = np.asarray([z for z in dizi if z is not None and np.isfinite(z)])
    return dict(deger=v, kontrol_medyan=float(np.median(dizi)), yuzdelik=float((dizi < v).mean()), n=len(dizi))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", type=Path, required=True)
    ap.add_argument("--tick", type=Path, required=True)
    ap.add_argument("--ara", type=Path, required=True)
    a = ap.parse_args()
    H = tablo(a.panel)
    K = pd.read_csv(CIKTI / "module4_controls.csv", parse_dates=["pencere_basi"])
    bas = {k: pencere_basi(H[k].reset_index()) for k in HEPSI}
    KA, KC, L, HD, DY = (yukle(a.ara, n) for n in ("kontrol_a", "kontrol_c", "limit", "hedef", "duyarlilik"))

    # Kontroller: B, limit payı ızgarasında p'nin doğrusal ara değeri; T en yakın ızgara
    satir = []
    for n, z in KA.items():
        kod, b = n.split("|")
        _, pay = seri(H[kod], pd.Timestamp(b))
        s = z["s"]["10"]
        T = 385 if abs(z["T"] - 385) < abs(z["T"] - 493) else 493
        izg = [L[f"{T}|{q}"] for q in IZGARA]
        ps = [(1 + len(g["S"]) - np.searchsorted(g["S"], s["S"], "left")) / (len(g["S"]) + 1) for g in izg]
        gp = np.maximum.accumulate([g["gercek_pay"] for g in izg])
        pB = float(np.interp(pay, gp, ps))
        satir.append(dict(kod=kod, pencere_basi=b, T=z["T"], limit_payi=pay, S10=s["S"], pA=s["p"], Z=s["Z"], pB=pB,
                          pC=KC[n]["s"]["10"]["p"] if n in KC else np.nan, GSADF=z["s"]["1"]["S"], p_GSADF=z["s"]["1"]["p"]))
    R = pd.DataFrame(satir)
    R["A"] = R.pA < 0.05
    R["ABC"] = R.A & (R.pB < 0.05) & (R.pC < 0.05)
    assert R.pC[R.A].notna().all()
    R.to_csv(CIKTI / "module4_control_results.csv", index=False, float_format="%.5f")
    M = K.merge(R.assign(pencere_basi=pd.to_datetime(R.pencere_basi)), on=["kod", "pencere_basi"], validate="many_to_one")
    kume = {k: g for k, g in M.groupby("kume")}
    ev = lambda k: kume["evren_DSTKF" if k == "DSTKF" else "evren_ortak"]
    oz = lambda g: dict(n=len(g), A=round(float(g.A.mean()), 4), ABC=round(float(g.ABC.mean()), 4), ABC_sayi=int(g.ABC.sum()),
                        A_ve_B=round(float((g.A & (g.pB < 0.05)).mean()), 4), GSADF=round(float((g.p_GSADF < 0.05).mean()), 4))

    # Hedefler
    ana = {k: HD[f"{k}|ana"] for k in HEPSI}
    pH = lambda d, g="10": holm({k: d[k]["s"][g]["pA"] for k in HEDEF})

    # Fonlu duyarlılığı: her hedefin kendi penceresinde, 30 komşu fonlu hisseler elenmeden yeniden seçilir
    HT = {k: x.reset_index() for k, x in H.items()}
    takvim = np.unique(np.concatenate([x.tarih.to_numpy() for x in HT.values()]))
    bozuk = set(json.loads((CIKTI / "module4_data_audit.json").read_text(encoding="utf-8"))["kontrol"]["bozuk_seri"])
    ZF = R.assign(ad=R.kod + "|" + R.pencere_basi.astype(str)).set_index("ad").Z.to_dict() | {n: z["s"]["10"]["Z"] for n, z in yukle(a.ara, "fonlu_dstkf").items()}

    def fonlu_dahil(k):
        fon = [c for c in kume["fonlu"].kod if tam(HT[c], bas[k], takvim) and pencere_basi(HT[c]) <= bas[k]]
        u = uzaklik(HT, k, bas[k], takvim, bozuk)[0].drop(HEPSI, errors="ignore").nsmallest(KOMSU)
        cer = lambda kod: pd.DataFrame(dict(kod=kod, Z=[ZF[f"{c}|{bas[k].date()}"] for c in kod]))
        return cer(list(u.index)), pd.concat([ev(k)[["kod", "Z"]], cer(fon)]), fon

    def D_kapisi(k, fonlu=False):
        z = ana[k]["s"]["10"]["Z"]
        o = {}
        es, evr = kume[f"eslesen_{k}"], ev(k)
        if fonlu:
            es, evr, fon = fonlu_dahil(k)
            o["komsuya_giren_fonlu"] = sorted(set(es.kod) & set(fon))
        for ad, g, esik in (("eslesen", es, 0.10), ("evren", evr, 0.05)):
            u = int((g.Z >= z).sum())
            o[ad] = dict(ustunde=u, n=len(g), sira=round((1 + u) / (len(g) + 1), 4), gecti=bool((1 + u) / (len(g) + 1) <= esik))
        return o | dict(gecti=o["eslesen"]["gecti"] and o["evren"]["gecti"])

    B_ = pd.read_csv(CIKTI / "module4_bsadf_targets.csv", parse_dates=["tarih"])
    h, h2, hn = pH(ana), pH({k: HD[f"{k}|tohum2"] for k in HEPSI}), pH({k: HD[f"{k}|nominal"] for k in HEPSI})
    J = dict(tasarim="MODULE4.md K1-K13", tohum=TOHUM, hisseler={}, kontrol={k: oz(g) for k, g in kume.items()})
    for k in HEPSI:
        s, birincil = ana[k]["s"]["10"], k in HEDEF
        pA = lambda d, hh: hh[k] if birincil else d["s"]["10"]["pA"]
        g, g2 = kapilar(s, pA(ana[k], h)), kapilar(HD[f"{k}|tohum2"]["s"]["10"], pA(HD[f"{k}|tohum2"], h2))
        nom = HD[f"{k}|nominal"]
        D = D_kapisi(k)
        oran = dict(eslesen=oz(kume[f"eslesen_{k}"]), evren=oz(ev(k)), halka_arz=oz(kume["halka_arz"]))
        o = dict(rol="birincil" if birincil else "kıyas", T=ana[k]["T"], w0=ana[k]["w0"], limit_payi=ana[k]["limit_payi"],
                 S10=s | dict(pA_holm=h.get(k)), GSADF=ana[k]["s"]["1"], kapi=g | dict(D=D["gecti"]), D=D,
                 D_fonlu_dahil=D_kapisi(k, True), kontrol_orani=oran, etiket=etiketle(g, D["gecti"], oran), sinirda=g != g2,
                 tohum2=dict(pA=HD[f"{k}|tohum2"]["s"]["10"]["pA"], pB=HD[f"{k}|tohum2"]["s"]["10"]["pB"], pC=HD[f"{k}|tohum2"]["s"]["10"]["pC"], kapi=g2),
                 nominal=dict(pA=nom["s"]["10"]["pA"], pA_holm=hn.get(k), pB=nom["s"]["10"]["pB"], pC=nom["s"]["10"]["pC"], A=bool(pA(nom, hn) < 0.05)))
        x = B_[B_.kod == k].reset_index(drop=True)
        if all(g.values()):
            esik = max(s["q95A"], s["q95B"])
            dn = donemler(x.bsadf.to_numpy(), esik, EN_KISA)
            o["tarih"] = dict(esik=esik, donemler=[dict(asim_basi=str(x.tarih[b].date()), onay=str(x.tarih[b + 9].date()), bitis=str(x.tarih[e].date()),
                              seans=e - b + 1, pencere_sonunda_suruyor=bool(e == len(x) - 1)) for b, e in dn])
        J["hisseler"][k] = o

    # Duyarlılık (K12): kapılar, birincil ailede Holm
    J["duyarlilik"] = {}
    for v in sorted({n.split("|")[1] for n in DY}):
        for gun in {"3_sure_5_20": ("5", "20")}.get(v, ("2",) if "haftalik" in v else ("10",)):
            d = {k: DY[f"{k}|{v}"] for k in HEPSI if f"{k}|{v}" in DY}
            # bu varyantta koşulmayan birincil hissede ana sonuç kullanılır (Holm ailesi hep üç)
            hh = holm({k: d[k]["s"][gun]["pA"] if k in d else ana[k]["s"]["10"]["pA"] for k in HEDEF})
            J["duyarlilik"][v if len(gun) == 0 or v != "3_sure_5_20" else f"3_sure_{gun}"] = {
                k: dict(pA=z["s"][gun]["pA"], pA_karar=hh.get(k, z["s"][gun]["pA"]), pB=z["s"][gun]["pB"], pC=z["s"][gun]["pC"],
                        kapi=(kp := kapilar(z["s"][gun], hh.get(k, z["s"][gun]["pA"]))),
                        etiketi_degistirir=etiketle(kp, True, J["hisseler"][k]["kontrol_orani"]) !=
                        etiketle({q: J["hisseler"][k]["kapi"][q] for q in "ABC"}, True, J["hisseler"][k]["kontrol_orani"])) for k, z in d.items()}

    # K8 ay sonu: pencerenin ilk seansının getirisi önceki seanstan geldiği için dışarıda
    # (göreli serinin farkı: hacimsiz günden sonra hisse ve endeks aynı aralığı kapsar)
    fark_g = lambda x, b: seri(x, pd.Timestamp(b))[0].diff().iloc[1:]
    AR = {k: fark_g(x, b) for k, x, b in
          [(k, H[k], bas[k]) for k in HEPSI] + [(c, H[c], b) for c, b in K[K.kume.str.startswith("eslesen")].sort_values("pencere_basi").drop_duplicates("kod")[["kod", "pencere_basi"]].itertuples(index=False)]}
    rng = np.random.default_rng([TOHUM, 8])
    havuz = pd.concat([AR[k] for k in HEPSI], axis=1, sort=True).mean(axis=1)
    J["ay_sonu"] = {ad: {k: ay_sonu(AR[k], rng, m) for k in HEPSI} | {"havuz": ay_sonu(havuz, rng, m)} for ad, m in (("ana", None), ("agustos_2026_haric", "2026-07"))}
    for k in HEPSI:
        c = K[K.kume == f"eslesen_{k}"]
        z = [ay_sonu(fark_g(H[q], bas[k]), rng, B=10) for q in c.kod]
        for m in ("son_gun", "son_eksi_ertesi"):
            J["ay_sonu"]["ana"][k][m]["kontrol"] = yuzdelik(J["ay_sonu"]["ana"][k][m]["etki"], [q[m]["etki"] for q in z])
    kh = pd.concat([AR[c] for c in K[K.kume.str.startswith("eslesen")].kod.unique()], axis=1, sort=True).mean(axis=1)
    J["ay_sonu"]["ana"]["kontrol_havuzu"] = ay_sonu(kh, rng)

    J["ay_sonu"]["trhol_0309_haric"] = ay_sonu(AR["TRHOL"].drop(pd.Timestamp("2025-09-03")), rng)

    # K9, K10, K11 ve metinde geçen betimleyici sayılar
    J["betim"] = {}
    for k in HEPSI:
        x = H[k][(H[k].index >= bas[k]) & (H[k].hacim > 0)]
        t = x.r > 0.0945
        g = (~t).cumsum()[t]
        zin = sorted(({"seans": len(i), "bas": str(i.index[0].date()), "bitis": str(i.index[-1].date())} for _, i in g.groupby(g)), key=lambda z: -z["seans"])[:3]
        lg = B_[B_.kod == k].set_index("tarih").goreli_log
        m = B_[B_.kod == k].set_index("tarih").bsadf.rolling(EN_KISA).min()
        e = m.index.get_loc(m.idxmax())
        J["betim"][k] = dict(kat_nominal=float(x.kapanis_d.iloc[-1] / x.kapanis_d.iloc[0]), kat_goreli=float(np.exp(lg.iloc[-1] - lg.iloc[0])), tavan_zinciri=zin,
                             S10_penceresi=[str(m.index[e - EN_KISA + 1].date()), str(m.index[e].date())])
    tick = {k: x for k, x in pd.read_parquet(a.tick, columns=["ticker", "tarih", "acilis"]).groupby("ticker")}
    J["fiyat_hacim"], J["gece_gun"], J["lppls"] = {}, {}, {}
    for k in HEPSI:
        c = K[K.kume == f"eslesen_{k}"].kod
        w = lambda q: H[q][H[q].index >= bas[k]]
        f, fc = fiyat_hacim(w(k)), [fiyat_hacim(w(q)) for q in c]
        J["fiyat_hacim"][k] = f | dict(devir_kontrol=yuzdelik(f["devir_log"], [q["devir_log"] for q in fc]),
                                       amihud_kontrol=yuzdelik(f["amihud_log"], [q["amihud_log"] for q in fc]))
        g, gc = gece_gun(w(k), tick[k]), [gece_gun(w(q), tick[q]) for q in c if q in tick]
        J["gece_gun"][k] = g | dict(varyans_kontrol=yuzdelik(g["varyans_orani"], [q["varyans_orani"] for q in gc if q]),
                                    gece_toplam_kontrol=yuzdelik(g["gece_toplam"], [q["gece_toplam"] for q in gc if q]),
                                    gun_toplam_kontrol=yuzdelik(g["gun_toplam"], [q["gun_toplam"] for q in gc if q]))
        Y = [seri(H[q], bas[k])[0].to_numpy() for q in [k, *c]]
        U = [uyum(np.stack([y[-n:] for y in Y]), n) for n in PENCERE]
        nit = np.array([[o["nitelikli"] for o in u] for u in U])
        J["lppls"][k] = dict(nitelikli_pencere=int(nit[:, 0].sum()), pencere=len(PENCERE), tc_seans=[u[0]["tc"] for u in U],
                             tc_nitelikli=[u[0]["tc"] for u in U if u[0]["nitelikli"]], tc_sinirda=int(sum(u[0]["tc_sinirda"] for u in U)),
                             kontrol_ortalama_pay=float(nit[:, 1:].mean()), kontrol_en_az_bir=float(nit[:, 1:].any(0).mean()))

    # Kabul denetimleri
    rng = np.random.default_rng([TOHUM, 50])

    def dogrudan(y):
        dy = np.diff(y)
        X = np.column_stack([np.ones(len(dy) - 1), y[1:-1], dy[:-1]])
        b, *_ = np.linalg.lstsq(X, dy[1:], rcond=None)
        r = dy[1:] - X @ b
        return b[1] / np.sqrt(r @ r / (len(r) - 3) * np.linalg.inv(X.T @ X)[1, 1])
    fark = 0.0
    for _ in range(50):
        x = B_[B_.kod == rng.choice(HEPSI)]
        y, w = seri(H[x.kod.iloc[0]], bas[x.kod.iloc[0]])[0].to_numpy(), r0_pencere(len(x))
        e = int(rng.integers(w - 1, len(y)))
        fark = max(fark, abs(bsadf(y, w)[0, e] - max(dogrudan(y[q:e + 1]) for q in range(e - w + 2))))
    ham = pd.read_parquet(a.panel, filters=[("tarih", ">=", pd.Timestamp("2024-05-01"))])
    m = ham.tarih > SON
    for q in ("kapanis", "kapanis_d", "min", "max", "hacim", "pd", "sermaye", "xu100"):
        ham.loc[m, q] = rng.lognormal(3, 2, int(m.sum()))
    with tempfile.TemporaryDirectory() as t:
        ham.to_parquet(Path(t) / "p.parquet")
        a1, a2 = oku(a.panel)[0].drop(columns="ilk"), oku(Path(t) / "p.parquet")[0].drop(columns="ilk")
    sha = hashlib.sha256((CIKTI / "module4_controls.csv").read_bytes()).hexdigest()
    with ProcessPoolExecutor(len(HEPSI)) as ex:
        G = {k: ex.submit(is_hedef, f"{k}|ana", (s := seri(H[k], bas[k]))[0].to_numpy(), s[1]) for k in HEPSI}
        tekrar = all(g.result()["s"] == ana[k]["s"] for k, g in G.items())
    pay_fark = max(abs(z["limit_payi"] - z["h0_limit_payi"]) for z in ana.values())
    C = dict(bsadf_ols_en_buyuk_fark=fark, bsadf_ols=bool(fark < 1e-8), kesim_sizintisi_yok=bool(a1.equals(a2) and int(m.sum()) > 0), bozulan_satir=int(m.sum()),
             ayni_tohum_ayni_sonuc=bool(tekrar), kontrol_listesi_ayni=sha.startswith(KILIT_SHA), etiketler_kontrol_oranli=True,
             h0_limit_payi_en_buyuk_fark=pay_fark, h0_limit_payi=bool(pay_fark <= 0.01),
             butun_kontroller_kosuldu=len(KA) == len(K.drop_duplicates(["kod", "pencere_basi"])))
    C["kapsam"] = ("kesim: panel okuma çıktısı sınandı (sonraki adımların tek panel girdisi), bütün zincir yeniden koşulmadı; tick verisi 29.07.2026'da biter. "
                   "aynı tohum: beş hissenin ana koşusu. etiket-oran: kodda assert ile zorlanır, ayrı sınanmaz")
    J["acceptance_checks"] = C | dict(tumu_gecti=all(v for v in C.values() if isinstance(v, bool)))
    (CIKTI / "module4_results.json").write_text(json.dumps(J, indent=1, ensure_ascii=False, default=lambda z: z.item()), encoding="utf-8")
    print(json.dumps(J["acceptance_checks"], indent=1, ensure_ascii=False))
    for k, o in J["hisseler"].items():
        print(k, o["etiket"], "| sınırda" if o["sinirda"] else "", {q: round(v, 4) for q, v in o["S10"].items() if v is not None}, o["kapi"], o.get("tarih"))


if __name__ == "__main__":
    main()
