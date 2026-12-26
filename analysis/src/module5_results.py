"""Modül 5, Aşama 2: kilitli tasarımın (MODULE5.md D1-D13, E1-E4) sonuçları ve kabul denetimleri."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import module5_design as m

EVRE = [("duzenleme", "2026-09-08"), ("devir_gorusmesi", "2026-09-14"), ("temerrut", "2026-09-16"), ("tasfiye", "2026-10-14")]
BOZUK_SERI = {"POLHO", "QNBFK", "QNBTR"}                          # panelde düzeltilmemiş günler; yalnız plasebo pencerelerine ve 10. koşuya değer
LISTE_DISI_GRUP = ["Tera", "Bulls", "Atlas", "Pardus"]


def p_alt(t_olay, t):
    """D6: merkezlenmiş plasebo dağılımında sol kuyruk."""
    t = np.asarray(t)
    return float((1 + (t - t.mean() <= t_olay).sum()) / (1 + len(t)))


def lad(Y, A):
    """Medyan regresyon, kesin çözüm: köşeden köşeye geçer, eniyilik koşulu (|ikil| <= 1) sağlanınca durur."""
    n, k = A.shape
    b = np.linalg.lstsq(A, Y, rcond=None)[0]
    for _ in range(30):                                          # başlangıç: ağırlıklı en küçük kareler
        v = 1 / np.maximum(np.abs(Y - A @ b), 1e-4)
        b = np.linalg.solve(A.T @ (A * v[:, None]), A.T @ (Y * v))
    B = []
    for i in np.argsort(np.abs(Y - A @ b)):
        if np.linalg.matrix_rank(A[B + [i]]) > len(B):
            B.append(int(i))
        if len(B) == k:
            break
    for _ in range(500):
        C = np.linalg.inv(A[B])
        b = C @ Y[B]
        u = Y - A @ b
        u[B] = 0
        ikil = C.T @ (A.T @ np.sign(u))
        j = int(np.argmax(np.abs(ikil)))
        if abs(ikil[j]) <= 1 + 1e-9:
            return b
        d = C[:, j] * np.sign(ikil[j])
        a = A @ d
        a[B] = 0
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(np.abs(a) > 1e-12, u / a, np.inf)
        t[(t <= 0) | ~np.isfinite(t)] = np.inf
        o = np.argsort(t)
        q = np.searchsorted(np.cumsum(2 * np.abs(a[o])), abs(ikil[j]) - 1)
        B[j] = int(o[q])
    raise RuntimeError("medyan regresyon yakınsamadı")


def matris(y, z, x, dis):
    zz = (z - z.mean()) / z.std()
    zz.insert(0, "X", x.reindex(zz.index))
    zz.insert(1, "BANKA", zz.index.isin(m.BANKA) * 1.0)
    D = zz.drop([k for k in dis if k in zz.index]).join(y.rename("y")).dropna()
    return D.pop("y").values, np.c_[np.ones(len(D)), D.values], D


class Calisma:
    def __init__(s, w, e, merkez):
        s.w, s.lp, s.merkez = w, w["lp"], merkez
        s.i1 = s.lp.index.get_loc(m.SON)
        s.H = len(s.lp) - 1 - s.i1
        s.r = s.lp.diff()
        g = np.exp(s.r) - 1
        s.taban = g <= -0.0945
        s.kilit = s.taban & (w["min"] == w["max"])
        s.pay = e.dolasim_payi.reindex(s.lp.columns).fillna(0)
        s.ser = e.sermaye_payi.reindex(s.lp.columns).fillna(0)
        s.tem = e.teminat_dolasim_payi.reindex(s.lp.columns).fillna(0)
        s.kur = e.en_buyuk_kurucu.reindex(s.lp.columns)
        s.x, s.dis = s.pay.clip(upper=m.TAVAN), merkez | s.teminatli(s.pay, s.tem)
        i0 = int(s.lp.index.searchsorted(m.PLASEBO_BAS))
        s.Z = {i: m.ozellik(w, i) for i in range(i0, s.i1 + 1)}

    @staticmethod
    def teminatli(pay, tem):
        return set(tem.index[(tem >= m.TEMIZ) & (pay < m.TEMIZ)])

    def genis(s, i, kup=False):
        """10. koşu: kareler ve önceki 130 seansın getirisi. kup: üç getirinin karesi ve küpü (denetim tanısı)."""
        z = s.Z[i].copy()
        q = (z - z.mean()) / z.std()
        z["m20k"], z["m120k"] = q.m20 ** 2, q.m120 ** 2
        z["m250"] = s.lp.iloc[i - 120] - s.lp.iloc[i - 250] if i >= 250 else np.nan
        if kup:
            q = (z - z.mean()) / z.std()
            z["m250k"] = q.m250 ** 2
            for k in ("m20", "m120", "m250"):
                z[k + "3"] = q[k] ** 3
        return z

    def kesit(s, i, H, bosluk=0, x=None, dis=None, tip="ols", genis=False, kilit_kotu=False):
        x, dis = s.x if x is None else x, s.dis if dis is None else dis
        a = i + bosluk
        y = s.lp.iloc[a + H] - s.lp.iloc[a]
        z = s.genis(i, genis == "kup") if genis else s.Z[i]
        if kilit_kotu:
            orn = matris(y, z, x, dis)[2].index
            k = orn[(s.kilit.iloc[a + H][orn] & (s.pay[orn] < m.TEMIZ)).values]
            y = y.copy()
            y[k] = y[orn].min()
        if tip == "lad":
            Y, A, D = matris(y, z, x, dis)
            if len(D) < 300:
                return None
            b = lad(Y, A)[1]
            return b, b, len(D), int((D.X >= m.ESIK).sum())
        q = m.regresyon(y, z, x, dis)
        return None if q is None else (q[0][0], q[1][0], q[2], q[3])

    def portfoy(s, i, H, kaliper=None):
        z = (s.genis(i) if kaliper else s.Z[i]).dropna()[m.Z_AD]     # 10. koşu: 250 seansı olmayan hisse düşer
        z = z.drop([k for k in s.dis if k in z.index])
        if len(z) < 300:
            return None
        pp, tt = s.pay.reindex(z.index), s.tem.reindex(z.index)
        te, ko = z.index[pp >= m.ESIK], z.index[(pp < m.TEMIZ) & (tt < m.TEMIZ)]
        zz, es = m.eslestir(z, te, ko)
        if kaliper:
            es = {}
            for k in te:
                yakin = ko[((zz.loc[ko, ["m20", "m120"]] - zz.loc[k, ["m20", "m120"]]).abs() <= kaliper).all(axis=1)]
                if len(yakin):
                    es[k] = np.sqrt(((zz.loc[yakin] - zz.loc[k]) ** 2).sum(axis=1)).nsmallest(m.KOMSU)
            if not es:
                return None
        g = s.r.iloc[i + 1:i + H + 1]
        f = pd.concat([g[k] - g[u.index].mean(axis=1) for k, u in es.items()], axis=1).mean(axis=1)
        return f.sum(), f.sum() / (m.nw_ss(f) * np.sqrt(H)), len(ko), len(es), f, es

    def kosu(s, fn, H, bosluk=0, adim=1, **kw):
        """Olay ve plasebo; plasebo penceresi 28.08'i aşmaz."""
        olay = fn(s.i1, H, **({"bosluk": bosluk} if bosluk else {}), **kw)
        P = [(i, fn(i, H, **({"bosluk": bosluk} if bosluk else {}), **kw)) for i in list(s.Z)[::adim] if i + bosluk + H <= s.i1]
        P = pd.DataFrame([[i, *v[:4]] for i, v in P if v is not None], columns=["i", "b", "t", "N", "tedavi"]).set_index("i")
        d = P.t - P.t.mean()
        return dict(b=float(olay[0]), t=float(olay[1]), N=int(olay[2]), tedavi=int(olay[3]), H=H, p=p_alt(olay[1], P.t), plasebo_n=len(P),
                    plasebo_ort_t=float(P.t.mean()), kritik5=float(d.quantile(.05)), kritik10=float(d.quantile(.10)), plasebo_ort_b=float(P.b.mean()),
                    plasebo_ss_b=float(P.b.std())), P


