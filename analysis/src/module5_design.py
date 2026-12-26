"""Modül 5, Aşama 1: örneklem, eşleşme dengesi, plasebo dağılımı ve güç. Olay penceresi getirisi okunmaz.

Fiyat sütunları yalnız 28.08.2026'ya (dahil) kadar okunur. Sonraki günlerden yalnız kod ve tarih okunur (seans sayımı).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

SON = pd.Timestamp("2026-08-28")            # olay öncesi son kapanış
BITIS = pd.Timestamp("2026-10-14")          # panelin son tam günü (15.10'da 56 kod eksik)
VERI_BAS, PLASEBO_BAS = pd.Timestamp("2023-01-02"), pd.Timestamp("2024-01-02")
TAVAN, ESIK, TEMIZ, KOMSU = 0.50, 0.05, 0.01, 5
KISA, CEKIRDEK = 13, 12                    # 28.08-16.09 ve 14.09-30.09
GRUP = {"TERA": ["TERA", "TEHOL", "TRHOL", "PEKGY", "MANAS", "PRZMA"], "PUSULA": ["KTLEV"], "HEDEF": ["HEDEF", "HDFGS", "INFO"],
        "A1/PARDUS": ["A1CAP", "GLRYH", "PRDGS"], "BULLS": ["BULGS"]}
BANKA = ["AKBNK", "ALBRK", "GARAN", "HALKB", "ISCTR", "SKBNK", "TSKB", "VAKBN", "YKBNK"]   # medyan hacim >= 100 mn TL
Z_AD = ["lfloat", "foran", "lhacim", "m20", "m120", "lsig", "beta"]


def oku(panel: Path):
    d = pd.read_parquet(panel, columns=["kod", "tarih", "kapanis_d", "min", "max", "hacim", "pd", "hao_pd", "xu100"],
                        filters=[("tarih", ">=", VERI_BAS), ("tarih", "<=", SON)])
    assert d.tarih.max() == SON
    d["kod"] = d.kod.str.upper()                                 # TRHOL 02.09.2025'e kadar `trhol`
    assert not d.duplicated(["kod", "tarih"]).any()
    w = {c: d.pivot(index="tarih", columns="kod", values=c) for c in ["kapanis_d", "min", "max", "hacim", "pd", "hao_pd"]}
    w["lp"] = np.log(w["kapanis_d"].where(w["kapanis_d"] > 0))
    w["r"], w["rm"] = w["lp"].diff(), np.log(d.groupby("tarih").xu100.first()).diff()
    w["hacim"] = w["hacim"].fillna(0)
    return w


def ozellik(w, i: int) -> pd.DataFrame:
    """i. seans kapanışında bilinen kovaryatlar (ham birim)."""
    s60, s120 = slice(i - 59, i + 1), slice(i - 119, i + 1)
    lp, r, h, f = w["lp"], w["r"], w["hacim"], w["hao_pd"].iloc[i]
    z = pd.DataFrame(index=lp.columns)
    z["lfloat"], z["foran"] = np.log(f.where(f > 0)), f / w["pd"].iloc[i]
    z["lhacim"] = np.log(h.where(h > 0)).iloc[s60].median()
    z["m20"], z["m120"] = lp.iloc[i] - lp.iloc[i - 20], lp.iloc[i - 20] - lp.iloc[i - 120]
    z["lsig"] = np.log(r.iloc[s60].std().where(lambda v: v > 0))
    R, m = r.iloc[s120].values, np.c_[np.ones(120), w["rm"].iloc[s120].values, w["rm"].iloc[i - 120:i].values]
    ok, b = np.isfinite(R).all(0), np.full(R.shape[1], np.nan)
    b[ok] = (np.linalg.pinv(m) @ R[:, ok])[1:].sum(0)            # Dimson: aynı gün + bir gecikme
    z["beta"] = b
    z.loc[(h.iloc[s60] <= 0).mean() > 0.05] = np.nan
    return z[Z_AD]


def regresyon(y, z, x, dis):
    """Yatay kesit OLS, HC3. Döner: katsayı ve t (X, BANKA, lfloat), N, X>=esik sayısı."""
    zz = (z - z.mean()) / z.std()
    zz.insert(0, "X", x.reindex(zz.index))
    zz.insert(1, "BANKA", zz.index.isin(BANKA) * 1.0)
    D = zz.drop([k for k in dis if k in zz.index]).join(y.rename("y")).dropna()
    if len(D) < 300:                                             # o gün dolaşım değeri hiç yok
        return None
    Y, A = D.pop("y").values, np.c_[np.ones(len(D)), D.values]
    q = np.linalg.inv(A.T @ A)
    b = q @ A.T @ Y
    u = (Y - A @ b) / (1 - ((A @ q) * A).sum(1))
    se = np.sqrt(np.diag(q @ (A * (u ** 2)[:, None]).T @ A @ q))
    return b[1:4], b[1:4] / se[1:4], len(D), int((D.X >= ESIK).sum())


def nw_ss(f, L=5):
    """Günlük serinin uzun dönem standart sapması (Bartlett, ortak 1/T paydası)."""
    u, n = np.asarray(f) - np.mean(f), len(f)
    return float(np.sqrt((u @ u + 2 * sum((1 - j / (L + 1)) * (u[j:] @ u[:-j]) for j in range(1, L + 1))) / n))


def eslestir(z, te, ko):
    """En yakın KOMSU kontrol; ölçek yalnız tedavi + kontrol örnekleminden."""
    q = z.loc[list(te) + list(ko)]
    zz = (z - q.mean()) / q.std()
    return zz, {k: np.sqrt(((zz.loc[ko] - zz.loc[k]) ** 2).sum(axis=1)).nsmallest(KOMSU) for k in te}


def portfoy_plasebo(w, Z, pay, tem, dis, H, adim=3):
    """Eşleşme i. günde, fark i+1..i+H günlerinde: örneklem dışı. t, pencerenin kendi günlük oynaklığıyla ölçeklenir."""
    o, r = [], w["r"]
    for i in list(Z)[::adim]:
        z = Z[i].dropna()
        z = z.drop([k for k in dis if k in z.index])
        if i + H >= len(r) or len(z) < 300:
            continue
        pp, tt = pay.reindex(z.index), tem.reindex(z.index)
        te, ko = z.index[pp >= ESIK], z.index[(pp < TEMIZ) & (tt < TEMIZ)]
        _, es = eslestir(z, te, ko)
        g = r.iloc[i + 1:i + H + 1]
        f = pd.concat([g[k] - g[u.index].mean(axis=1) for k, u in es.items()], axis=1).mean(axis=1)
        o.append([r.index[i], f.sum(), f.sum() / (nw_ss(f) * np.sqrt(H)), len(te)])
    return pd.DataFrame(o, columns=["s", "CAR", "t", "tedavi"]).set_index("s")


def plasebo(w, Z, x, dis, H):
    o = []
    for i, z in Z.items():
        if i + H >= len(w["lp"]):
            continue
        q = regresyon(w["lp"].iloc[i + H] - w["lp"].iloc[i], z, x, dis)
        if q is None:
            continue
        b, t, n, k = q
        o.append([w["lp"].index[i], *b, *t, n, k])
    return pd.DataFrame(o, columns=["s", "bX", "bBANKA", "bBOY", "tX", "tBANKA", "tBOY", "N", "tedavi"]).set_index("s")


def ozet(p, H):
    c = {}
    c["yil"] = {str(y): dict(ort_t=q.tX.mean(), ss_t=q.tX.std(), ort_b=q.bX.mean(), ss_b=q.bX.std()) for y, q in p.groupby(p.index.year)}
    for k in ("X", "BANKA", "BOY"):
        b, t = p["b" + k], p["t" + k]
        c[k] = dict(ort_b=b.mean(), ss_b=b.std(), ort_t=t.mean(), ss_t=t.std(), kritik_t_alt5=(t - t.mean()).quantile(0.05),
                    kritik_t_ust5=(t - t.mean()).quantile(0.95), siradan_t_red_orani=(t.abs() > 1.96).mean(),
                    ham_t_ust5=t.quantile(0.95), MDE_b_normal=2.487 * b.std(),
                    MDE_b_ampirik=((t - t.mean()).quantile(0.80) - (t - t.mean()).quantile(0.05)) * (b / t).median())
    return dict(H=H, pencere=len(p), cakismayan_blok=len(p) // H, N=[int(p.N.min()), int(p.N.max())],
                tedavi=[int(p.tedavi.min()), int(p.tedavi.max())], son_pencere={k: float(v) for k, v in p.iloc[-1].items()}, **c)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--panel", type=Path, required=True)
    a.add_argument("--out-dir", type=Path, default=Path(__file__).parents[1] / "data/processed")
    a = a.parse_args()
    w = oku(a.panel)
    lp = w["lp"]
    T = len(lp)
    g = pd.read_parquet(a.panel, columns=["kod", "tarih"], filters=[("tarih", ">", SON)])
    seans = g.groupby("tarih").kod.nunique()
    H = int((seans.index <= BITIS).sum())
    e = pd.read_csv(a.out_dir / "module3_stock_exposure.csv").set_index("kod")
    tly = pd.read_csv(a.out_dir / "module2_positions.csv").query("fon == 'TLY' and tarih == '2026-07-31'").nlargest(5, "deger").kod.tolist()
    grup = {k: g for g, l in GRUP.items() for k in l}
    merkez = set(grup) | set(tly)
    pay = e.dolasim_payi.reindex(lp.columns).fillna(0)
    tem = e.teminat_dolasim_payi.reindex(lp.columns).fillna(0)
    x = pay.clip(upper=TAVAN)
    dis = merkez | set(tem.index[(tem >= TEMIZ) & (pay < TEMIZ)])   # payı görünmeyen ama teminatta olan: PASEU, EREGL, THYAO

    # 1. Plasebo dağılımı ve güç
    i0 = int(lp.index.searchsorted(PLASEBO_BAS))
    Z = {i: ozellik(w, i) for i in range(i0, T)}
    P = {h: plasebo(w, Z, x, dis, h) for h in (H, KISA, CEKIRDEK)}
    PP = portfoy_plasebo(w, Z, pay, tem, dis, H)
    bos = [str(lp.index[i].date()) for i in range(i0, T) if not (w["hao_pd"].iloc[i] > 0).any()]
    J = dict(dolasimi_bos_gun=bos, son_fiyat_gunu=str(SON.date()), olay_seans=H, son_panel_gunu_kod={str(k.date()): int(v) for k, v in seans.tail(2).items()},
             merkez=sorted(merkez), tly_ilk5=tly, haric_teminat=sorted(dis - merkez), ana=ozet(P[H], H), kisa=ozet(P[KISA], KISA), cekirdek=ozet(P[CEKIRDEK], CEKIRDEK),
             tumu=ozet(plasebo(w, Z, x, set(), H), H))
    m = w["rm"].cumsum()
    m = (m.shift(-H) - m).reindex(P[H].index)                    # plasebo penceresindeki endeks getirisi
    J["dusen_piyasa"] = {f"xu100<{k}": dict(pencere=int((m < k).sum()), **P[H].loc[m < k, ["bX", "tX", "bBANKA", "tBANKA"]].mean().to_dict(),
                                            tX_en_dusuk=P[H].loc[m < k, "tX"].min()) for k in (-0.05, -0.10)}
    kur = e.en_buyuk_kurucu.reindex(lp.columns)

    # 2. Örneklem ve eşleşme
    z = Z[T - 1]
    S = z.copy()
    S["pay"], S["teminat"], S["X"], S["kurucu"] = pay, tem, x, kur
    S["grup"], S["banka"] = [grup.get(k, "") for k in S.index], S.index.isin(BANKA)
    tam = z.notna().all(axis=1)
    S["rol"] = np.select([S.index.isin(merkez), ~tam, S.index.isin(dis), S.pay >= ESIK, S.pay >= TEMIZ, S.teminat >= TEMIZ],
                         ["merkez", "kovaryat_yok", "haric_teminat", "tedavi", "ara", "ara"], "kontrol")
    te, ko = S.index[S.rol == "tedavi"], S.index[S.rol == "kontrol"]
    zz, es = eslestir(z, te, ko)
    S["eslesen"] = pd.Series({k: " ".join(u.index) for k, u in es.items()})
    S["uzaklik"] = pd.Series({k: u.mean() for k, u in es.items()})
    E = pd.concat([zz.loc[u.index].mean().rename(k) for k, u in es.items()], axis=1).T
    smd = lambda B: (zz.loc[te].mean() - B.mean()) / np.sqrt((zz.loc[te].var() + zz.loc[ko].var()) / 2)
    J["esleme"] = dict(rol=S.rol.value_counts().to_dict(), tedavi=te.tolist(), smd_once=smd(zz.loc[ko]).round(3).to_dict(),
                       smd_sonra=smd(E).round(3).to_dict(), tekil_kontrol=len(set().union(*[set(u.index) for u in es.values()])),
                       tedavi_kurucu=S.loc[te].kurucu.value_counts().to_dict(), tedavi_ort_X=float(S.loc[te].X.mean()))

    # 3. Olay öncesi yol: kovaryat -61. seansta sabit; birikimli katsayı ve plasebo bandı
    yol, L = [], 60
    for k in range(5, L + 1, 5):
        q = [regresyon(lp.iloc[i + k] - lp.iloc[i], Z[i], x, dis) for i in range(i0, T - 2 * L, 5)]
        q = [v for v in q if v is not None]
        b, t = np.array([v[0][0] for v in q]), np.array([v[1][0] for v in q])
        B, tt, *_ = regresyon(lp.iloc[T - 1 - L + k] - lp.iloc[T - 1 - L], Z[T - 1 - L], x, dis)
        yol.append(dict(gun=k - L - 1, b=B[0], t=tt[0], plasebo_ort_t=t.mean(), plasebo_ss_t=t.std(), plasebo_b5=np.quantile(b, .05), plasebo_b95=np.quantile(b, .95)))
    J["olay_oncesi_yol"] = yol

    # 4. Eşleşen portföy (örneklem dışı) ve taban sıklığı
    r = w["r"].iloc[-120:]
    d = PP.t - PP.t.mean()
    J["takvim"] = dict(pencere=len(PP), ort_CAR=PP.CAR.mean(), ss_CAR=PP.CAR.std(), son_CAR=PP.CAR.iloc[-1], son_t=PP.t.iloc[-1], ort_t=PP.t.mean(), ss_t=PP.t.std(),
                       kritik_t_alt5=d.quantile(0.05), MDE_CAR_normal=2.487 * PP.CAR.std())
    b = (np.exp(r) - 1 <= -0.0945)
    kilit = b & (w["min"].iloc[-120:] == w["max"].iloc[-120:])
    J["taban_orani_120"] = {n: [float(b[l].mean().mean()), float(kilit[l].mean().mean())] for n, l in
                            (("tedavi", te), ("kontrol", ko), ("merkez", [k for k in sorted(merkez) if k in b]))}

    # 5. Görünmeyen fon hissesi
    fl = w["hao_pd"].loc["2026-07-31"]
    v = e.gorunen_fon_degeri / 1e9
    J["gorunmeyen"] = dict(toplam_dolasim_mlr=fl.sum() / 1e9, sahiplik_dosyasi_mlr=v.sum(), liste_fonlari_okunan_mlr=197.0, okunmayan_mlr=502.0,  # MODULE3 bölüm 1
                           rol_mlr=v.groupby(S.rol.reindex(v.index)).sum().to_dict(), oransal_dagilsa_ek_pay=502e9 / fl.sum(),
                           gorunenle_ayni_dagilsa_carpan=1 + 502 / 197)
    S.index.name = "kod"
    S.round(4).to_csv(a.out_dir / "module5_sample.csv")
    P[H].join(PP[["CAR", "t"]].add_prefix("portfoy_")).round(5).to_csv(a.out_dir / "module5_placebo.csv")
    (a.out_dir / "module5_design.json").write_text(json.dumps(J, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps(J, indent=1, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
