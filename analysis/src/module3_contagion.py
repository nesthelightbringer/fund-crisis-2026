"""Modül 3, adım 3: çok turlu yangın satışı ağı (Greenwood-Landier-Thesmar 2015 uyarlaması).

Tasarım MODULE3.md'de kilitlidir; bu dosya yalnız uygular. Simülasyondur, tespit değildir.
Düğüm fon, sonuç kurucu düzeyindedir. TL birimi: TL. Tek süreç, tek çekirdek.
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import json
import re
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
import pandas as pd

from module2_liquidity_mismatch import piyasa

KURUCU = ["TERA", "PUSULA", "HEDEF", "ATLAS", "PARDUS", "BULLS", "A1 CAPITAL"]
GYF = {"UKA", "TPKGY"}
TUR, TOL = 50, 1e-6
RAPOR_SONRASI = {"2026-07-31": "2026-08-03", "2026-08-31": "2026-09-01"}
NAKIT_TEFAS = ["tr", "btaa", "btas", "tpp", "bpp", "vm", "vmtl", "vmd", "kh", "khtl"]


@dataclass
class Ag:
    """Fon x hisse durumu. H: adet; W: ağ içi fon payı (tutan x hedef, TL); X: ağ dışı fon payı (TL)."""
    fon: list
    kur: np.ndarray            # kurucu indeksi
    E: np.ndarray              # NAV
    C: np.ndarray              # nakit benzeri (hisse teminatlı repo hariç)
    D: np.ndarray              # repo + para piyasası borcu
    H: np.ndarray
    F: np.ndarray              # işaretli vadeli tutar (TL)
    W: np.ndarray
    X: np.ndarray
    kod: list
    P: np.ndarray
    sig: np.ndarray
    V: np.ndarray
    Vmed: np.ndarray
    pay: np.ndarray            # şirketin pay sayısı
    dolasim: np.ndarray        # fiili dolaşım (adet)
    Ri: np.ndarray             # hisse teminatlı ters repo: fon, hisse, borç, teminat adedi
    Rk: np.ndarray
    Rd: np.ndarray
    Ra: np.ndarray
    gyf: np.ndarray            # C içindeki TRYTALP00036 işlemi
    ost: np.ndarray            # C içindeki özel sektör kâğıdı teminatlı repo
    gorunen: np.ndarray        # raporu okunan fon
    ppf: np.ndarray
    ek: dict = field(default_factory=dict)

    @property
    def ici(self):             # aynı kurucunun iki görünen fonu arasındaki pay
        g = self.gorunen
        return (self.kur[:, None] == self.kur[None, :]) & g[:, None] & g[None, :]

    @property
    def dis(self):             # dış yatırımcı NAV'ı
        return self.E - (self.W * self.ici).sum(axis=0)


@dataclass(frozen=True)
class Ayar:
    model: str = "A"
    Y: float = 1.0
    beta: float = 0.0
    hacim: str = "ort"
    esik: float | None = None          # None: T0; 0.90: T1
    q_ust: bool = True                 # çift sayma: toplam / en büyük
    sira: str = "nakit"                # "orantili": baştan orantılı
    borc_kapat: bool = False
    k_hisse: bool = True
    k_pay: bool = True
    k_teminat: bool = True
    denetle: bool = False
    siki: bool = False                 # True: satış da bitene kadar sürer (kilitli kural yalnız ek zarara bakar)


def dusus(g: Ag, Q, a: Ayar):
    """Kümülatif satış Q (TL, başlangıç fiyatıyla) için oransal fiyat kaybı."""
    qv = Q / (g.V if a.hacim == "ort" else g.Vmed)
    return -np.expm1(-a.Y * g.sig * (np.sqrt(qv) if a.model == "A" else qv))


def kos(g: Ag, sok: np.ndarray, a: Ayar = Ayar(), kaynak: int | None = None, zorla: np.ndarray | None = None, kayip: np.ndarray | None = None) -> dict:
    """sok: fon başına itfa (TL). zorla: baştan satılacak teminat (repo indeksleri, T2). kayip: tur 1'de silinen nakit benzeri (T2, %100 ucu)."""
    n, k = g.H.shape
    H, C, D, W, X = g.H.copy(), g.C.copy(), g.D.copy(), g.W.copy(), g.X.copy()
    Rd, Ra, P, E = g.Rd.copy(), g.Ra.copy(), g.P.copy(), g.E - sok
    lam = np.divide(g.D, g.E, out=np.zeros(n), where=g.E > 0)
    if a.borc_kapat and kaynak is not None:
        lam = np.where((g.kur == kaynak) & g.gorunen, 0.0, lam)
        aktif = sok > 0
    else:
        aktif = np.zeros(n, bool)
    disk = (g.kur != kaynak) if kaynak is not None else np.zeros(n, bool)     # kaynak dışındakiler
    sat_W, ayni = ~g.ici, g.kur[:, None] == g.kur[None, :]
    if not a.k_pay:                                                          # kurucular arası pay bağı kapalı
        sat_W = sat_W & (g.kur[:, None] == g.kur[None, :])
    qf, qc = np.zeros(k), np.zeros(k)
    ir, pd_, L, Lici, Lgor, acik = sok.copy(), np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    oran0 = np.divide(Ra * g.P[g.Rk], Rd, out=np.full(len(Rd), np.inf), where=Rd > 0) if len(Rd) else np.zeros(0)
    tetik = np.zeros(len(Rd), bool) if zorla is None else zorla.copy()
    ilk_tetik = None
    iz, hata = [], 0.0
    odenen_itfa = np.zeros(n)
    Lkanal = dict(hisse=np.zeros(n), pay=np.zeros(n), teminat=np.zeros(n))
    for tur in range(1, TUR + 1):
        if a.borc_kapat:
            hedefD = np.where(aktif, 0.0, lam * np.maximum(E, 0))
        else:
            hedefD = lam * np.maximum(E, 0)
        pd_ = np.maximum(D - hedefD, 0.0)
        ihtiyac = ir + pd_
        repo_i = np.bincount(g.Ri, Rd * ~tetik, n) if len(Rd) else np.zeros(n)
        Ws = np.where(sat_W, W, 0.0)
        hv = H @ P
        satilabilir = hv + Ws.sum(axis=1) + X
        if a.sira == "nakit":
            c = np.minimum(C, ihtiyac)
            r = np.minimum(repo_i, ihtiyac - c)
            kalan = np.maximum(ihtiyac - c - r, 0.0)                         # kayan nokta kalıntısı eksi satış üretmesin
        else:
            top = C + repo_i + satilabilir
            f = np.minimum(1.0, np.divide(ihtiyac, top, out=np.zeros(n), where=top > 0))
            c, r, kalan = f * C, f * repo_i, f * satilabilir
        f = np.minimum(1.0, np.divide(kalan, satilabilir, out=np.zeros(n), where=satilabilir > 0))
        dH = H * f[:, None]
        dW, dX = Ws * f[:, None], X * f
        # teminat satışı
        if len(Rd):
            rf = np.divide(r, repo_i, out=np.zeros(n), where=repo_i > 0)[g.Ri] * ~tetik
            Rd, Ra = Rd * (1 - rf), Ra * (1 - rf)
            dR = np.where(tetik, np.minimum(Ra, Rd / P[g.Rk]), 0.0)
        else:
            dR = np.zeros(0)
        yqf, yqc = qf + dH.sum(axis=0), qc + (np.bincount(g.Rk, dR, k) if len(Rd) else 0.0)
        q = np.minimum(yqf + yqc if a.q_ust else np.maximum(yqf, yqc), g.pay)
        P2 = np.minimum(P, g.P * (1 - dusus(g, q * g.P, a)))
        ort = (P + P2) / 2
        gelirH = dH @ ort
        zH = dH @ (P - ort) + (H - dH) @ (P - P2) + g.F @ ((P - P2) / g.P)
        if not a.k_hisse:                                                    # başka kurucular fiyat zararı yazmaz
            gelirH = np.where(disk, dH @ P, gelirH)
            zH = np.where(disk, 0.0, zH)
        H, qf, qc = H - dH, yqf, yqc
        zR = np.zeros(n)
        if len(Rd):
            tahsil = dR * ort[g.Rk]
            Rd, Ra = Rd - tahsil, Ra - dR
            bitti = tetik & (Ra <= 1e-9) & (Rd > 0)
            zR = np.bincount(g.Ri, np.where(bitti, Rd, 0.0), n)
            Rd = np.where(bitti, 0.0, Rd)
            C = C + np.bincount(g.Ri, tahsil, n)
        if tur == 1 and kayip is not None:
            C, zR = C - kayip, zR + kayip
        # fon payı zararı: L = z + (W/E) L
        W, X = W - dW, X - dX
        z = zH + zR
        pay = np.divide(W, E[None, :], out=np.zeros_like(W), where=E[None, :] > 0)
        if not a.k_pay:
            pay = np.where(g.kur[:, None] == g.kur[None, :], pay, 0.0)
        z = np.minimum(z, np.maximum(E, 0) + 0.0) if not W.any() else z
        l = np.linalg.solve(np.eye(n) - pay, z) if pay.any() else z
        tas = np.maximum(l - np.maximum(E, 0), 0)                            # NAV'ı aşan zarar: açık
        l = l - tas
        gec = pay * l[None, :]
        acik += tas
        W = W - gec
        L += l
        Lici += (gec * ayni).sum(axis=0)                                     # kurucu içi zarar bir kez sayılır (eksik hedef dahil)
        Lgor += (gec * g.ici).sum(axis=0)
        Lkanal["hisse"] += zH; Lkanal["teminat"] += zR; Lkanal["pay"] += gec.sum(axis=1)
        E = E - l
        # ödemeler: itfa ve borç orantılı
        gelir = c + r + gelirH + dW.sum(axis=1) + dX
        C = C - c
        po = np.divide(np.minimum(gelir, ihtiyac), ihtiyac, out=np.zeros(n), where=ihtiyac > 0)
        C += np.maximum(gelir - ihtiyac, 0)
        odenen_itfa += ir * po
        D = D - pd_ * po
        ir = ir * (1 - po)
        yeni = dW.sum(axis=0)                                                # hedef fona yeni itfa
        yb = np.minimum(a.beta * np.maximum(l, 0), np.maximum(E, 0))         # kazanç (kısa vadeli pozisyon) itfa doğurmaz
        ir, E = ir + yeni + yb, E - yeni - yb
        iz.append(l.sum())
        if a.denetle:                                                        # varlık - borç - ödenecek itfa = NAV
            v = C + (np.bincount(g.Ri, Rd, n) if len(Rd) else 0) + H @ P2 + W.sum(axis=1) + X - D - ir + g.ek["kalan"] - (g.F @ ((g.P - P2) / g.P))
            hata = max(hata, float(np.abs(v - (E - acik))[tas == 0].max() / g.E.sum()))
        P = P2
        if a.esik and a.k_teminat and len(Rd):
            o = np.divide(Ra * P[g.Rk], Rd, out=np.full(len(Rd), np.inf), where=Rd > 0)
            y = (o < a.esik) & (oran0 >= a.esik) & ~tetik
            if y.any() and ilk_tetik is None:
                ilk_tetik = (tur, sorted({g.kod[j] for j in g.Rk[y]}))
            tetik |= y
        satis = dH.sum() + dR.sum() + yeni.sum()
        bekleyen = tetik.any() and (Rd[tetik] > 0).any()
        if l.sum() < TOL * g.E.sum() and (not a.siki or (satis < 1 + 1e-9 * (g.H.sum() + 1) and not bekleyen)):
            break
    kz = np.array([L[g.kur == j].sum() - Lici[g.kur == j].sum() for j in range(len(KURUCU))])
    kg = np.array([L[(g.kur == j) & g.gorunen].sum() - Lgor[g.kur == j].sum() for j in range(len(KURUCU))])
    qv = (np.minimum(qf + qc, g.pay) if a.q_ust else np.maximum(qf, qc)) * g.P / g.V
    dl = 1 - P / g.P
    hz = (g.H * g.P * dl)
    return dict(fon_zarar=L, kurucu_zarar=kz, kurucu_zarar_gorunen=kg, dusus=dl, qf=qf, qc=qc, qv=qv, tur=tur, yakinsadi=bool(l.sum() < TOL * g.E.sum()), iz=np.array(iz),
                odenmeyen=ir, odenmeyen_borc=np.maximum(D - lam * np.maximum(E, 0), 0), acik=acik, E=E, D=D, H=H, P=P, tetik=tetik, ilk_tetik=ilk_tetik,
                kanal=Lkanal, hata=hata, qv1_payi=float(hz[:, qv > 1].sum() / hz.sum()) if hz.sum() > 0 else 0.0, odenen=odenen_itfa)