def fon_akimi(tefas: Path, ppf: Path, bas, son):
    """D12: ln(pay_son / pay_bas) kesiti, kurucu kümeli."""
    s = pd.read_csv(ppf).query("y == 0 and gri == 0").set_index("kod")
    f = [p for p in sorted(tefas.glob("info_YAT_2026*.parquet"))]
    d = pd.concat([pd.read_parquet(p, columns=["fonKodu", "tarih", "fiyat", "tedPaySayisi"]) for p in f])
    d["tarih"] = pd.to_datetime(d.tarih)
    d = d[d.fonKodu.isin(s.index) & d.tarih.isin([pd.Timestamp(bas), pd.Timestamp(son)])].drop_duplicates(["fonKodu", "tarih"])
    q, f = (d.pivot(index="fonKodu", columns="tarih", values=c) for c in ("tedPaySayisi", "fiyat"))
    q = q[(q > 0).all(axis=1)].dropna()
    y = np.log(q.iloc[:, 1] / q.iloc[:, 0])
    ham = y.copy()
    y = y.clip(*y.quantile([.01, .99]))
    A = s.loc[q.index, ["R_fon", "ozel_kredi", "karsi_taraf", "kisi_basi"]].assign(laum=np.log(s.aum_kesim))
    A = ((A - A.mean()) / A.std()).assign(sabit=1.0).dropna()
    y = y[A.index]
    X, k = A.values, s.kurucu[A.index]
    b = np.linalg.solve(X.T @ X, X.T @ y.values)
    u, inv, G = y.values - X @ b, np.linalg.inv(X.T @ X), k.nunique()
    S = sum(np.outer(v := X[(k == g).values].T @ u[(k == g).values], v) for g in k.unique())
    n, K = X.shape
    se = np.sqrt(np.diag(inv @ S @ inv) * G / (G - 1) * (n - 1) / (n - K))
    tl = (q.iloc[:, 1] - q.iloc[:, 0]) * f.loc[q.index].iloc[:, 0] / 1e9
    a = q.iloc[:, 0] * f.loc[q.index].iloc[:, 0] / 1e9
    return dict(N=n, kurucu=G, baslangic_mlr=a.sum(), net_akim_mlr=tl.sum(), net_akim_oran=tl.sum() / a.sum(), cikis_olan=int((tl < 0).sum()),
                medyan_ln=float(ham.median()), R2=float(1 - u @ u / ((y - y.mean()) ** 2).sum()),
                katsayi={c: dict(b=float(b[i]), t=float(b[i] / se[i])) for i, c in enumerate(A.columns)})


