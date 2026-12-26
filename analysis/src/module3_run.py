"""Modül 3, adım 4: kilitli tasarımın koşusu. Çıktı: module3_results.json, module3_headline.csv, module3_spillover_matrix.csv,
module3_stock_exposure.csv. Ağustos için --gun 2026-08-31 (post-hoc yayım; dosya adına _agu eklenir)."""
from __future__ import annotations

import argparse
import json
import time
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pandas as pd

import module3_contagion as m
import module3_tests as testler
from module2_liquidity_mismatch import piyasa

K = m.KURUCU
KESIM = {"2026-07-31": pd.Timestamp("2026-07-31"), "2026-08-31": pd.Timestamp("2026-08-31")}


def cevir(o):
    return bool(o) if isinstance(o, np.bool_) else o.tolist() if isinstance(o, np.ndarray) else float(o)


def olcu(g, a=m.Ayar(), x=0.10, tl=None, kaynaklar=range(7)):
    """Her kaynak için diğer kurucuların zararı ve 1 TL itfa başına ölçü."""
    o = {}
    for j in kaynaklar:
        s = m.sok(g, j, x, tl)
        if s is None:
            o[K[j]] = None
            continue
        r = m.kos(g, s, a, j)
        o[K[j]] = dict(itfa=s.sum(), dis_zarar=float(np.delete(r["kurucu_zarar"], j).sum()), dis_zarar_gorunen=float(np.delete(r["kurucu_zarar_gorunen"], j).sum()),
                       carpan=float(np.delete(r["kurucu_zarar"], j).sum() / s.sum()), kendi_zarar=float(r["kurucu_zarar"][j]), _r=r)
    return o


def sira(o):
    """Büyükten küçüğe kurucu sırası; 1e-9'un altındaki çarpanlar eşit (0) sayılır."""
    v = pd.Series({k: (0.0 if x["carpan"] < 1e-9 else x["carpan"]) for k, x in o.items() if x})
    return v.rank(ascending=False, method="min").astype(int).to_dict()