# ------------------------------------------------------------------ veri

def yukle(veri: Path, tefas: Path, panel: pd.DataFrame, gun: str, senaryo: str = "U0") -> Ag:
    oku = lambda ad: pd.read_csv(veri / f"module3_{ad}.csv", keep_default_na=ad != "equity")
    t = lambda x: x[x.tarih == gun]
    kaps = t(oku("coverage")).set_index("kod")
    B = t(oku("balance")).query("mutabik").set_index("fon")          # mutabık olmayan rapor okunmamış sayılır
    kur = kaps.kurucu.to_dict()
    fon = [f for f in B.index if f in kur]                                   # TMV listede değil: SPK evreni dışında
    B = B.loc[fon].fillna(0.0) if set(B.columns) else B
    h = t(oku("equity")); h = h[h.fon.isin(fon) & (h.bolum != "odunc")]
    pz = piyasa(panel, pd.Timestamp(gun))
    son = panel[panel.tarih == gun].set_index("kod")
    pz = pz.loc[pz.index.isin(son.index) & (pz.sigma > 0) & (pz.adv > 0) & (pz.fiili_dolasim_adet > 0)]
    f = t(oku("funding")); f = f[f.fon.isin(fon)]
    v = t(oku("futures")); v = v[v.fon.isin(fon)].assign(kod=lambda x: x.sozlesme.str.extract(r"^F_(.+?)\d{4}$")[0])
    v = v[v.kod.isin(pz.index)]
    rr = f[f.bolum.isin(["ters_repo", "sozlesme"])]
    hr = rr[rr.kod.isin(pz.index) & (rr.bolum == "ters_repo")]
    kodlar = sorted(set(h.kod[h.kod.isin(pz.index)]) | set(hr.kod) | set(v.kod) | (set(pz.index) if senaryo == "U3" else set()))
    eksik = [] if senaryo == "U0" else [k for k in kaps.index if k not in fon and kaps.durum[k] != "TEFAS'ta yok"]
    D_ = pd.concat([pd.read_parquet(x) for x in sorted(tefas.glob("dist_YAT_*.parquet"))[-5:]])
    I_ = pd.concat([pd.read_parquet(x, columns=["fonKodu", "tarih", "portfoyBuyukluk"]) for x in sorted(tefas.glob("info_YAT_*.parquet"))[-5:]])
    I_ = I_[pd.to_datetime(I_.tarih) == RAPOR_SONRASI[gun]].drop_duplicates("fonKodu").set_index("fonKodu").portfoyBuyukluk.astype(float)
    dd = D_[pd.to_datetime(D_.tarih) == gun].drop_duplicates("fonKodu").set_index("fonKodu").drop(columns=["fonUnvan", "tarih"]).apply(pd.to_numeric, errors="coerce").fillna(0.0)
    if senaryo == "U1":                                                      # okunan hissesi olmayan kurucu dışarıda
        var = h[h.kod.isin(pz.index)].assign(k=lambda x: x.fon.map(kur)).groupby("k").deger.sum()
        eksik = [k for k in eksik if var.get(kur[k], 0) > 0]
    eksik = [k for k in eksik if k in I_.index and I_[k] > 0 and k in dd.index]
    tum = fon + eksik
    fi, ki = {x: i for i, x in enumerate(tum)}, {x: i for i, x in enumerate(kodlar)}
    n, k = len(tum), len(kodlar)
    p = pz.loc[kodlar]
    P = p.kapanis.values.astype(float)
    H, F = np.zeros((n, k)), np.zeros((n, k))
    sabit = np.zeros(n)
    for a, b_, adet, deger in zip(h.fon, h.kod, h.adet, h.deger):
        if b_ in ki:
            H[fi[a], ki[b_]] += adet
        else:
            sabit[fi[a]] += deger
    for a, b_, y, deger in zip(v.fon, v.kod, v.yon, v.deger):
        F[fi[a], ki[b_]] += deger * (1 if y == "Uzun" else -1)
    vadeli_ici = np.abs(F).sum()
    F += np.where(H < 0, H * P, 0.0)                                         # net açığa satış: kısa vadeli gibi, satılmaz (yalnız Ağustos, HEH)
    H = np.maximum(H, 0.0)
    E, C, D = np.zeros(n), np.zeros(n), np.zeros(n)
    gyf, ost = np.zeros(n), np.zeros(n)
    for x in fon:
        i, b = fi[x], B.loc[x]
        fx, rx = f[f.fon == x], rr[rr.fon == x]
        E[i] = b.fon_toplam_degeri
        borc = fx[(fx.deger < 0)].deger.sum()
        D[i] = -borc
        tpp = fx[(fx.bolum == "para_piyasasi") & (fx.deger > 0)].deger.sum()
        gyf[i] = rx[rx.kod.isin(GYF)].deger.sum()
        kamu = rx.kod.str.match(r"^TR[TB]|^TRD\d")
        diger = rx[(rx.bolum == "ters_repo") & ~rx.kod.isin(GYF) & ~rx.kod.isin(pz.index)]
        ost[i] = diger[~diger.kod.str.match(r"^TR[TB]|^TRD\d|^TPP$")].deger.sum()
        C[i] = (max(b.hazir_deger, 0) + max(b.alacak + b.diger_varlik + b.borc, 0) + b.get("b_mevduat", 0) + b.get("b_katilim", 0)
                + b.get("b_taahhut", 0) + tpp + gyf[i] + diger.deger.sum())
    for x in eksik:
        i = fi[x]
        E[i] = I_[x]
        C[i] = E[i] * dd.loc[x, [c for c in NAKIT_TEFAS if c in dd]].clip(lower=0).sum() / 100
        D[i] = -E[i] * dd.loc[x, ["r", "bpp", "tpp"]].clip(upper=0).sum() / 100
    # fon payları
    W, X = np.zeros((n, n)), np.zeros(n)
    u = t(oku("fund_units")); u = u[u.fon.isin(fon) & (u.doviz.fillna("TL") == "TL")]
    for a, ih, deger in zip(u.fon, u.ihrac, u.deger):
        hedef = re.match(r"^([A-Z0-9]{3,5})", ih)[1]
        if hedef in fi:
            W[fi[a], fi[hedef]] += deger
        else:
            X[fi[a]] += deger
    hr = hr[hr.deger > 0]
    Ri, Rk = np.array([fi[x] for x in hr.fon], int), np.array([ki[x] for x in hr.kod], int)
    Rd = hr.deger.values.astype(float)
    Ra = np.where(hr.teminat_adet.notna(), hr.teminat_adet, Rd / P[Rk] if len(Rd) else 0.0).astype(float)
    pay = p.sermaye_adet.values.astype(float)
    if eksik:
        ht = np.array([I_[x] * dd.loc[x, "hs"] / 100 for x in eksik]).clip(min=0)
        gd = H[: len(fon)] * P
        for kk in sorted({kur[x] for x in eksik}):
            j = [m for m, x in enumerate(eksik) if kur[x] == kk]
            if senaryo == "U1":
                w = gd[[i for i, x in enumerate(fon) if kur[x] == kk]].sum(axis=0)
            elif senaryo == "U2":
                w = gd.sum(axis=0)
            else:
                w = p.fiili_dolasim_adet.values * P
            H[np.ix_([len(fon) + m for m in j], range(k))] = np.outer(ht[j], w / w.sum()) / P
        # sermaye sınırı: aşan kısım diğer hisselere orantılı
        ek = H[len(fon):]
        for _ in range(500):
            bos = pay - H[: len(fon)].sum(axis=0)
            t_ = ek.sum(axis=0)
            fazla = np.maximum(t_ - bos, 0)
            if (fazla * P).sum() < 1e-6 * ht.sum():
                break
            oran = np.divide(fazla, t_, out=np.zeros(k), where=t_ > 0)
            tl = (ek * oran * P).sum(axis=1)
            ek *= 1 - oran
            acik_ = (t_ < bos * (1 - 1e-12)) & (t_ > 0)
            w = np.where(acik_, t_ * P, 0.0)
            if w.sum() <= 0:
                break
            ek += np.outer(tl, w / w.sum()) / P
        yer = 1 - (ek * P).sum() / ht.sum()
    kodu = set(pd.read_csv(veri / "module1_ppf_scores.csv").kod.astype(str))
    ppf = np.array([x in kodu for x in tum])
    g = Ag(tum, np.array([KURUCU.index(kur[x]) for x in tum]), E, C, D, H, F, W, X, kodlar, P, p.sigma.values.astype(float), p.adv.values.astype(float),
           np.where(p.adv_medyan > 0, p.adv_medyan, p.adv).astype(float), pay, p.fiili_dolasim_adet.values.astype(float), Ri, Rk, Rd, Ra, gyf, ost,
           np.array([x in set(fon) for x in tum]), ppf)
    # kurucu içi repo: aynı kurucunun bir fonunun borcu, diğerinin ters reposu (özel sektör kâğıdı; teminat kodunda küçük olan)
    q = f.assign(k=f.fon.map(kur)); q = q[~q.kod.isin(set(pz.index) | GYF) & ~q.kod.str.match(r"^TR[TB]|^TRD\d|^TPP$")]
    bo, al = q[q.bolum == "repo"].groupby(["k", "fon", "kod"]).deger.sum().abs().reset_index(), q[q.bolum == "ters_repo"].groupby(["k", "fon", "kod"]).deger.sum().reset_index()
    es = bo.merge(al, on=["k", "kod"], suffixes=("_b", "_a")).query("fon_b != fon_a")
    ost_ic = np.zeros(n)
    for x_, t1, t2 in zip(es.fon_a, es.deger_b, es.deger_a):
        ost_ic[fi[x_]] += min(t1, t2)
    g.ek["ost_ic"] = ost_ic
    g.ek.update(kalan=E - (C + np.bincount(Ri, Rd, n) + H @ P + W.sum(axis=1) + X - D), sabit_hisse=sabit, medyan=hr.medyan_teminat_adet_tl.fillna(1 / pd.Series(P[Rk], index=hr.index)).values * Rd,
                yerlesmeyen=float(yer) if eksik else 0.0, vadeli_disi=float(t(oku("futures")).deger.abs().sum() - vadeli_ici))
    return g