def garch(r):
    """GARCH(1,1), varyans hedefli; alfa ve beta ızgara ile."""
    def h_(x, v, a, b):
        h = np.empty(len(x))
        h[0] = v
        for i in range(1, len(x)):
            h[i] = v * (1 - a - b) + a * x[i - 1] ** 2 + b * h[i - 1]
        return h
    once = r[:m.SON].values - r[:m.SON].mean()
    v = once.var()
    en = max((-0.5 * (np.log(h := h_(once, v, a, b)) + once ** 2 / h).sum(), a, b) for a in np.arange(.01, .31, .02) for b in np.arange(.5, .98, .02) if a + b < .995)
    h = pd.Series(np.sqrt(h_(r.values - r[:m.SON].mean(), v, en[1], en[2]) * 252), index=r.index)
    return h, dict(alfa=float(en[1]), beta=float(en[2]))


def svg(h, yol):
    h = h["2026-01-01":] * 100
    W, B, L, T, ust = 760, 300, 46, 34, np.ceil(h.max() / 10) * 10
    X, Y = np.linspace(L, W - 12, len(h)), T + (B - T - 28) * (1 - h.values / ust)
    k = X[h.index.get_loc(m.SON)]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {B}" font-family="sans-serif" font-size="12" fill="#334">',
         f'<rect width="{W}" height="{B}" fill="#fff"/><text x="{L}" y="18" font-size="14">BIST 100 yıllık koşullu oynaklık (%), GARCH(1,1), 2026</text>']
    for v in np.arange(0, ust + 1, 10):
        y = T + (B - T - 28) * (1 - v / ust)
        o.append(f'<line x1="{L}" x2="{W-12}" y1="{y:.1f}" y2="{y:.1f}" stroke="#e3e6ea"/><text x="{L-8}" y="{y+4:.1f}" text-anchor="end">{v:.0f}</text>')
    for a in range(1, 11):
        j = h.index.searchsorted(pd.Timestamp(2026, a, 1))
        o.append(f'<text x="{X[j]:.0f}" y="{B-8}">{a:02d}</text>')
    o.append(f'<line x1="{k:.1f}" x2="{k:.1f}" y1="{T}" y2="{B-28}" stroke="#c0392b" stroke-dasharray="4 3"/><text x="{k-6:.0f}" y="{T+12}" text-anchor="end" fill="#c0392b">28 Ağustos</text>')
    o.append('<polyline fill="none" stroke="#1f3a5f" stroke-width="2" points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(X, Y)) + '"/></svg>')
    yol.write_text("\n".join(o), encoding="utf-8")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--panel", type=Path, required=True)
    a.add_argument("--tefas-dir", type=Path, required=True)
    a.add_argument("--out-dir", type=Path, default=Path(__file__).parents[1] / "data/processed")
    a = a.parse_args()
    od = a.out_dir
    SON = m.SON
    m.SON = m.BITIS                                              # oku() bu kez 14.10.2026'ya kadar okur
    w = m.oku(a.panel)
    m.SON = SON
    ham_lp = w["lp"]
    lp = ham_lp.copy()                                           # E4: pencere içi boş gün taşınır, son gün fiyatsız hisse düşer
    lp.loc[lp.index > SON] = ham_lp.ffill()
    lp.loc[lp.index > SON, ham_lp.columns[ham_lp.iloc[-1].isna()]] = np.nan
    w["lp"] = lp
    w["r"] = w["lp"].diff()
    e = pd.read_csv(od / "module3_stock_exposure.csv").set_index("kod")
    S = pd.read_csv(od / "module5_sample.csv", keep_default_na=False, na_values=[""]).set_index("kod")
    c = Calisma(w, e, set(S.index[S.rol == "merkez"]))
    H, lp, i1 = c.H, c.lp, c.i1
    J = {}

    # Ana sonuç (D5-D7)
    ka, Pa = c.kosu(c.kesit, H)
    kb, Pb = c.kosu(c.portfoy, H, adim=3)
    olay_b = c.portfoy(i1, H)
    ikisi = [ka["p"] < .05, kb["p"] < .05]
    J["D7_etiket"] = "görünen fon payı yüksek hisseler daha çok düştü" if all(ikisi) else "yönteme bağlı" if any(ikisi) else "ayrışma gösterilemedi"
    J["ana"] = dict(kesit=ka, portfoy=kb, on_puan_log=ka["b"] * 10,
                    portfoy_tedavi=float(c.r.iloc[i1 + 1:][list(olay_b[5])].sum().mean()),
                    portfoy_kontrol=float(np.mean([c.r.iloc[i1 + 1:][u.index].sum().mean() for u in olay_b[5].values()])))
    y = lp.iloc[-1] - lp.iloc[i1]
    tam = m.regresyon(y, c.Z[i1], c.x, c.dis)

    # Sağlamlık (D11)
    K = {}
    ara = set(c.pay.index[(c.pay >= m.TEMIZ) & (c.pay < m.ESIK)])
    ag = pd.read_csv(od / "module3_stock_exposure_agu.csv").set_index("kod")
    apay, atem = (ag[k].reindex(lp.columns).fillna(0) for k in ("dolasim_payi", "teminat_dolasim_payi"))
    K["1 merkez dahil"] = c.kosu(c.kesit, H, dis=c.teminatli(c.pay, c.tem))[0]
    K["2 sermaye paydası"] = c.kosu(c.kesit, H, x=c.ser)[0]
    K["3 ikili tedavi"] = c.kosu(c.kesit, H, x=(c.pay >= m.ESIK) * 1.0, dis=c.dis | ara)[0]
    for g in LISTE_DISI_GRUP:
        K[f"4 {g} dışarıda"] = c.kosu(c.kesit, H, adim=3, dis=c.dis | set(c.pay.index[(c.kur == g.upper()) & (c.pay >= m.TEMIZ)]))[0]
    K["5 kısa pencere"] = c.kosu(c.kesit, m.KISA)[0]
    bos = lp.index.get_loc(pd.Timestamp("2026-09-14")) - i1
    assert bos == 11 and lp.index[i1 + bos + m.CEKIRDEK] == pd.Timestamp("2026-09-30") and lp.index[i1 + m.KISA] == pd.Timestamp("2026-09-16")
    K["6 çekirdek pencere"] = c.kosu(c.kesit, m.CEKIRDEK, bosluk=bos)[0]
    K["7 31.08 portföyü (post-hoc yayım)"] = c.kosu(c.kesit, H, x=apay.clip(upper=m.TAVAN), dis=c.merkez | c.teminatli(apay, atem))[0]
    K["8 teminat eklenmiş"] = c.kosu(c.kesit, H, x=(c.pay + c.tem).clip(upper=m.TAVAN), dis=c.merkez)[0]
    K["9 medyan regresyon"] = c.kosu(c.kesit, H, adim=3, tip="lad")[0]
    K["10a geri dönüş, kesit"] = c.kosu(c.kesit, H, genis=True)[0]
    K["10b geri dönüş, dar komşu"] = c.kosu(c.portfoy, H, adim=3, kaliper=0.5)[0]
    K["11 kilit en kötü durum"] = c.kosu(c.kesit, H, kilit_kotu=True)[0]
    zorunlu = ("2 ", "3 ", "6 ", "10")
    bozan = [k for k, v in K.items() if v["b"] >= 0 or (k.startswith(zorunlu) and v["p"] > .10)]
    J["saglamlik"] = K
    J["saglam_etiket"], J["bozan_kosular"] = ("tanıma bağlı" if bozan else "sağlam"), bozan

    # E3 tek hisse tanısı
    te = list(S.index[S.rol == "tedavi"])
    tek = {k: m.regresyon(y, c.Z[i1], c.x, c.dis | {k}) for k in te}
    J["tek_hisse"] = {k: dict(b=float(v[0][0]), t=float(v[1][0]), p=p_alt(v[1][0], Pa.t)) for k, v in tek.items()}

    # Bozuk seri tanısı (kilitten sonra eklendi, kurala girmez)
    esas, c.dis = c.dis, c.dis | BOZUK_SERI
    J["bozuk_seri_haric"] = {"kesit": c.kosu(c.kesit, H, adim=3)[0], "portfoy": c.kosu(c.portfoy, H, adim=3)[0], "10a": c.kosu(c.kesit, H, adim=3, genis=True)[0]}
    c.dis = esas

    # Sonuç itirazlarından doğan tanılar (kural dışı)
    kf, dar = olay_b[4], c.portfoy(i1, H, kaliper=0.5)[5]
    J["tani"] = dict(
        portfoy_ham_CAR_p=float((1 + (Pb.b - Pb.b.mean() <= kb["b"]).sum()) / (1 + len(Pb))),
        portfoy_t_gecikme={L: float(kf.sum() / (m.nw_ss(kf, L) * np.sqrt(H))) for L in (0, 5, 10, 15)},
        plasebo_en_dusuk={"kesit_t": float(Pa.t.min()), "portfoy_t": float(Pb.t.min()), "portfoy_CAR": float(Pb.b.min())},
        plasebo_16_tedavi=dict(n=int((Pa.tedavi >= 15).sum()), en_dusuk_t=float(Pa.t[Pa.tedavi >= 15].min()), p_kesit=p_alt(ka["t"], Pa.t[Pa.tedavi >= 15]), p_portfoy=p_alt(kb["t"], Pb.t[Pb.tedavi >= 15])),
        dar_komsu_hisseleri=sorted(dar), dar_hisseler_ana_eslesmeyle=float(np.mean([(c.r[k] - c.r[olay_b[5][k].index].mean(axis=1)).iloc[i1 + 1:].sum() for k in dar])),
        gunluk_birikimli_beta={str(lp.index[i1 + h].date()): float(m.regresyon(lp.iloc[i1 + h] - lp.iloc[i1], c.Z[i1], c.x, c.dis)[0][0]) for h in range(1, H + 1)},
        gunluk_birikimli_portfoy={str(k.date()): float(v) for k, v in kf.cumsum().items()})
    kotu, orn = y.copy(), matris(y, c.Z[i1], c.x, c.dis)[2].index
    kotu[[k for k in orn if c.kilit.iloc[-1][k] and c.pay[k] < m.ESIK]] = y[orn].min()
    q = m.regresyon(kotu, c.Z[i1], c.x, c.dis)
    # Bağımsız denetimden doğan tanılar (kural dışı)
    hf = pd.Series({k: (c.r[k] - c.r[u.index].mean(axis=1)).iloc[i1 + 1:].sum() for k, u in olay_b[5].items()})
    iki = c.dis | set(c.pay.index[c.kur.isin(["TERA", "BULLS"]) & (c.pay >= m.TEMIZ)])
    J["denetim_tani"] = dict(
        portfoy_kisa_pencere=c.kosu(c.portfoy, m.KISA, adim=3)[0],
        kurucu_farki={k: dict(hisse=len(v), fark=float(v.mean())) for k, v in hf.groupby(c.kur[hf.index])},
        tera_bulls_birlikte_disarida=c.kosu(c.kesit, H, adim=3, dis=iki)[0],
        gecmis_getiri_kupu=c.kosu(c.kesit, H, adim=3, genis="kup")[0],
        min_max_esit_ve_dususte_son_gun=sorted(k for k in S.index[S.rol.isin(["tedavi", "ara", "kontrol", "merkez"])] if w["min"].iloc[-1][k] == w["max"].iloc[-1][k] and c.r.iloc[-1][k] < np.log(.92)),
        beta_payi_18_09=float(m.regresyon(lp.loc["2026-09-18"] - lp.iloc[i1], c.Z[i1], c.x, c.dis)[0][0] / ka["b"]))
    J["tani"]["kilit_en_kotu_ara_dahil"] = dict(b=float(q[0][0]), t=float(q[1][0]))

    # Hisse tablosu: evreler ve kilit (D2, D10)
    U = [SON] + [pd.Timestamp(t) for _, t in EVRE]
    R = pd.DataFrame({n: lp.loc[U[j + 1]] - lp.loc[U[j]] for j, (n, _) in enumerate(EVRE)})
    R["toplam"] = y
    pen = slice(i1 + 1, None)
    R["taban_gun"], R["kilit_gun"], R["son_gun_kilitli"] = c.taban.iloc[pen].sum(), c.kilit.iloc[pen].sum(), c.kilit.iloc[-1]
    R["son_gun_taban"], R["hacimsiz_gun"] = c.taban.iloc[-1], (w["hacim"].iloc[pen] <= 0).sum()
    R.insert(0, "rol", S.rol.reindex(R.index))
    R.insert(1, "pay", c.pay)
    R = R[R.rol.notna()]
    es = [k for u in olay_b[5].values() for k in u.index]
    gr = {"tedavi": te, "eslesen_kontrol": es, "ara": list(R.index[R.rol == "ara"]), "kontrol": list(R.index[R.rol == "kontrol"]), "merkez": sorted(c.merkez), "banka": m.BANKA}
    say = [n for n, _ in EVRE] + ["toplam"]
    J["evreler"] = {g: {**R.loc[l, say].mean().to_dict(), "medyan_toplam": R.loc[l, "toplam"].median(), "n": len(l)} for g, l in gr.items()}
    lx = np.log(pd.read_parquet(a.panel, columns=["tarih", "xu100"], filters=[("tarih", ">=", m.VERI_BAS), ("tarih", "<=", m.BITIS)]).groupby("tarih").xu100.first())
    J["evreler"]["xu100"] = {n: float(lx[U[j + 1]] - lx[U[j]]) for j, (n, _) in enumerate(EVRE)} | {"toplam": float(lx[U[-1]] - lx[SON])}
    J["kilit"] = {g: dict(hisse=len(set(l)), taban_orani=R.loc[sorted(set(l)), "taban_gun"].mean() / H, kilit_orani=R.loc[sorted(set(l)), "kilit_gun"].mean() / H,
                          son_gun_kilitli=sorted(k for k in set(l) if R.son_gun_kilitli[k]), son_gun_taban=sorted(k for k in set(l) if R.son_gun_taban[k])) for g, l in gr.items()}
    J["merkez"] = R[R.rol == "merkez"].sort_values("toplam").drop(columns="rol").to_dict("index")
    ic = R[R.rol.isin(["tedavi", "ara", "kontrol"])].toplam.rank()
    J["dagilim"] = dict(orneklem=len(ic), en_cok_dusen_20=ic.nsmallest(20).index.tolist(), tedavi_en_cok_dusen_20de=int((ic[te] <= 20).sum()),
                        tedavi_sira={k: int(ic[k]) for k in ic[te].sort_values().index}, kontrol_medyanindan_az_dusen=int((R.toplam[te] > R.toplam[gr["kontrol"]].median()).sum()),
                        kontrol_yarisindan_fazla_dusen=int((R.toplam[gr["kontrol"]] < np.log(.5)).sum()), tedavi_yarisindan_fazla_dusen=int((R.toplam[te] < np.log(.5)).sum()))
    J["eksik_fiyat"] = sorted(k for k in S.index[S.rol.isin(["tedavi", "ara", "kontrol"])] if pd.isna(ham_lp.iloc[-1].get(k, np.nan)))

    # D8 bankalar
    pl = pd.read_csv(od / "module5_placebo.csv")
    J["banka"] = dict(delta=float(tam[0][1]), t=float(tam[1][1]), plasebo_b_yuzdelik=float((pl.bBANKA < tam[0][1]).mean()), plasebo_t_yuzdelik=float((pl.tBANKA < tam[1][1]).mean()),
                      hisse=R.loc[m.BANKA, say].round(4).to_dict("index"), boy_egimi=float(tam[0][2]), boy_t=float(tam[1][2]), boy_plasebo_b_yuzdelik=float((pl.bBOY < tam[0][2]).mean()))
    eg = {}
    for j, (n, _) in enumerate(EVRE):
        q = m.regresyon(R[n].reindex(lp.columns), c.Z[i1], c.x, c.dis)
        eg[n] = dict(bX=float(q[0][0]), bBANKA=float(q[0][1]))
    J["evre_katsayi"] = eg

    # D12, D13
    J["fon_akimi"] = {"olay": fon_akimi(a.tefas_dir, od / "module1_ppf_scores.csv", SON, m.BITIS),
                      "onceki_33_seans": fon_akimi(a.tefas_dir, od / "module1_ppf_scores.csv", lp.index[i1 - H], SON)}
    h, gp = garch(lx.diff().dropna())
    J["garch"] = gp | dict(yillik_28_08=float(h[SON]), en_yuksek=float(h[SON:].max()), en_yuksek_gun=str(h[SON:].idxmax().date()), son=float(h.iloc[-1]))
    svg(h, od / "module5_garch.svg")

    # Sunumla çapraz kontrol
    pr, fl = np.exp(lp), w["hao_pd"].loc[SON]
    gun = lambda t: (pr.loc[t] / pr.iloc[pr.index.get_loc(pd.Timestamp(t)) - 1] - 1)
    ay = pr.loc["2026-09-30"] / pr.loc["2026-08-31"] - 1
    ag_ = lambda v, l: float((v[l] * fl[l]).sum() / fl[l].sum())
    sira = fl.dropna().sort_values(ascending=False).index
    ms = [k for k in sira if k not in c.merkez][:30]
    J["sunum"] = {"xu100_eylul": float(np.exp(lx["2026-09-30"] - lx["2026-08-31"]) - 1), "xu100_16eyl": float(np.exp(lx.diff()["2026-09-16"]) - 1), "xu100_17eyl": float(np.exp(lx.diff()["2026-09-17"]) - 1),
                  "xu100_16eyl_kapanis": float(np.exp(lx["2026-09-16"])), "banka_sepeti_17eyl": ag_(gun("2026-09-17"), m.BANKA), "ilk30_eylul_vekil": ag_(ay, sira[:30]), "ilk30_merkezsiz_eylul_vekil": ag_(ay, ms),
                  "ilk100_disi_eylul_vekil": ag_(ay.dropna(), [k for k in sira[100:] if pd.notna(ay[k])])}

    # Kabul denetimleri
    r1 = {}
    z0 = c.Z[i1].reindex(S.index)
    r1["X_Z_ornek_dosyasiyla_ayni"] = bool(np.allclose(z0[m.Z_AD], S[m.Z_AD].astype(float), atol=1e-4, equal_nan=True) and np.allclose(c.x.reindex(S.index), S.X, atol=1e-4))
    r1["plasebo_dosyayla_ayni"] = bool(len(pl) == len(Pa) and np.allclose(pl.tX, Pa.t, atol=2e-5) and np.allclose(pl.portfoy_t.dropna(), Pb.t, atol=2e-5))
    r1["eslesme_ayni"] = all(" ".join(olay_b[5][k].index) == S.eslesen[k] for k in te)
    rng, bz = np.random.default_rng(5), dict(w)
    for k in ("lp", "hacim", "pd", "hao_pd", "min", "max"):
        q = w[k].copy()
        q.iloc[i1 + 1:] = q.iloc[i1 + 1:] * rng.uniform(.2, 2, q.iloc[i1 + 1:].shape)
        bz[k] = q
    bz["r"] = bz["lp"].diff()
    bz["rm"] = w["rm"].where(w["rm"].index <= SON, 0.5)
    c2 = object.__new__(Calisma)
    c2.__dict__.update(c.__dict__)
    idx = list(c.Z)[::40] + [i1]
    c2.w, c2.lp, c2.r, c2.Z = bz, bz["lp"], bz["r"], {i: m.ozellik(bz, i) for i in idx}
    r1["olay_sonrasi_bozma"] = bool(all(c2.Z[i].equals(c.Z[i]) for i in idx) and all(c2.kesit(i, H) == c.kesit(i, H) for i in idx if i + H <= i1)
                                    and all(c2.portfoy(i, H)[1] == c.portfoy(i, H)[1] for i in idx if i + H <= i1) and c2.kesit(i1, H) != c.kesit(i1, H))
    r2 = float((R[[n for n, _ in EVRE]].sum(axis=1) - R.toplam).abs().max())
    q = pd.read_parquet(a.panel, columns=["kod", "tarih", "kapanis", "kapanis_d"], filters=[("tarih", ">=", SON), ("tarih", "<=", m.BITIS)])
    q["kod"] = q.kod.str.upper()
    q = q.sort_values(["kod", "tarih"])
    g = q.groupby("kod")
    q["r"], q["carpan"] = q.kapanis_d / g.kapanis_d.shift() - 1, (q.kapanis_d / q.kapanis) / (g.kapanis_d.shift() / g.kapanis.shift())
    kayit = lambda v: [dict(kod=t.kod, tarih=str(t.tarih.date()), r=round(t.r, 4), carpan=round(t.carpan, 4), rol=str(S.rol.get(t.kod, "yok"))) for t in v.itertuples()]
    ser, asan = q[(q.carpan - 1).abs() > .004], q[q.r.abs() > .102]
    Y, A, D = matris(y, c.Z[i1], c.x, c.dis)                     # bağımsız uygulama: tek değişkenli izdüşüm (Frisch–Waugh) ve HC3
    kx = D.columns.get_loc("X") + 1
    Q, _ = np.linalg.qr(np.delete(A, kx, 1))
    xr, yr = A[:, kx] - Q @ (Q.T @ A[:, kx]), Y - Q @ (Q.T @ Y)
    b_ = xr @ yr / (xr @ xr)
    u_ = (yr - b_ * xr) / (1 - (Q ** 2).sum(1) - xr ** 2 / (xr @ xr))
    t_ = b_ / (np.sqrt((xr ** 2 * u_ ** 2).sum()) / (xr @ xr))
    ii = list(c.Z)[300]
    ys = lp.iloc[ii + H] - lp.iloc[ii]
    b0, b1 = m.regresyon(ys, c.Z[ii], c.x, c.dis)[0][0], m.regresyon(ys - 1.0 * c.x, c.Z[ii], c.x, c.dis)[0][0]
    # Etkisiz ret oranı. Dağılım, sınanan pencereyle çakışmayan pencerelerden kurulur; "kaymasiz" sınanan t'den o dağılımın ortalamasını da çıkarır.
    # "ham" D6'nın kendisidir. "karistirma": olay penceresinde X hisseler arasında rastgele dağıtılır, D6 kuralı uygulanır.
    def red(P, k):
        o = {}
        for i, t in P.t.items():
            q = P.t[np.abs(P.index - i) >= H]
            o[i] = p_alt(t - k * q.mean(), q) < .05
        return pd.Series(o)
    ret = {f"{ad}_{n}": float(red(P, k).mean()) for ad, P in (("kesit", Pa), ("portfoy", Pb)) for n, k in (("kaymasiz", 1), ("ham", 0))}
    ret["ikisi_kaymasiz"] = float((red(Pa, 1).reindex(Pb.index) & red(Pb, 1)).mean())
    rng = np.random.default_rng(11)
    kaldirac = (Q ** 2).sum(1)
    tk = np.empty(2000)
    for q in range(len(tk)):
        v = rng.permutation(A[:, kx])
        v = v - Q @ (Q.T @ v)
        g_ = v @ yr / (v @ v)
        tk[q] = g_ * (v @ v) / np.sqrt((v ** 2 * ((yr - g_ * v) / (1 - kaldirac - v ** 2 / (v @ v))) ** 2).sum())
    ret["karistirma"], ret["karistirma_en_dusuk_t"] = float(np.mean([p_alt(t, Pa.t) < .05 for t in tk])), float(tk.min())
    J["acceptance_checks"] = {
        "1_yeniden_uretim_ve_bozma": dict(gecti=all(r1.values()), **r1),
        "2_evre_toplami": dict(gecti=r2 < 1e-9, en_buyuk_fark=r2),
        "3_sermaye_islemi_ve_limit": dict(gecti=bool((ser.r.abs() <= .102).all()), sermaye_islemi=kayit(ser), limit_asan=kayit(asan)),
        "4_bagimsiz_regresyon": dict(gecti=bool(abs(b_ - ka["b"]) < 1e-9 and abs(t_ - ka["t"]) < 1e-9), b=float(b_), t=float(t_)),
        "5_sentetik": dict(gecti=bool(abs(b1 - b0 + 1) < 1e-9 and all(.02 <= ret[k] <= .10 for k in ("kesit_kaymasiz", "portfoy_kaymasiz")) and all(ret[k] <= .10 for k in ("kesit_ham", "portfoy_ham", "karistirma"))), eklenen=-1.0, geri_gelen=float(b1 - b0), etkisiz_ret=ret)}
    J["tumu_gecti"] = all(v["gecti"] for v in J["acceptance_checks"].values())
    R.index.name = "kod"
    R.round(5).to_csv(od / "module5_returns.csv")
    d = lambda v: v.item() if hasattr(v, "item") else str(v)
    (od / "module5_results.json").write_text(json.dumps(J, indent=1, ensure_ascii=False, default=d), encoding="utf-8")
    print(json.dumps(J, indent=1, ensure_ascii=False, default=d))


if __name__ == "__main__":
    main()