def temiz(o):
    return {k: (None if v is None else {a: b for a, b in v.items() if a != "_r"}) for k, v in o.items()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", type=Path, required=True)
    ap.add_argument("--tefas-dir", type=Path, required=True)
    ap.add_argument("--gun", default="2026-07-31")
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).parents[1] / "data/processed")
    a = ap.parse_args()
    t0 = time.time()
    son_ek = "" if a.gun == "2026-07-31" else "_agu"
    tum_panel = pd.read_parquet(a.panel, columns=["kod", "tarih", "kapanis", "kapanis_d", "hacim", "pd", "hao_pd", "sermaye"],
                                filters=[("tarih", ">=", pd.Timestamp("2026-01-01")), ("kapanis", ">", 0)]).sort_values(["kod", "tarih"])
    tum_panel["r"] = np.log(tum_panel.kapanis_d / tum_panel.groupby("kod").kapanis_d.shift())
    d = tum_panel[tum_panel.tarih <= KESIM[a.gun]]
    pz = piyasa(d, pd.Timestamp(a.gun)); pz = pz[pz.index.isin(d[d.tarih == a.gun].kod) & (pz.sigma > 0) & (pz.adv > 0) & (pz.fiili_dolasim_adet > 0)]
    G = {u: m.yukle(a.out_dir, a.tefas_dir, d, a.gun, u) for u in ("U0", "U1", "U2", "U3")}
    g = G["U0"]
    den = json.loads((a.out_dir / "module3_data_audit.json").read_text(encoding="utf8"))[a.gun]
    S: dict = dict(gun=a.gun, etiket="ana" if not son_ek else "duyarlılık, post-hoc yayım", buyukluk_kapsami=den["kapsam"], hisse_kapsami=den["tefas_hisse"]["hisse_kapsami"],
                   fon_sayisi=len(g.fon), hisse_sayisi=len(g.kod), gorunen_nav={K[j]: g.dis[g.kur == j].sum() for j in range(7)},
                   gorunen_hisse={K[j]: float((g.H[g.kur == j] @ g.P).sum()) for j in range(7)},
                   yerlesmeyen_hisse={u: G[u].ek["yerlesmeyen"] for u in G}, vadeli_disi=g.ek["vadeli_disi"], sabit_hisse=float(g.ek["sabit_hisse"].sum()))
    T0, T1 = m.Ayar(), m.Ayar(esik=0.90)

    # --- manşet ve ikinci sıralama
    S["manset"], S["esit_sok_1mlr"] = {}, {}
    ham = {}
    for ad, u, ay in (("U0-T0", "U0", T0), ("U0-T1", "U0", T1), ("U2-T0", "U2", T0), ("U3-T0", "U3", T0)):
        ham[ad] = olcu(G[u], ay)
        S["manset"][ad] = temiz(ham[ad])
        S["esit_sok_1mlr"][ad] = temiz(olcu(G[u], ay, tl=1e9))
    ham["U0-T1-alt"] = olcu(g, replace(T1, q_ust=False)); S["manset"]["U0-T1 (alt uç)"] = temiz(ham["U0-T1-alt"])
    ham["U1-T0"] = olcu(G["U1"], T0); S["manset"]["U1-T0"] = temiz(ham["U1-T0"])
    S["siralama"] = {ad: dict(oransal=sira(S["manset"][ad]), esit=sira(S["esit_sok_1mlr"][ad])) for ad in S["esit_sok_1mlr"]}
    S["yayilma_matrisi"] = {ad: {K[i]: {K[j]: ham[ad][K[i]]["_r"]["kurucu_zarar_gorunen"][j] / S["gorunen_nav"][K[j]] for j in range(7)} for i in range(7)} for ad in ("U0-T0", "U0-T1", "U2-T0", "U3-T0")}
    S["tur_izi"] = {ad: {k: dict(tur=v["_r"]["tur"], yakinsadi=v["_r"]["yakinsadi"], tur1=v["_r"]["iz"][0], tur2=float(v["_r"]["iz"][:2].sum()), son=float(v["_r"]["iz"].sum()),
                                 qv1_payi=v["_r"]["qv1_payi"], odenmeyen=float(v["_r"]["odenmeyen"].sum())) for k, v in ham[ad].items()} for ad in ("U0-T0", "U0-T1", "U2-T0", "U3-T0")}
    S["kirilganlik"] = {ad: {K[j]: float(np.mean([S["yayilma_matrisi"][ad][K[i]][K[j]] for i in range(7) if i != j])) for j in range(7)} for ad in S["yayilma_matrisi"]}

    # --- alt sınır sınaması (kaynak x hedef)
    ihlal = []
    for u in ("U1", "U2", "U3"):
        for ad, ay in (("T0", T0), ("T1", T1)):
            b0, b1 = olcu(g, ay), olcu(G[u], ay)
            for i in range(7):
                for j in range(7):
                    if i != j:
                        for ol in ("kurucu_zarar", "kurucu_zarar_gorunen"):
                            z0, z1 = b0[K[i]]["_r"][ol][j], b1[K[i]]["_r"][ol][j]
                            if z1 < z0 - max(1.0, 1e-9 * z0):
                                ihlal.append(dict(senaryo=f"{u}-{ad}", kaynak=K[i], hedef=K[j], olcu=ol, U0=z0, U=z1))
    S["alt_sinir_sinamasi"] = dict(sinanan=3 * 2 * 42 * 2, ihlal=len(ihlal), liste=ihlal)

    # --- duyarlılık (birer birer)
    medyan = replace(g, Ra=g.ek["medyan"], ek=dict(g.ek))
    D = {"x25": (T0, dict(x=0.25)), "Y0.5": (replace(T0, Y=0.5), {}), "Y1.5": (replace(T0, Y=1.5), {}), "Y2": (replace(T0, Y=2.0), {}), "B dogrusal": (replace(T0, model="B"), {}),
         "medyan hacim": (replace(T0, hacim="medyan"), {}), "beta0.5": (replace(T0, beta=0.5), {}), "beta1": (replace(T0, beta=1.0), {}),
         "borc yenilenmez": (replace(T0, borc_kapat=True), {}), "orantili satis": (replace(T0, sira="orantili"), {})}
    S["duyarlilik"], S["duyarlilik_sira"], yk = {}, {}, {}
    for u in ("U0", "U2", "U3"):
        for ad, (ay, kw) in D.items():
            for tn, e in (("T0", None), ("T1", 0.90)):
                if u != "U0" and tn == "T1":
                    continue
                o = olcu(G[u], replace(ay, esik=e), **kw)
                S["duyarlilik"][f"{u}-{tn} {ad}"] = {k: v["carpan"] for k, v in o.items()}
                S["duyarlilik_sira"][f"{u}-{tn} {ad}"] = sira(o)
                yk[f"{u}-{tn} {ad}"] = {k: v["_r"]["tur"] for k, v in o.items() if not v["_r"]["yakinsadi"]}
    for ad, gg, ay in (("U0-T1 esik0.80", g, replace(T1, esik=0.80)), ("U0-T1 satir medyani", medyan, T1)):
        o = olcu(gg, ay); S["duyarlilik"][ad] = {k: v["carpan"] for k, v in o.items()}; S["duyarlilik_sira"][ad] = sira(o)
    S["yakinsamayan"] = {k: v for k, v in yk.items() if v}

    # --- sağlamlık kuralı: A (bütün Y) ve B'de ve eşit şokta aynı kurucu sırası
    S["saglam"] = {}
    for u, tn in (("U0", "T0"), ("U0", "T1"), ("U2", "T0"), ("U3", "T0")):
        ad = f"{u}-{tn}"
        baz = S["siralama"][ad]["oransal"]
        ay = {k: S["duyarlilik_sira"][f"{ad} {k}"] == baz for k in ("Y0.5", "Y1.5", "Y2", "B dogrusal")}
        es = S["siralama"][ad]["esit"]
        alti = sira({k: v for k, v in S["manset"][ad].items() if es.get(k)})
        S["saglam"][ad] = dict(**ay, esit_sok_ayni=alti == es, hukum="sağlam" if all(ay.values()) and alti == es else "modele bağlı")

    # --- bir-kurucu-dışarıda
    S["bir_kurucu_disarida"] = {}
    for ad, u, ay in (("U0-T0", "U0", T0), ("U0-T1", "U0", T1), ("U2-T0", "U2", T0), ("U3-T0", "U3", T0)):
        o = {}
        for i in range(7):
            v = ham[ad][K[i]]["_r"]["kurucu_zarar"]; s = ham[ad][K[i]]["itfa"]
            alt = [(np.delete(v, [i, j]).sum()) / s for j in range(7) if j != i]
            o[K[i]] = [float(min(alt)), float(max(alt))]
        S["bir_kurucu_disarida"][ad] = o

    # --- kanal payı
    S["kanal"] = {}
    kan = ("k_hisse", "k_pay", "k_teminat")
    for ad, u, ay in (("U0-T0", "U0", T0), ("U0-T1", "U0", T1), ("U2-T0", "U2", T0), ("U3-T0", "U3", T0)):
        o = {"hepsi": {k: v["dis_zarar"] for k, v in ham[ad].items()}}
        for k in kan:
            o[f"{k} kapali"] = {x: v["dis_zarar"] for x, v in olcu(G[u], replace(ay, **{k: False})).items()}
            o[f"yalniz {k}"] = {x: v["dis_zarar"] for x, v in olcu(G[u], replace(ay, **{z: z == k for z in kan})).items()}
        S["kanal"][ad] = o

    # --- T1 ters stres
    S["t1_esik"] = {}
    for e in (0.90, 0.80):
        o = {}
        for j in range(7):
            def tet(x):
                return m.kos(g, m.sok(g, j, x), replace(T1, esik=e), j)["ilk_tetik"]
            if tet(1.0) is None:
                o[K[j]] = "tetiklenmiyor"
                continue
            lo, hi = 0.0, 1.0
            for _ in range(22):
                o_ = (lo + hi) / 2
                lo, hi = (lo, o_) if tet(o_) else (o_, hi)
            o[K[j]] = dict(x=hi, itfa_tl=float(m.sok(g, j, hi).sum()), teminat=tet(hi)[1])
        S["t1_esik"][str(e)] = o
    dk = g.kod.index("DSTKF")
    r1 = g.Rk == dk
    S["dstkf_teminat_orani"] = {g.fon[i]: float(q * g.P[dk] / b) for i, q, b in zip(g.Ri[r1], g.Ra[r1], g.Rd[r1])}
    S["dstkf_dusus_u0_x10"] = {k: float(v["_r"]["dusus"][dk]) for k, v in ham["U0-T1"].items()}

    # --- T2 ortak şok (itfa yok)
    n = len(g.fon)
    S["t2"] = {}
    for u in ("U0", "U2", "U3"):
        gg = G[u]
        hepsi = np.ones(len(gg.Rd), bool)
        for ust in (True, False):
            r = m.kos(gg, np.zeros(len(gg.fon)), replace(T0, q_ust=ust), None, zorla=hepsi)
            S["t2"][f"{u} yalniz hisse teminat ({'ust' if ust else 'alt'})"] = dict(zarar={K[j]: float(r["kurucu_zarar"][j]) for j in range(7)}, toplam=float(r["kurucu_zarar"].sum()),
                repo_zarari=float(r["kanal"]["teminat"].sum()), dstkf_dusus=float(r["dusus"][gg.kod.index("DSTKF")]), yakinsadi=r["yakinsadi"])
    # %100 ucu: kayıp tur 1'de yazılır, kaldıraç kuralı (4) çalışır; kurucu içi repo alacağı kurucu zararı sayılmaz
    onet, os_br = g.ost - g.ek["ost_ic"], {K[j]: float(g.ost[g.kur == j].sum()) for j in range(7)}
    kol = {"TRYTALP00036": (g.gyf, False), "ozel sektor kagidi": (onet, False), "hepsi": (g.gyf + onet, True), "hepsi, kurucu ici repo dahil": (g.gyf + g.ost, True)}
    S["t2_uc100"] = {}
    for ad, (kay, zr) in kol.items():
        r = m.kos(g, np.zeros(n), T0, None, zorla=hepsi if zr else None, kayip=kay)
        S["t2_uc100"][ad] = dict(dogrudan=float(kay.sum()), toplam=float(r["kurucu_zarar"].sum()), zarar={K[j]: float(r["kurucu_zarar"][j]) for j in range(7)},
                                 nav_payi={K[j]: float(r["kurucu_zarar"][j] / S["gorunen_nav"][K[j]]) for j in range(7)}, yakinsadi=r["yakinsadi"], qv1_payi=r["qv1_payi"])
    S["t2_uc100"]["kurucu_ici_repo"] = {g.fon[i]: float(x) for i, x in enumerate(g.ek["ost_ic"]) if x > 0}
    S["t2_uc100"]["ozel_sektor_brut"] = os_br

    # --- kapasite (C): ödenemeyen itfa
    S["kapasite"] = {}
    for x in (0.10, 0.25):
        for alfa in (0.20, 0.10):
            for h in (3, 20):
                for ad, yok in (("T0", 0.0), ("T2 likidite", g.gyf + g.ost)):
                    S["kapasite"][f"x{int(x*100)} alfa{int(alfa*100)} {h}g {ad}"] = {K[j]: m.odenemeyen(g, m.sok(g, j, x), alfa, h, yok) / m.sok(g, j, x).sum() for j in range(7)}

    # --- karşı-olgusal
    genis = m.genis(g, pz)
    S["karsi_olgusal"], ko_ok = {}, {}
    taban = {tn: olcu(genis, ay) for tn, ay in (("T0", T0), ("T1", T1))}
    top = lambda o: float(sum(v["dis_zarar"] for v in o.values()))
    kendi = lambda o: float(sum(v["kendi_zarar"] for v in o.values()))
    S["karsi_olgusal"]["taban"] = {tn: dict(dis_zarar=top(o), kendi_zarar=kendi(o), carpan={k: v["carpan"] for k, v in o.items()}) for tn, o in taban.items()}
    for ad, k1, k2 in (("K1", True, None), ("K2", False, 0.08), ("K3", True, 0.08), ("K2 %2", False, 0.02), ("K3 %2", True, 0.02)):
        for duzey in ("fon", "kurucu"):
            for kol in ("hisse", "nakit"):
                q = m.kural(genis, k1, k2, kol, duzey)
                nav_ok = bool(np.allclose(q.H @ q.P + q.C, genis.H @ genis.P + genis.C, rtol=1e-9, atol=10))
                gr = [[i] for i in range(n)] if duzey == "fon" else [list(np.where(q.kur == j)[0]) for j in range(7)]
                sin = True
                for idx in gr:
                    w = q.H[idx].sum(0) * q.P / q.E[idx].sum()
                    if k1: sin &= w[w > 0.05 + 1e-9].sum() <= 0.20 + 1e-9
                    if k2: sin &= (q.H[idx].sum(0) <= k2 * q.dolasim * (1 + 1e-9)).all()
                ko_ok[f"{ad} {duzey} {kol}"] = nav_ok and bool(sin)
                S["karsi_olgusal"][f"{ad} {duzey} {kol}"] = {}
                for tn, ay in (("T0", T0), ("T1", T1)):
                    o = olcu(q, ay)
                    S["karsi_olgusal"][f"{ad} {duzey} {kol}"][tn] = dict(dis_zarar=top(o), degisim=top(o) / top(taban[tn]) - 1, kendi_degisim=kendi(o) / kendi(taban[tn]) - 1, carpan={k: v["carpan"] for k, v in o.items()})
    k4 = m.ppf_teminatsiz(genis)
    o0, o1 = olcu(k4, T0), olcu(k4, T1)
    r = m.kos(k4, np.zeros(n), T0, None, zorla=np.ones(len(k4.Rd), bool))
    S["karsi_olgusal"]["K4"] = dict(T0=dict(dis_zarar=top(o0), degisim=top(o0) / top(taban["T0"]) - 1), T1=dict(dis_zarar=top(o1), degisim=top(o1) / top(taban["T1"]) - 1),
                                    t2_hisse_toplam=float(r["kurucu_zarar"].sum()), t2_hisse_kurucu={K[j]: float(r["kurucu_zarar"][j]) for j in range(7)}, kalan_ost=float(k4.ost.sum()), kalan_fon={g.fon[i]: float(k4.Rd[k4.Ri == i].sum()) for i in sorted(set(k4.Ri.tolist()))}, kalan_gyf_fon={g.fon[i]: float(x) for i, x in enumerate(k4.gyf) if x}, kalan_hisse_teminat=float(k4.Rd.sum()), kalan_gyf=float(k4.gyf.sum()))

    # --- tanı: kilitten sonra, sonuç itirazlarına cevap (manşete ve sıralamaya girmez)
    T: dict = {}
    T["siki_durma"] = {ad: temiz(olcu(G[ad[:2]], replace(T0, siki=True))) for ad in ("U0-T0", "U2-T0", "U3-T0")}
    T["dis_zarar_tekduze"] = all(b_ >= a_ * (1 - 1e-9) - m.TOL * G[u].E.sum() for u in G for kw, dg in (("x", (0.05, 0.10, 0.25)), ("Y", (0.5, 1.0, 1.5, 2.0)), ("beta", (0.0, 0.5, 1.0)))
                                 for q_ in [[[v["dis_zarar"] for v in (olcu(G[u], T0, x=z_) if kw == "x" else olcu(G[u], replace(T0, **{kw: z_}))).values()] for z_ in dg]]
                                 for l0, l1 in zip(q_, q_[1:]) for a_, b_ in zip(l0, l1))
    dz = lambda q, ay=T0: [float(v["dis_zarar"]) for v in olcu(q, ay).values()]
    T["eksik_fon_borcsuz"] = {u: {"A": dz(replace(G[u], D=np.where(G[u].gorunen, G[u].D, 0.0), ek=dict(G[u].ek))),
                                  "B": dz(replace(G[u], D=np.where(G[u].gorunen, G[u].D, 0.0), ek=dict(G[u].ek)), replace(T0, model="B"))} for u in ("U2", "U3")}
    T["model_B"] = {u: dz(G[u], replace(T0, model="B")) for u in ("U0", "U1", "U2", "U3")}
    T["satan_fon"] = {k: dict(fon=int(((v["_r"]["H"] < g.H - 1e-6).any(1) & (g.kur == j)).sum()), kurucu_fonu=int((g.kur == j).sum()),
                              satilan_hisse_tl=float(((g.H - v["_r"]["H"]) * g.P)[g.kur == j].sum())) for j, (k, v) in enumerate(ham["U0-T0"].items())}
    pr = ham["U0-T0"]["PARDUS"]["_r"]
    ta, pa = (g.H[g.kur == 0].sum(0) * g.P), (g.H[g.kur == 4].sum(0) * g.P)
    T["pardus_tera_hisseleri"] = [dict(kod=g.kod[i], tera_tl=float(ta[i]), pardus_tl=float(pa[i]), tera_dolasim_payi=float(ta[i] / g.P[i] / g.dolasim[i]), dusus=float(pr["dusus"][i]), tera_zarari=float(ta[i] * pr["dusus"][i]))
                                  for i in np.argsort(-ta * pr["dusus"])[:6]]
    t2z = lambda q: float(m.kos(q, np.zeros(len(q.fon)), T0, None, zorla=np.ones(len(q.Rd), bool))["kurucu_zarar"].sum())
    T["t2_hisse_karsi_olgusal"] = {"taban": t2z(genis), **{f"{ad} {dz_} {kol}": t2z(m.kural(genis, k1, k2, kol, dz_)) for ad, k1, k2 in (("K1", True, None), ("K2", False, 0.08), ("K3", True, 0.08)) for dz_ in ("fon", "kurucu") for kol in ("hisse", "nakit")}}
    T["t2_K4"] = {u: dict(taban=t2z(G[u]), K4=t2z(m.ppf_teminatsiz(G[u]))) for u in ("U0", "U2", "U3")}
    T["t2_ozel_sektor"] = {K[j]: float(g.ost[g.kur == j].sum()) for j in range(7)}
    r2 = {u: m.kos(G[u], np.zeros(len(G[u].fon)), T0, None, zorla=np.ones(len(G[u].Rd), bool)) for u in ("U0", "U2", "U3")}
    T["t2_iz"] = {u: dict(tur1=float(r["iz"][0]), tur2=float(r["iz"][:2].sum()), son=float(r["iz"].sum()), son_tur=float(r["iz"][-1]), tur=r["tur"], qv1_payi=r["qv1_payi"]) for u, r in r2.items()}
    asan = g.H.sum(0) > g.dolasim
    T["dolasimi_asan"] = [g.kod[i] for i in np.where(asan)[0]]
    g_d = m.genis(replace(g, dolasim=np.where(asan, g.pay, g.dolasim), ek=dict(g.ek)), pz)
    T["dolasim_yerine_sermaye"] = {f"{ad} fon {kol}": sum(dz(m.kural(g_d, k1, k2, kol, "fon"))) / sum(dz(g_d)) - 1 for ad, k1, k2 in (("K1", True, None), ("K2", False, 0.08), ("K3", True, 0.08)) for kol in ("hisse", "nakit")}
    def esik(q):
        o = {}
        for j in range(7):
            f = lambda x: m.kos(q, m.sok(q, j, x), T1, j)["ilk_tetik"] is not None
            izgara = [i / 20 for i in range(1, 21)]
            ilk = next((x for x in izgara if f(x)), None)
            o[K[j]] = ilk
        return o
    T["t1_esik_izgara"] = {"U0": esik(g), "U0 satir medyani": esik(medyan), "U2": esik(G["U2"]), "U3": esik(G["U3"])}
    S["tani"] = T

    # --- post-hoc: Tera kaynaklı U0-T1, hisse sırası
    if not son_ek:
        w = tum_panel[tum_panel.tarih.isin(pd.to_datetime(["2026-09-16", "2026-10-14"]))].pivot(index="kod", columns="tarih", values="kapanis_d")
        ge = (w.iloc[:, 1] / w.iloc[:, 0] - 1).reindex(g.kod).values
        md = ham["U0-T1"]["TERA"]["_r"]["dusus"]
        ok = (md > 0) & np.isfinite(ge)
        S["post_hoc_spearman"] = dict(rho=float(pd.Series(md[ok]).rank().corr(pd.Series(-ge[ok]).rank())), hisse=int(ok.sum()), esit_sirali=int(pd.Series(ge[ok]).round(6).duplicated(keep=False).sum()), t1_tetiklendi=ham["U0-T1"]["TERA"]["_r"]["ilk_tetik"] is not None, x=0.10, not_="model düşüşü ile gerçekleşen düşüş; taban kilidi fiyatı keser")

    # --- hisse tablosu (Modül 5)
    gd = g.H * g.P
    X = pd.DataFrame({"kod": g.kod, "gorunen_fon_degeri": gd.sum(0), "gorunen_kurucu_sayisi": [(np.array([gd[g.kur == j, i].sum() for j in range(7)]) > 0).sum() for i in range(len(g.kod))],
                      "en_buyuk_kurucu": [K[int(np.argmax([gd[g.kur == j, i].sum() for j in range(7)]))] if gd[:, i].sum() > 0 else "" for i in range(len(g.kod))],
                      "dolasim_payi": g.H.sum(0) / g.dolasim, "sermaye_payi": g.H.sum(0) / g.pay, "Q_V": gd.sum(0) / g.V,
                      "teminat_borcu": np.bincount(g.Rk, g.Rd, len(g.kod)), "teminat_adedi": np.bincount(g.Rk, g.Ra, len(g.kod)), "teminat_fon_sayisi": np.bincount(g.Rk, minlength=len(g.kod)),
                      "adv20": g.V, "sigma60": g.sig, "fiyat": g.P, "tera_u0t1_dusus": ham["U0-T1"]["TERA"]["_r"]["dusus"]})
    X["teminat_dolasim_payi"] = X.teminat_adedi / g.dolasim
    X.sort_values("gorunen_fon_degeri", ascending=False).to_csv(a.out_dir / f"module3_stock_exposure{son_ek}.csv", index=False)

    # --- denetimler
    c = {**testler.elle(), **testler.ozellik(g)}
    b = pd.read_csv(a.out_dir / "module3_balance.csv"); b = b[b.tarih == a.gun].set_index("fon").loc[g.fon].fillna(0)
    uh = {f"{u}-{tn}": max(m.kos(G[u], m.sok(G[u], j, 0.10), replace(ay, denetle=True), j)["hata"] for j in range(7)) for u in G for tn, ay in (("T0", T0), ("T1", T1), ("beta1", replace(T1, beta=1.0)))}
    c["muhasebe_eksik_fon_senaryolari"] = max(uh.values()) < 1e-9
    c["_muhasebe_eksik_fon_azami"] = max(uh.values())
    S["t1_tetik_x10"] = {u: {K[j]: m.kos(G[u], m.sok(G[u], j, 0.10), T1, j)["ilk_tetik"] is not None for j in range(7)} for u in G}
    bt = pd.read_csv(a.out_dir / "module3_balance.csv").query("tarih == @a.gun")
    c["mutabik_olmayan_agda_yok"] = not set(bt[~bt.mutabik].fon) & set(g.fon) and set(bt[bt.mutabik].fon) - {"TMV"} == set(g.fon)
    S["mutabik_olmayan"] = sorted(bt[~bt.mutabik].fon)
    # bozuk panel kesilmeden verilir: işlev 31.07 sonrasını kendisi atmalı
    boz = tum_panel.copy(); mk = boz.tarih > KESIM[a.gun]
    boz.loc[mk, ["hacim", "kapanis", "kapanis_d", "r", "pd", "hao_pd"]] = 1.2345
    g_ = m.yukle(a.out_dir, a.tefas_dir, boz, a.gun, "U0")
    c["kesim_sonrasi_veri_etkisiz"] = bool(np.array_equal(g_.P, g.P) and np.array_equal(g_.V, g.V) and np.array_equal(g_.sig, g.sig))
    c["pay_sayisi_siniri"] = bool(all((G[u].H.sum(0) <= G[u].pay * (1 + 1e-9)).all() for u in G))
    c["karsi_olgusal_sinir_ve_nav"] = all(ko_ok.values())
    ic = float((g.W * g.ici).sum())
    c["k4_ppf_teminati_kalkti"] = bool(g.ppf.any() and k4.gyf[g.ppf].sum() == 0 and not g.ppf[k4.Ri].any() and k4.Rd.sum() < g.Rd.sum())
    c["konsolidasyon_tl"] = abs(g.E.sum() - g.dis.sum() - ic) < 1
    c["manset_yakinsadi"] = all(v["yakinsadi"] for o in S["tur_izi"].values() for v in o.values())
    bek = b.b_borclanma + b.b_kira + b.b_viop_teminat + np.minimum(b.alacak + b.diger_varlik + b.borc, 0) + g.ek["sabit_hisse"] + b.get("b_sozlesme", 0) - g.gyf * (np.array(g.fon) == "TLV") + b.get("b_aciga_satis", 0) + b.get("b_odunc", 0)
    fark = np.abs(g.ek["kalan"] - bek.values) / g.E
    c["bilanco_kalani_aciklaniyor"] = bool(fark.max() < 1e-6)
    S["_bilanco_kalan_fark"] = {g.fon[i]: float(fark[i]) for i in np.argsort(-fark)[:5]}
    c["dis_zarar_x_Y_beta_ile_azalmaz"] = T["dis_zarar_tekduze"]
    S["acceptance_checks"] = {**c, "tumu_gecti": all(v for k, v in c.items() if not k.startswith("_"))}
    S["sure_sn"] = round(time.time() - t0, 1)
    (a.out_dir / f"module3_results{son_ek}.json").write_text(json.dumps(S, ensure_ascii=False, indent=1, default=cevir), encoding="utf8")
    pd.DataFrame({ad: {k: v["carpan"] for k, v in S["manset"][ad].items()} for ad in S["manset"]}).assign(
        gorunen_nav=S["gorunen_nav"], gorunen_hisse=S["gorunen_hisse"]).to_csv(a.out_dir / f"module3_headline{son_ek}.csv", index_label="kaynak")
    pd.concat({ad: pd.DataFrame(x).T for ad, x in S["yayilma_matrisi"].items()}).to_csv(a.out_dir / f"module3_spillover_matrix{son_ek}.csv", index_label=["senaryo", "kaynak"])
    print(json.dumps(S["acceptance_checks"], ensure_ascii=False, default=cevir), S["sure_sn"])


if __name__ == "__main__":
    main()