def sok(g: Ag, kaynak: int, x: float | None = None, tl: float | None = None) -> np.ndarray:
    m = (g.kur == kaynak) & g.gorunen
    d = np.where(m, g.dis, 0.0)
    if tl is not None:
        return d * tl / d.sum() if d.sum() >= tl else None
    return d * x


# ------------------------------------------------------------------ karşı-olgusal

def kural(g: Ag, k1: bool, k2: float | None, kol: str, duzey: str) -> Ag:
    """K1: %5 üstü toplam <= %20. k2: fiili dolaşım payı sınırı. kol: 'hisse' veya 'nakit'."""
    H, C = g.H.copy(), g.C.copy()
    gr = [[i] for i in np.where(g.gorunen)[0]] if duzey == "fon" else [list(np.where((g.kur == j) & g.gorunen)[0]) for j in range(len(KURUCU))]
    ff = g.dolasim * g.P
    for idx in gr:
        N, A0 = g.E[idx].sum(), H[idx].sum(axis=0)
        if A0.sum() == 0:
            continue
        A = A0.copy()
        if k2:
            A = np.minimum(A, k2 * g.dolasim)
        if k1:
            w = A * g.P / N
            b = [j for j in np.argsort(w, kind="stable") if w[j] > 0.05 + 1e-12]
            while b and w[b].sum() > 0.20 + 1e-12:
                j = b.pop(0)
                w[j] = 0.20 if not b else 0.05
            A = np.minimum(A, w * N / g.P)
        fazla = ((A0 - A) * g.P).sum()
        oran = np.divide(A, A0, out=np.ones_like(A), where=A0 > 0)
        cik = (H[idx] * (1 - oran) * g.P).sum(axis=1)
        H[idx] = H[idx] * oran
        if kol == "nakit" or fazla <= 0:
            C[idx] += cik
            continue
        tavan = np.full(len(A), 0.05 * N) if k1 else np.full(len(A), np.inf)
        if k2:
            tavan = np.minimum(tavan, k2 * ff)
        tavan = np.where(A < A0, 0.0, np.maximum(tavan * (1 - 1e-9) - A * g.P, 0.0))
        ekle, kalan = np.zeros(len(A)), fazla
        for _ in range(200):
            w = np.where(ekle < tavan * (1 - 1e-12), ff, 0.0)
            if kalan < 1 or w.sum() == 0:
                break
            y = np.minimum(kalan * w / w.sum(), tavan - ekle)
            ekle += y
            kalan -= y.sum()
        H[idx] += np.outer(cik / fazla, ekle) / g.P
        C[idx] += cik / fazla * max(kalan, 0)
    return replace(g, H=H, C=C, ek=dict(g.ek))


def ppf_teminatsiz(g: Ag) -> Ag:
    """K4: para piyasası fonunda hisse ve ilişkili fon payı teminatı yok (kamu teminatlıya çevrilir)."""
    m = g.ppf[g.Ri]
    C = g.C + np.bincount(g.Ri, g.Rd * m, len(g.fon))
    return replace(g, C=C, gyf=np.where(g.ppf, 0.0, g.gyf), Ri=g.Ri[~m], Rk=g.Rk[~m], Rd=g.Rd[~m], Ra=g.Ra[~m], ek=dict(g.ek, medyan=g.ek["medyan"][~m]))


def genis(g: Ag, veri_pz: pd.DataFrame) -> Ag:
    """Hisse evrenini bütün borsaya genişletir (karşı-olgusal dağıtım için)."""
    yeni = [x for x in veri_pz.index if x not in set(g.kod)]
    p, z = veri_pz.loc[yeni], np.zeros((len(g.fon), len(yeni)))
    bir = lambda a, b: np.concatenate([a, b.values.astype(float)])
    return replace(g, H=np.hstack([g.H, z]), F=np.hstack([g.F, z]), kod=g.kod + yeni, P=bir(g.P, p.kapanis), sig=bir(g.sig, p.sigma), V=bir(g.V, p.adv),
                   Vmed=bir(g.Vmed, p.adv_medyan.where(p.adv_medyan > 0, p.adv)), pay=bir(g.pay, p.sermaye_adet), dolasim=bir(g.dolasim, p.fiili_dolasim_adet), ek=dict(g.ek))


# ------------------------------------------------------------------ kapasite (C)

def odenemeyen(g: Ag, s: np.ndarray, alfa: float, gun: int, likit_yok: np.ndarray | float = 0.0) -> float:
    """Ufuk sonunda ödenemeyen itfa + borç (TL). Hisse kapasitesi satan fonlara pozisyonla orantılı."""
    lam = np.divide(g.D, g.E, out=np.zeros(len(s)), where=g.E > 0)
    nakit = np.maximum(g.C - likit_yok, 0) + np.bincount(g.Ri, g.Rd, len(s)) + np.where(g.ici, 0, g.W).sum(axis=1) + g.X
    ihtiyac = np.maximum(s * (1 + lam) - nakit, 0)
    a = ihtiyac > 0
    if not a.any():
        return 0.0
    T = g.H[a] * g.P
    top = T.sum(axis=0)
    pay = np.divide(T, top, out=np.zeros_like(T), where=top > 0)
    return float(np.maximum(ihtiyac[a] - np.minimum(T, pay * alfa * g.V * gun).sum(axis=1), 0).sum())
