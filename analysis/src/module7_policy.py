"""Modül 7: FSB (2023) itfa araçları, parametrik karşı-olgusal ("deneme").

Tasarım MODULE7.md'de kilitlidir (25.12.2026); bu dosya yalnız uygular. Tek çekirdek, rastgelelik yok.
Bütün tutarlar başlangıç fon toplam değerine (NAV0 = 1) bölünmüştür. Motor çok sayıda senaryoyu
(satır) aynı anda yürütür: ilk eksen senaryo, ikinci eksen hisse.
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import json
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd

from module2_liquidity_mismatch import piyasa

GUN = 250
X0, YS, ALFA, LS = (0.05, 0.10, 0.25, 0.50), (0.5, 1.0, 1.5, 2.0), (0.20, 0.10), (0, 3, 5, 10, 20)
# BIST 30, 2026/3. çeyrek: resmi 4. çeyrek listesi, tek değişiklik geri alınarak (TRMET çıkar, DSTKF girer)
BIST30 = set("AEFES AKBNK ASELS ASTOR BIMAS EKGYO ENKAI EREGL FROTO GARAN GUBRF ISCTR KCHOL KRDMD MGROS PETKM PGSUS SAHOL "
             "SASA SISE TAVHL TCELL THYAO TOASO TRALT TTKOM TUPRS VAKBN YKBNK DSTKF".split())
EPS = 1e-12


@dataclass(frozen=True)
class Portfoy:
    kod: np.ndarray
    H: np.ndarray            # hisse değeri / NAV0
    V: np.ndarray            # 20 günlük ortalama hacim / NAV0
    sig: np.ndarray
    kilit: np.ndarray        # sabit kilit listesi
    c: float                 # nakit (net tampon)
    O: float                 # satılmayan diğer kalemler
    N: float                 # NAV0, TL
    D: float = 0.0           # yenilenen repo borcu (yalnız brüt tampon kolu)
    diger: float = 0.0       # gizli değer kaybına konu "Diğer"


# ------------------------------------------------------------------ motor

VARS = dict(x=0.1, s=0.0, Y=1.0, Y2=np.nan, alfa=0.2, L=0, n=0, kapi=np.inf, vade=2, phi=1.0, hacim=1.0, kilit_satis=0.0,
            takas=0, mu=0.0, yay=1, esik=0.0, onsatis=0, hepsi=0, dilim=0, koru=0, fiyat_gun=1)


def _kapasite(Q, lnI, H, V, sig, Y, tavan):
    """Günlük en çok satış: kapasite, eldeki pay ve kendi satışının günlük %10 sınırı."""
    with np.errstate(divide="ignore", invalid="ignore"):
        sinir = V * (np.sqrt(Q / V) + (-np.log(0.9)) / (Y * sig)) ** 2 - Q
    return np.maximum(np.minimum(np.minimum(tavan, H - Q), sinir), 0.0)


def _sat(Q, lnI, d, V, sig, Y, of):
    Qn = Q + d
    ln = lnI - Y * sig * (np.sqrt(Qn / V) - np.sqrt(Q / V))
    return Qn, ln, (d * of * 0.5 * (np.exp(lnI) + np.exp(ln))).sum(axis=1)


def _kok_satis(f, ihtiyac, m):
    """[0,1] üzerinde f(lam) = ihtiyac; f artan."""
    lo, hi = np.zeros(m), np.ones(m)
    flo, fhi, yan = -ihtiyac, f(hi) - ihtiyac, np.zeros(m)
    for k in range(60):                          # Illinois; her dördüncü adım ikiye bölme
        with np.errstate(divide="ignore", invalid="ignore"):
            o = (lo * fhi - hi * flo) / (fhi - flo)
        o = np.where((k % 4 == 3) | ~np.isfinite(o), (lo + hi) / 2, np.clip(o, lo, hi))
        fo = f(o) - ihtiyac
        if (np.abs(fo) < 1e-15 + 1e-14 * ihtiyac).all():
            return o
        az = fo < 0
        fhi, flo = np.where(az & (yan == -1), fhi / 2, fhi), np.where(~az & (yan == 1), flo / 2, flo)
        lo, flo, hi, fhi, yan = np.where(az, o, lo), np.where(az, fo, flo), np.where(az, hi, o), np.where(az, fhi, fo), np.where(az, -1, 1)
    return o


def kos(p: Portfoy, **kw) -> dict:
    """Senaryoları yürütür. Dönen A, D, G ölçüm günü değerleridir (V_ref payı)."""
    pr = {**VARS, **kw}
    B = max(np.size(v) for v in pr.values())
    pr = {k: np.broadcast_to(np.asarray(v, float), (B,)).copy() for k, v in pr.items()}
    pr["Y2"] = np.where(np.isnan(pr["Y2"]), pr["Y"], pr["Y2"])
    ana = _parcali(p, pr)
    if p.D == 0 and p.c >= 0:
        ana["V_ref"], ana["ZM0"] = ana["servet"], np.zeros(B)
    else:                                        # itfasız referans koşusu: borç için zorunlu satış
        r = _parcali(p, {**pr, "x": np.zeros(B)})
        ana["V_ref"], ana["ZM0"] = r["V_K"], r["Z"] + r["M"]
    x, vr = pr["x"], ana["V_ref"]
    with np.errstate(divide="ignore", invalid="ignore"):
        ana["G"] = np.where(x > 0, (ana["w"] - vr) / vr, 0.0)
        ana["D"] = (vr - ana["V_K"]) / vr
        ana["A"] = np.where(x > 0, ana["G"] + ana["D"], 0.0)
        ana["ZM"] = ana["Z"] + ana["M"] - ana["ZM0"]
        ana["ZM_pay"] = ana["ZM"] / vr
        ana["kimlik"] = (1 - x) * ana["D"] - x * ana["G"] - ana["ZM_pay"]
    ana["x"] = x
    return ana


def _parcali(p: Portfoy, pr: dict) -> dict:
    """Satırlar birbirinden bağımsızdır; önbelleğe sığan parçalar daha hızlı koşar."""
    B, n = len(pr["x"]), max(1, 12000 // len(p.H))
    o = [_yurut(p, {k: v[i:i + n] for k, v in pr.items()}) for i in range(0, B, n)]
    return {k: np.concatenate([q[k] for q in o]) for k in o[0]}


def _borc(p, D, E):
    """Repo borcunun özkaynakla orantılı hedefi aşan kısmı."""
    if p.D <= 0:
        return np.zeros(len(D))
    b = np.maximum(D - p.D * np.maximum(E, 0) / (p.c + p.O + p.H.sum() - p.D), 0.0)
    return np.where(b < 1e-13, 0.0, b)


def _yurut(p: Portfoy, pr: dict) -> dict:
    B, K = len(pr["x"]), len(p.H)
    out = {k: np.zeros(B) for k in ("w", "V_K", "Z", "M", "eksik", "odenen3", "gun", "iflas", "servet", "fiyat1", "qv_pay", "satilan", "acik", "son_cikan", "en_dusuk", "kilit_satildi", "dilim_toplami", "eksi_nakit", "olcum_gunu", "bekleme")}
    S = dict(ix=np.arange(B), Q=np.zeros((B, K)), lnI=np.zeros((B, K)), c=np.full(B, p.c), r1=np.zeros(B), r2=np.zeros(B), D=np.full(B, p.D),
             pend=np.zeros(B), U=np.zeros(B), W=np.zeros(B), P=np.zeros(B), cd=np.zeros(B), eks=np.zeros(B), og=np.zeros(B), bg=np.zeros(B), o3=np.zeros(B), E=np.ones(B) * (p.c + p.O + p.H.sum() - p.D),
             nav=np.ones(B) * (p.c + p.O + p.H.sum() - p.D), Z=np.zeros(B), f1=np.zeros(B), ks=np.zeros(B), dus=np.ones(B), en=np.zeros(B), due=np.zeros((B, GUN + 60)), **{f"_{k}": v for k, v in pr.items()})
    H = p.H[None, :]
    for t in range(1, GUN + 1):
        x, L, Y1, n = S["_x"], S["_L"], S["_Y"], S["_n"]
        m = len(x)
        km = np.where(S["_hepsi"][:, None] > 0, True, p.kilit[None, :])
        of = np.where(km, 0.9 ** np.minimum(t, L)[:, None], 1.0)
        e = np.where(km, 0.9 ** L[:, None], 1.0)
        kilitli = km & (t <= L)[:, None]
        V = p.V[None, :] * np.where(km & (L > 0)[:, None], S["_hacim"][:, None], 1.0)   # yalnız kilitlenen hisselerin hacmi düşer
        Y = np.where(t <= S["_fiyat_gun"], Y1, S["_Y2"])[:, None]
        if t == 1:
            S["pend"] = np.where(S["_yay"] > 1, 0.0, x)
        c0 = np.minimum(S["c"], 0)
        yuk = S["W"] - S["P"]
        ihbar = (n > 0) & (t >= 2)
        yuk = yuk + np.where(ihbar | ((S["_onsatis"] > 0) & (t >= 2)), S["pend"] * S["nav"], 0.0)
        borc = _borc(p, S["D"], S["E"])
        bekleyen = np.where(n > 0, S["pend"] * S["nav"], 0.0)      # ihbarda bekleyen itfanın gerektireceği borç ödemesi için de önceden satılır
        borc_on = np.maximum(_borc(p, S["D"], S["E"] - bekleyen) - borc, 0.0)
        saklanan = np.where((S["_koru"] > 0) & (yuk > 0), max(p.c, 0.0) * (1 - x), 0.0)
        iht = yuk + borc + borc_on - (S["c"] - saklanan) - S["r1"] - S["r2"]
        gelir = np.zeros(m)
        sat = iht > EPS
        if sat.any():
            i = np.where(sat)[0]
            Qi, li, Vi, Yi, ofi = S["Q"][i], S["lnI"][i], V[i], Y[i], of[i]
            tavan = np.where(kilitli[i], S["_kilit_satis"][i][:, None], S["_alfa"][i][:, None]) * Vi
            dmax = _kapasite(Qi, li, H, Vi, p.sig[None, :], Yi, tavan)
            dl = S["_dilim"][i] > 0
            if dl.any():                         # orantılı dilim: hedef oran f, her hisse kendi kapasitesiyle yaklaşır
                j = np.where(dl)[0]
                f = _kok_satis(lambda o: _sat(Qi[j], li[j], np.maximum(o[:, None] * H - Qi[j], 0), Vi[j], p.sig[None, :], Yi[j], ofi[j])[2], iht[i][j], len(j))
                dmax[j] = np.minimum(dmax[j], np.maximum(f[:, None] * H - Qi[j], 0))
            Qn, ln, g = _sat(Qi, li, dmax, Vi, p.sig[None, :], Yi, ofi)
            ic = np.where(g > iht[i])[0]
            if len(ic):
                lamb = _kok_satis(lambda o: _sat(Qi[ic], li[ic], o[:, None] * dmax[ic], Vi[ic], p.sig[None, :], Yi[ic], ofi[ic])[2], iht[i][ic], len(ic))
                Qn[ic], ln[ic], g[ic] = _sat(Qi[ic], li[ic], lamb[:, None] * dmax[ic], Vi[ic], p.sig[None, :], Yi[ic], ofi[ic])
            S["Z"][i] += ((Qn - Qi) * e[i]).sum(axis=1) - g
            S["ks"][i] = np.maximum(S["ks"][i], ((Qn - Qi) * kilitli[i] * (S["_kilit_satis"][i] == 0)[:, None]).sum(axis=1))
            S["dus"][i] = np.minimum(S["dus"][i], np.exp((ln - li)).min(axis=1))
            assert ((Qn - Qi) <= tavan * (1 + 1e-9) + 1e-15).all() and (Qn <= H * (1 + 1e-9)).all()
            S["Q"][i], S["lnI"][i], gelir[i] = Qn, ln, g
        tk = S["_takas"] > 0
        S["c"] += np.where(tk, S["r1"], gelir)
        S["r1"], S["r2"] = np.where(tk, S["r2"], 0.0), np.where(tk, gelir, 0.0)
        ode = np.minimum(borc, np.maximum(S["c"], 0))
        S["D"], S["c"] = S["D"] - ode, S["c"] - ode
        S["E"] = S["c"] + S["r1"] + S["r2"] + p.O + ((H - S["Q"]) * of * np.exp(S["lnI"])).sum(axis=1) - (S["W"] - S["P"]) - S["D"]
        S["nav"] = np.maximum(S["E"], 0) / (1 - S["U"])
        if t == 1:
            S["f1"] = S["nav"].copy()
        yay = (S["_yay"] > 1) & (t <= S["_yay"])
        S["pend"] = S["pend"] + np.where(yay, x / S["_yay"], 0.0)
        uygun = x * np.clip(t - n, 0, S["_yay"]) / S["_yay"] - S["U"]
        uygun = np.where(np.abs(uygun - S["pend"]) < 1e-14, S["pend"], np.maximum(uygun, 0.0))
        u = np.where(t >= 1 + n, np.minimum(uygun, S["_kapi"]), 0.0)
        u = np.where(S["pend"] - u < 1e-14, S["pend"], u)
        w = S["nav"] * u * (1 - np.where(u / (1 - S["U"]) > S["_esik"], S["_s"], 0.0))
        S["W"], S["U"], S["pend"], S["E"] = S["W"] + w, S["U"] + u, S["pend"] - u, S["E"] - w
        S["due"][np.arange(m), (t + S["_vade"]).astype(int)] += w
        S["cd"] += S["due"][:, t]
        korunan = np.where(S["_koru"] > 0, max(p.c, 0.0) * (1 - x), 0.0)      # tampon korunuyorsa ödemede de kullanılmaz
        ode = np.minimum(np.maximum(S["c"] - korunan, 0), S["cd"] - S["P"])
        S["P"], S["c"] = S["P"] + ode, S["c"] - ode
        S["og"], S["bg"] = np.where(ode > 1e-11, t, S["og"]), S["bg"] + ode * (t - 1)
        S["eks"] += np.minimum(S["due"][:, t], np.maximum(S["cd"] - S["P"], 0))
        S["en"] = np.maximum(S["en"], c0 - S["c"])       # gün içinde yeni eksi nakit doğmamalı
        if t == 3:
            S["o3"] = S["P"].copy()
        bitti = (S["pend"] < EPS) & (t >= S["_yay"]) & (S["W"] - S["P"] < 1e-11) & (t >= L) & (S["r1"] + S["r2"] < EPS) & (S["c"] > -1e-11) & (_borc(p, S["D"], S["E"]) < 1e-11) & (t >= 3)
        if t == GUN:
            bitti[:] = True
        if bitti.any():
            _yaz(p, S, np.where(bitti)[0], out, t, km, e, V)
            kal = ~bitti
            if not kal.any():
                break
            S = {k: v[kal] for k, v in S.items()}
    return out


def _yaz(p, S, b, out, t, km, e, V):
    ix, x = S["ix"][b], S["_x"][b]
    Q, e, V = S["Q"][b], e[b], V[b]
    If = np.exp(S["_phi"][b][:, None] * S["lnI"][b])
    diger = p.O - S["_mu"][b] * p.diger
    kalan_h = ((p.H - Q) * e * If).sum(axis=1)
    varlik = S["c"][b] + S["r1"][b] + S["r2"][b] + diger + kalan_h - S["D"][b]
    acik = S["W"][b] - S["P"][b] + S["pend"][b] * S["nav"][b]
    alacak = np.minimum(acik, np.maximum(varlik, 0))
    out["V_K"][ix] = np.maximum(varlik - alacak, 0) / (1 - x)
    with np.errstate(divide="ignore", invalid="ignore"):
        out["w"][ix] = np.where(x > 0, (S["P"][b] + alacak) / x, 0.0)
        out["eksik"][ix] = np.where(S["W"][b] > 0, S["eks"][b] / S["W"][b], 0.0)
        out["odenen3"][ix] = np.where(S["W"][b] > 0, S["o3"][b] / S["W"][b], 0.0)
    m_k = (p.H - Q) * e * (1 - If)
    out["Z"][ix], out["M"][ix] = S["Z"][b], m_k.sum(axis=1)
    out["servet"][ix] = p.c + diger + (p.H * e).sum(axis=1) - p.D
    out["olcum_gunu"][ix], out["gun"][ix] = t, np.where(acik > 1e-9, t, S["og"][b])      # gun: ödemenin bittiği gün
    out["bekleme"][ix] = np.divide(S["bg"][b], S["P"][b], out=np.zeros(len(b)), where=S["P"][b] > 0)
    out["acik"][ix] = acik
    out["iflas"][ix] = (acik > varlik + 1e-9)
    out["fiyat1"][ix] = S["f1"][b]
    out["satilan"][ix] = Q.sum(axis=1)
    ys = S["_Y2"][b][:, None] * p.sig
    F = lambda r: -2 * np.exp(-ys * r) * (ys * r + 1) / ys**2
    a0, a1 = np.sqrt(Q / V), np.sqrt(p.H / V)
    # Q = V'den sonra eklenen kaybın payı (satılanın integral kaybı + kalanın son etkiyle kaybı)
    kayip = lambda r: V * e * (r**2 - F(r) + F(0.0)) + (p.H - V * r**2) * e * (1 - np.exp(-S["_phi"][b][:, None] * ys * r))
    tam = kayip(a0).sum(axis=1)
    out["qv_pay"][ix] = np.divide(tam - kayip(np.minimum(a0, 1.0)).sum(axis=1), tam, out=np.zeros(len(b)), where=tam > 1e-12)
    # son çıkan: kalan hissenin tamamı aynı etkiyle satılırsa (integral), phi = 1
    son = (V * e * (F(a1) - F(a0))).sum(axis=1)
    out["son_cikan"][ix] = np.maximum(varlik - kalan_h + son - alacak, 0) / (1 - x)
    out["en_dusuk"][ix], out["kilit_satildi"][ix] = S["dus"][b], S["ks"][b]
    out["dilim_toplami"][ix], out["eksi_nakit"][ix] = S["U"][b] + S["pend"][b], S["en"][b]


def kok(f, m, it=80, tol=1e-13):
    """[0,1] üzerinde azalan f'nin kökü; f(s, satırlar). Kök yoksa: f(0) <= 0 -> 0, f(1) > 0 -> nan."""
    ii = np.arange(m)
    lo, hi = np.zeros(m), np.ones(m) * (1 - 1e-9)
    flo, fhi = f(lo, ii), f(hi, ii)
    s = np.where(flo <= tol, 0.0, np.where(fhi > 0, np.nan, np.nan))
    a = np.where((flo > tol) & (fhi <= 0))[0]
    lo, hi, flo, fhi = lo[a], hi[a], flo[a], fhi[a]
    yan = np.zeros(len(a))
    for k in range(it):
        if not len(a):
            break
        o = (lo + hi) / 2 if k % 4 == 3 else (lo * fhi - hi * flo) / (fhi - flo)
        o = np.clip(o, lo, hi)
        fo = f(o, a)
        art = fo > 0
        fhi = np.where(art & (yan == 1), fhi / 2, fhi)
        flo = np.where(~art & (yan == -1), flo / 2, flo)
        lo, flo = np.where(art, o, lo), np.where(art, fo, flo)
        hi, fhi = np.where(art, hi, o), np.where(art, fhi, fo)
        yan = np.where(art, 1, -1)
        son = (np.abs(fo) < tol) | (hi - lo < 1e-15)
        s[a[son]] = o[son]
        k_ = ~son
        a, lo, hi, flo, fhi, yan = a[k_], lo[k_], hi[k_], flo[k_], fhi[k_], yan[k_]
    s[a] = (lo + hi) / 2
    return s


def _genis(kw, m):
    return {k: np.broadcast_to(np.asarray(v, float), (m,)) for k, v in kw.items()}


def s_yildiz(p, m, olcu="A", **kw):
    g = _genis(kw, m)
    return kok(lambda s, i: kos(p, s=s, **{k: v[i] for k, v in g.items()})[olcu], m)


_BELLEK: dict = {}


def s_sapka(p, m, n=0, **kw):
    """Yöneticinin tahmini: fiyatlama günündeki resmi fiyat doğru ve kalıcı, Y = 1, phi = 1, gizli kayıp yok."""
    key = (id(p), m, n, tuple(sorted((k, np.asarray(v, float).tobytes()) for k, v in kw.items())))
    if key not in _BELLEK:
        _BELLEK[key] = p, _s_sapka(p, m, n, **kw)      # p saklanır: id yeniden kullanılmasın
    return _BELLEK[key][1].copy()


def _s_sapka(p, m, n, **kw):
    g = _genis({**kw, "n": n}, m)
    tp = 1 + g["n"]
    g["L"] = np.minimum(g.get("L", np.zeros(m)), tp)
    g["fiyat_gun"], g["Y2"], g["phi"], g["mu"], g["hacim"] = tp, np.ones(m), np.ones(m), np.zeros(m), np.ones(m)
    return s_yildiz(p, m, **g)


# ------------------------------------------------------------------ araçlar

ARAC = {"B0": {}, **{f"ST{int(s*100)}": dict(s=s) for s in (.01, .02, .03, .05, .10)}, "SK1": dict(s=.02, esik=.01), "SK3": dict(s=.03, esik=.03),
        "SD2": "sd", "SD10": "sd", "SD": "sd", "S*": "yildiz", "G5": dict(kapi=.05), "G10": dict(kapi=.10),
        "İ5": dict(n=5), "İ10": dict(n=10), "İ20": dict(n=20), "UV20": dict(vade=20), "İ10+SD10": "isd"}
PORT_ARAC = ("E1 hisse", "E1 nakit", "E2 hisse", "E2 nakit", "E3 hisse", "E3 nakit")
TAVAN = {"SD2": .02, "SD10": .10, "SD": 1.0}


def arac_kos(ports: dict, ad: str, m: int, **kw) -> dict:
    if ad in PORT_ARAC:
        return {**kos(ports[ad], **_genis(kw, m)), "s": np.zeros(m)}
    p, a = ports["TLY"], ARAC[ad]
    if isinstance(a, dict):
        s = np.full(m, a.get("s", 0.0))
        return {**kos(p, **{**_genis(kw, m), **a}), "s": s}
    if a == "sd":
        s = np.minimum(np.nan_to_num(s_sapka(p, m, **kw), nan=1.0), TAVAN[ad])
        return {**kos(p, s=s, **kw), "s": s}
    if a == "yildiz":
        s = s_yildiz(p, m, **kw)
        r = kos(p, s=np.nan_to_num(s, nan=1.0), **kw)
        return {**r, "s": s}
    s = np.minimum(np.nan_to_num(s_sapka(p, m, n=10, **kw), nan=1.0), .10)
    return {**kos(p, s=s, n=10, **kw), "s": s}


def etiket(a, b, esik=1e-3):
    if b < esik:
        return "ölçülemez"
    r = a / b
    return "aşırı düzeltir" if r < -.2 else "kırar" if abs(r) <= .2 else "azaltır" if r < .8 else "kötüleştirir" if r > 1.2 else "etkisiz"


# ------------------------------------------------------------------ veri ve portföyler

def portfoy(veri: Path, pz: pd.DataFrame, gun: str, liste=None) -> tuple[Portfoy, pd.DataFrame, pd.Series]:
    P = pd.read_csv(veri / "module2_positions.csv")
    P = P[(P.fon == "TLY") & (P.tarih == gun) & (P.deger > 1e6)].set_index("kod")
    b = pd.read_csv(veri / "module2_balance.csv").set_index(["fon", "tarih"]).loc[("TLY", gun)]
    N = b.fon_toplam_degeri
    t = P[["adet", "fiyat", "deger"]].join(pz)
    t = t[t.adv.notna() & t.sigma.notna() & (t.adv > 0)]
    t["dtl"] = t.deger / (0.2 * t.adv)
    kilit = t.index[t.dtl > 10] if liste is None else liste
    net = b.b_ters_repo + np.nan_to_num(b.b_mevduat) + b.hazir_deger + b.alacak + b.b_repo + b.borc
    p = Portfoy(t.index.to_numpy(), (t.deger / N).to_numpy(), (t.adv / N).to_numpy(), t.sigma.to_numpy(), t.index.isin(kilit), net / N,
                1 - net / N - t.deger.sum() / N, N, diger=1 - net / N - P.deger.sum() / N)
    return p, t, b


def kademe(oran):
    return np.select([oran < .25, oran < .50, oran < .75], [.08, .06, .04], .02)


def sinirla(p: Portfoy, b: pd.Series, pz: pd.DataFrame, kural: str, kol: str, hmv: float, ozatd_sermaye=False, kat=1.0) -> tuple[Portfoy, dict]:
    """E1: Rehber, BIST 30 muaf. E2: muafiyetsiz. E3: kilit listesinin toplamı fonun %30'u."""
    N, T = p.N, b.portfoy_degeri
    u = pz[(pz.adv > 0) & pz.sigma.notna() & pz.fiili_dolasim_adet.notna() & (pz.fiili_dolasim_adet > 0)].copy()
    if ozatd_sermaye:
        u.loc["OZATD", "fiili_dolasim_adet"] = u.loc["OZATD", "sermaye_adet"]
    ff = u.fiili_dolasim_adet * u.kapanis
    oran = u.fiili_dolasim_adet / u.sermaye_adet     # payda sermaye ise oran 1, kademe %2
    sinir = pd.Series(kademe(oran.to_numpy()) * kat, u.index) * ff   # kat = 2: aynı yöneticinin fonları toplamı sınırı
    muaf = pd.Series(u.index.isin(BIST30) if kural == "E1" else False, u.index)
    H = pd.Series(p.H * N, p.kod)
    A = H.copy()
    if kural in ("E1", "E2"):
        ort = A.index.intersection(u.index)
        A[ort] = np.where(muaf[ort], A[ort], np.minimum(A[ort], sinir[ort]))
        w = pd.concat([A[~A.index.isin(muaf.index[muaf])], pd.Series({"_HMV": hmv})]) / T
        b5 = list(w[w > .05 + 1e-12].sort_values(kind="stable").index)
        while b5 and w[b5].sum() > .20 + 1e-12:
            j = b5.pop(0)
            w[j] = .20 if not b5 else .05
        for j in A.index.intersection(w.index):
            A[j] = min(A[j], w[j] * T)
        hmv_yeni = min(hmv, w["_HMV"] * T)
    else:
        top = A[p.kilit].sum()
        A[p.kilit] *= min(1.0, .30 * N / top)
        hmv_yeni = hmv
    fazla = H.sum() - A.sum() + hmv - hmv_yeni
    ekle, kalan = pd.Series(0.0, u.index), fazla
    if kol == "hisse":
        tavan = pd.Series(.05 * T, u.index)
        if kural != "E3":
            tavan = np.minimum(tavan, sinir.where(~muaf, np.inf))
        else:                                   # E3'te yeni hisse 10 günlük ölçütü de aşmamalı
            tavan = np.minimum(tavan, 10 * .2 * u.adv)
        tavan[tavan.index.isin(p.kod)] = 0.0
        for _ in range(500):
            a = ff.where(ekle < tavan * (1 - 1e-12), 0.0)
            if kalan < 1 or a.sum() == 0:
                break
            y = np.minimum(kalan * a / a.sum(), tavan - ekle)
            ekle, kalan = ekle + y, kalan - y.sum()
    yeni = ekle[ekle > 0]
    kod = np.r_[p.kod, yeni.index.to_numpy()]
    q = replace(p, kod=kod, H=np.r_[A.to_numpy(), yeni.to_numpy()] / N, V=np.r_[p.V, u.adv[yeni.index] / N], sig=np.r_[p.sig, u.sigma[yeni.index]],
                kilit=np.r_[p.kilit, np.zeros(len(yeni), bool)], c=p.c + kalan / N, O=p.O - (hmv - hmv_yeni) / N, diger=p.diger - (hmv - hmv_yeni) / N)
    toplam = pd.Series(q.H * N, kod)
    k = toplam.index.intersection(u.index)
    kp = toplam[k]
    if kural != "E3":
        n_ = ~muaf[k]
        w = pd.concat([kp[n_], pd.Series({"_HMV": hmv_yeni})]) / T
        uyar = bool((kp[n_] <= sinir[k][n_] * (1 + 1e-9)).all() and w[w > .05 + 1e-9].sum() <= .20 + 1e-9)
    else:
        uyar = bool(toplam[p.kod[p.kilit]].sum() <= .30 * N * (1 + 1e-9))
    dtl = q.H / (.2 * q.V)
    bilgi = dict(kirpilan_mlr=fazla / 1e9, nakde_tasan_mlr=(kalan / 1e9 if kol == "hisse" else None), nakit_pay=q.c, hisse_pay=q.H.sum(), hisse_sayisi=int((q.H > 0).sum()),
                 dtl_agirlikli=float((q.H * dtl).sum() / q.H.sum()), dtl_azami=float(dtl.max()), dtl_azami_kod=str(kod[dtl.argmax()]),
                 on_gunu_asan_pay=float(q.H[dtl > 10].sum()), en_buyuk=dict((toplam / N).nlargest(5).round(4)),
                 sinira_uyar=uyar, nav=float(q.c + q.O + q.H.sum()))
    return q, bilgi


def kur(veri, panel, gun, **ek):
    pz = piyasa(panel, pd.Timestamp(gun))
    son = panel[panel.tarih == gun].kod
    pz = pz[pz.index.isin(son)]
    p, t, b = portfoy(veri, pz, gun)
    fu = pd.read_csv(veri / "module3_fund_units.csv")
    hmv = float(fu[(fu.fon == "TLY") & (fu.tarih == gun) & (fu.ihrac == "HMV")].deger.iloc[0])
    ports, bilgi = {"TLY": p}, {}
    for ad in PORT_ARAC:
        ports[ad], bilgi[ad] = sinirla(p, b, pz, *ad.split(), hmv, **ek)
    return ports, bilgi, t, b, pz, hmv


# ------------------------------------------------------------------ TP2

def tp2(veri: Path, sig, V_TL, gun="2026-07-31"):
    f = pd.read_csv(veri / "module3_funding.csv")
    f = f[f.tarih == gun]
    b = pd.read_csv(veri / "module3_balance.csv").set_index(["fon", "tarih"]).loc[("TP2", gun)]
    N = b.fon_toplam_degeri
    r = f[(f.fon == "TP2") & (f.bolum == "ters_repo")].set_index("kod")
    tr = r.deger
    r3a = -f[(f.fon == "TLY") & (f.bolum == "repo")].deger.sum()
    w = dict(R1=tr["DSTKF"], R2=tr["UKA"], R3a=r3a, R3b=tr.sum() - tr["DSTKF"] - tr["UKA"] - r3a,
             N=b.b_para_piyasasi + b.b_mevduat + b.b_katilim + b.hazir_deger + b.b_viop_teminat, M=b.b_borclanma + b.b_kira, borc=b.borc)
    w = {k: v / N for k, v in w.items()}
    fiyat = 1703.0
    Q = r.teminat_adet["DSTKF"] * fiyat
    c = Q / tr["DSTKF"]
    ort = lambda a: 1 - 2 * (1 - np.exp(-a) * (a + 1)) / a**2           # ortalama karekök etki
    satir = []
    for Y in YS:
        for alfa in ALFA:
            for L in LS:
                Ib = ort(Y * sig * np.sqrt(Q / V_TL))
                dl = 1 - .9**L
                sure = L + Q / (alfa * V_TL)
                teminat = {"mevcut": max(0., 1 - c * (1 - dl) * (1 - Ib))}
                for uc, d2 in (("kural, ek pay düşmez", 0.0), ("kural, ek pay DSTKF gibi düşer", dl)):
                    on = 2 / 9 + 4 / 9 * (1 - d2)                          # kamu kâğıdı + BIST 30 payı
                    kalan = max(0., 1 - on)
                    # DSTKF'den yalnız kalan borç kadar satılır: etki satılan miktarla
                    g = lambda z: z * c * (1 - dl) * (1 - (ort(Y * sig * np.sqrt(z * Q / V_TL)) if z > 0 else 0))
                    teminat[uc] = max(0., kalan - g(1.0))
                for tem, l1 in teminat.items():
                    for l2 in (0., .5, 1.):
                        for sen in ("T0", "T1", "T2", "T3", "T4-0", "T4-100"):
                            if tem != "mevcut" and sen not in ("T2", "T3"):
                                continue
                            od1, od2, od3 = sen in ("T2", "T3", "T4-0", "T4-100"), sen in ("T1", "T3", "T4-0", "T4-100"), sen.startswith("T4")
                            if not od2 and l2 > 0:
                                continue
                            hizli = 0.0 if not od1 else (w["R1"] * (2 / 9 + (4 / 9 if (tem == "kural, ek pay düşmez" or L == 0) else 0)) if tem != "mevcut" else 0.0)
                            Lam = w["R1"] * l1 * od1 + w["R2"] * l2 * od2 + w["R3a"] * (sen == "T4-100")
                            xb = w["N"] + w["borc"] + w["R3b"] + w["R1"] * (not od1) + min(hizli, w["R1"]) + w["R2"] * (not od2) + w["R3a"] * (not od3)
                            satir.append(dict(Y=Y, alfa=alfa, L=L, teminat=tem, senaryo=sen, l2=l2, l1=l1 * od1, Lambda=Lam, x_bar=xb, r1_nakde_gun=sure if od1 else 0,
                                              sorunlu=w["R1"] * od1 + w["R2"] * od2 + w["R3a"] * od3))
    d = pd.DataFrame(satir)
    for ad, s in (("bazda", 0.0), ("ST2", .02), ("ST10", .10), ("s_yildiz", d.Lambda)):
        d[f"xmax_{ad}"] = np.minimum(1, d.x_bar / (1 - s))
        for x in (.10, .25, .50):
            d[f"A{int(x*100)}_{ad}"] = (d.Lambda - s) / ((1 - x) * (1 - d.Lambda))
    for n in (5, 10, 20):                        # ihbar: süre içinde satılan teminatın kaybı fiyata girer, kalanı görünmez
        pay = np.where((d.teminat == "mevcut") & (d.l1 > 0), np.clip((n - d.L) * d.alfa * V_TL / Q, 0, 1), 0.0)
        gizli = d.Lambda - w["R1"] * d.l1 * pay
        d[f"A10_I{n}"] = gizli / (.9 * (1 - d.Lambda))
        d[f"xmax_I{n}"] = np.minimum(1, (d.x_bar + w["R1"] * (1 - d.l1) * pay) / (1 - w["R1"] * d.l1 * pay))
    d["xmax_yan_cep"] = np.minimum(1, d.x_bar / (1 - d.sorunlu))
    d["xmax_M0"], d["xmax_M5"] = np.minimum(1, d.x_bar + w["M"]), np.minimum(1, d.x_bar + w["M"] * .95)
    d["Lambda_M5"] = d.Lambda + .05 * w["M"]      # M'nin tamamı %5 iskontoyla satılırsa (itfa xmax_M5 iken)
    # K4: R1 ve R2 kamu kâğıdı teminatlı; ödenmeyen repo aynı gün, kayıpsız nakde döner
    d["Lambda_K4"] = np.where(d.senaryo == "T4-100", w["R3a"], 0.0)
    d["xbar_K4"] = w["N"] + w["borc"] + w["R3b"] + w["R1"] + w["R2"] + np.where(d.senaryo.str.startswith("T4"), 0.0, w["R3a"])
    # sayısal denetim: nakit akışından A
    hata = 0.0
    for x in (.10, .25, .50):
        for s in (0., .02, .10):
            odenen = x * (1 - s)
            vk = (1 - d.Lambda - odenen) / (1 - x)
            hata = max(hata, float((((1 - s) - vk) / (1 - d.Lambda) - (d.Lambda - s) / ((1 - x) * (1 - d.Lambda))).abs().max()))
    return d, dict(sepet={k: round(v, 6) for k, v in w.items()}, teminat_bolu_borc=c, dstkf_Q_V=Q / V_TL, NAV=N), hata, abs(sum(w.values()) - 1)


# ------------------------------------------------------------------ koşular

def izgara(ports, araclar=None, x0=X0, ys=YS, alfa=ALFA, ls=LS, kollar=None, **ek) -> pd.DataFrame:
    """kollar: {ad: ek parametreler}; hepsi aynı portföyle, tek yığında koşar."""
    kollar = kollar or {"ana": {}}
    g = pd.MultiIndex.from_product([list(kollar), x0, ys, alfa, ls], names=["kol", "x0", "Y", "alfa", "L"]).to_frame(index=False)
    par = dict(x=g.x0.to_numpy(), Y=g.Y.to_numpy(), alfa=g.alfa.to_numpy(), L=g.L.to_numpy(float), **ek)
    for k in sorted({k for v in kollar.values() for k in v}):
        par[k] = g.kol.map({ad: v.get(k, VARS[k]) for ad, v in kollar.items()}).to_numpy(float)
    son = []
    for ad in araclar or [*ARAC, *PORT_ARAC]:
        for h in ((0, 1) if (ad in PORT_ARAC or ad == "B0") and "hepsi" not in par else (None,)):
            r = arac_kos(ports, ad, len(g), **par, **({} if h is None else dict(hepsi=h)))
            d = g.assign(arac=ad, kilit_kapsami="bütün" if h else "12 hisse", s=r["s"], **{k: r[k] for k in ("A", "G", "D", "ZM", "ZM_pay", "Z", "M", "eksik", "odenen3", "gun", "iflas", "qv_pay", "V_ref", "son_cikan", "kimlik", "satilan", "acik", "en_dusuk", "kilit_satildi", "dilim_toplami", "eksi_nakit", "bekleme")})
            son.append(d)
    d = pd.concat(son, ignore_index=True)
    d["ZM_mlr"] = d.ZM * ports["TLY"].N / 1e9
    an = ["kol", "kilit_kapsami", "x0", "Y", "alfa", "L"]
    baz = d[d.arac == "B0"].set_index(an)
    ix = pd.MultiIndex.from_frame(d[an])
    d["A_baz"], d["ZM_baz"] = baz.A.reindex(ix).to_numpy(), baz.ZM_pay.reindex(ix).to_numpy()
    d["etiket_A"] = [etiket(a, b) for a, b in zip(d.A, d.A_baz)]
    d["etiket_ZM"] = [etiket(a, b) for a, b in zip(d.ZM_pay, d.ZM_baz)]
    return d


def ozet_etiket(d, sutun):
    """(Y, alfa) içinde sağlam mı: sekiz hücrede aynı etiket."""
    g = d.groupby(["arac", "kilit_kapsami", "x0", "L"])[sutun].agg(lambda z: sorted(set(z)))
    return g


BUTUN = ", bütün hisseler"


def egri(ports, araclar, ls=(0, 5)):
    x = np.arange(1, 1000) / 1000
    son = {}
    xx, ll = np.tile(x, len(ls)), np.repeat(np.array(ls, float), len(x))
    for ad in araclar:
        r = arac_kos(ports, ad, len(xx), x=xx, L=ll)["A"].reshape(len(ls), -1)
        son.update({(ad, L): r[i] for i, L in enumerate(ls)})
    for ad in ("B0", "E1 hisse", "E2 hisse", "E3 hisse"):
        son[(ad + BUTUN, 5)] = arac_kos(ports, ad, len(x), x=x, L=np.full(len(x), 5.0), hepsi=1)["A"]
    return x, son


def kosu_esik(x, A, x0):
    i, j = x > 2 * x0 + 1e-12, (x > x0 + 1e-12) & (x <= 2 * x0 + 1e-12)
    with np.errstate(divide="ignore", invalid="ignore"):
        o = np.where(A > 1e-12, (x - x0) / A, np.inf)
    bm, bc = o[i].min(), o[j].max()
    return tuple(None if v > 20 else float(v) for v in (min(bm, bc), bc))


def sabit_nokta(ports, ad, L, x, A, x0s, betas):
    """En küçük ve en büyük sabit nokta: 0,1 puanlık taramada bulunan aralık, motorla köke indirilir."""
    son, is_ = {}, []
    for x0 in x0s:
        m = x >= x0 - 1e-12
        xi, Ai = x[m], A[m]
        for be in betas:
            f = np.minimum(1.0, x0 + be * np.maximum(Ai, 0)) - xi
            neg, poz = np.where(f <= 0)[0], np.where(f >= 0)[0]
            uc = [None, None]
            if f[0] <= 1e-12:
                uc[0] = x0
            elif not len(neg):
                uc[0] = 1.0
            if len(poz) and poz[-1] == len(xi) - 1:
                uc[1] = 1.0
            elif not len(poz) or (poz[-1] == 0 and f[0] <= 1e-12):
                uc[1] = x0
            son[(x0, be)] = uc
            for k, b in ((0, neg[0] - 1 if len(neg) else 0), (1, poz[-1] if len(poz) else 0)):
                if uc[k] is None:
                    is_.append((x0, be, k, xi[b], xi[b + 1], f[b], f[b + 1]))
    artik = 0.0
    if is_:
        x0, be, _, lo, hi, flo, fhi = (np.array(v, float) for v in zip(*is_))
        o, fo = lo.copy(), flo.copy()
        for k in range(40):
            with np.errstate(divide="ignore", invalid="ignore"):
                y = (lo * fhi - hi * flo) / (fhi - flo)
            y = np.where((k % 3 == 2) | ~np.isfinite(y), (lo + hi) / 2, y)
            o = np.where(np.abs(fo) < 1e-9, o, y)
            fo = np.minimum(1.0, x0 + be * np.maximum(arac_kos(ports, ad.removesuffix(BUTUN), len(o), x=o, L=np.full(len(o), float(L)), hepsi=float(ad.endswith(BUTUN)))["A"], 0)) - o
            if np.abs(fo).max() < 1e-9:
                break
            a = fo > 0
            lo, flo, hi, fhi = np.where(a, o, lo), np.where(a, fo, flo), np.where(a, hi, o), np.where(a, fhi, fo)
        artik = float(np.abs(fo).max())
        for r, v in zip(is_, o):
            son[r[:2]][r[2]] = float(v)
    return son, artik


def tp2_elle(TP, veri, ds) -> float:
    """TP2'nin ayrı yazılmış karşılığı: etki sayısal integralle, kasalar ham dosyadan. En büyük farkı döndürür."""
    f = pd.read_csv(veri / "module3_funding.csv")
    f = f[f.tarih == "2026-07-31"]
    N = pd.read_csv(veri / "module3_balance.csv").set_index(["fon", "tarih"]).loc[("TP2", "2026-07-31")].fon_toplam_degeri
    r = f[(f.fon == "TP2") & (f.bolum == "ters_repo")].groupby("kod").deger.sum()
    adet = f[(f.fon == "TP2") & (f.bolum == "ters_repo") & (f.kod == "DSTKF")].teminat_adet.sum()
    R1, R2, R3a = r["DSTKF"] / N, r["UKA"] / N, -f[(f.fon == "TLY") & (f.bolum == "repo")].deger.sum() / N
    n = 20000
    u = (np.arange(n) + .5) / n
    hata = 0.0
    x0 = TP[TP.senaryo == "T0"].x_bar.iloc[0]
    for (Y, L), g in TP[TP.teminat == "mevcut"].groupby(["Y", "L"]):
        gelir = adet * 1703.0 * .9**L * np.exp(-Y * ds.sigma * np.sqrt(u * adet * 1703.0 / ds.adv)).mean()
        l1 = max(0.0, 1 - gelir / r["DSTKF"])
        for s, od in dict(T0="", T1="2", T2="1", T3="12", T4_0="12a", T4_100="12a").items():
            h = g[g.senaryo == s.replace("_", "-")]
            lam = R1 * l1 * ("1" in od) + R2 * h.l2 * ("2" in od) + R3a * (s == "T4_100")
            xb = x0 - R1 * ("1" in od) - R2 * ("2" in od) - R3a * ("a" in od)
            hata = max(hata, (h.Lambda - lam).abs().max(), (h.x_bar - xb).abs().max(), (h.A10_bazda - lam / (.9 * (1 - lam))).abs().max())
    k = TP[(TP.teminat == "kural, ek pay düşmez") & (TP.senaryo == "T2")]
    return max(hata, float((k.x_bar - (x0 - R1 + R1 * 2 / 3)).abs().max()))


def denetimler(ports, bilgi, t, b, pz, hmv, veri, panel, gun, G, tp2_hata, tp2_top, tp2_xmax, TP) -> dict:
    p, C = ports["TLY"], {}
    ak = lambda v: bool(v)
    z = kos(p, x=np.zeros(5), L=np.array(LS, float))
    C["x_sifir"] = ak(max(np.abs(z[k]).max() for k in ("A", "D", "ZM", "Z", "M")) < 1e-12)
    C["kimlik_izgara"] = ak(G.kimlik.abs().max() < 1e-9)
    # iflas, kesim, eksi tampon ve brüt tampon
    uc = [kos(replace(p, c=p.c - .145, O=p.O + .145), x=np.array([.1, .5, .9]), L=np.array([0., 5, 20])),
          kos(p, x=np.array([.5, .9, .95]), L=20., alfa=.1, hacim=.1), kos(brut(p, b), x=np.array([.1, .25, .5]), L=np.array([0., 5, 10])),
          kos(p, x=np.array([.1, .5, .9]), L=20., mu=1.)]
    C["kimlik_uclar"] = ak(max(np.abs(u["kimlik"]).max() for u in uc) < 1e-9)
    # elle: tek hisse, nakitsiz; kapalı çözüm
    q1 = Portfoy(np.array(["T"]), np.array([1.0]), np.array([10.0]), np.array([.05]), np.array([True]), 0., 0., 1.)
    r = kos(q1, x=.1)
    lo, hi = 0., 1.
    for _ in range(200):
        o = (lo + hi) / 2
        lo, hi = (o, hi) if o * .5 * (1 + np.exp(-.05 * np.sqrt(o / 10))) < .1 else (lo, o)
    C["elle_tek_hisse"] = ak(abs(r["V_K"][0] - (1 - hi) * np.exp(-.05 * np.sqrt(hi / 10)) / .9) < 1e-12)
    r = kos(p, x=p.c * .9)
    C["elle_tampon_yeter"] = ak(abs(r["A"][0]) < 1e-12 and r["satilan"][0] == 0)
    q2 = replace(q1, H=np.array([.5]), c=.5)
    r = kos(q2, x=.1, L=5.)
    nav1, son = .5 + .5 * .9, .5 + .5 * .9**5
    C["elle_yalniz_kilit"] = ak(abs(r["A"][0] - (nav1 - (son - .1 * nav1) / .9) / son) < 1e-12)
    # elle: etkisiz piyasa (V çok büyük), 3 gün kilit. İhbar 1 gün -> 2. günün bayat fiyatı; kapı %5 -> iki dilim, iki ayrı fiyat
    q3 = replace(q1, V=np.array([1e15]))
    son = .9**3
    A_el = lambda od: (od / .1 - (son - od) / .9) / son
    C["elle_ihbar"] = ak(all(abs(kos(q3, x=.1, L=3., n=n)["A"][0] - A_el(.1 * .9**min(1 + n, 3))) < 1e-9 for n in (0, 1, 2, 3)))
    n1, n2 = .9, (.81 - .05 * .9) / .95
    C["elle_kapi"] = ak(abs(kos(q3, x=.1, L=3., kapi=.05)["A"][0] - A_el(.05 * (n1 + n2))) < 1e-9)
    r = kos(replace(q1, V=np.array([.05])), x=.5, alfa=1., Y=4.)
    C["elle_yuzde10_baglar"] = ak(abs(r["en_dusuk"][0] - .9) < 1e-9)
    S = G[(G.arac == "S*") & (G.iflas == 0) & G.s.notna()]
    C["s_yildiz_A_sifir"] = ak((S.A[S.A_baz > 1e-12].abs() < 1e-9).all())
    ss = np.linspace(0, .9, 91)
    tek = []                                     # tek kök yalnız iflas dışı hücrelerde istenir
    for x in (.1, .25, .5):
        for L in (0, 5, 20):
            r = kos(p, s=ss, x=x, L=float(L))
            saglam = r["iflas"] == 0
            tek.append((np.diff(r["A"])[saglam[1:] & saglam[:-1]] < 0).all())
    C["A_s_ile_azalir"] = ak(all(tek))
    sc = s_yildiz(p, 4, "D", x=np.array([.1, .25, .1, .25]), L=np.array([0., 0, 5, 5]))
    rc = kos(p, s=np.nan_to_num(sc), x=np.array([.1, .25, .1, .25]), L=np.array([0., 0, 5, 5]))
    C["s_c_D_sifir"] = ak(np.abs(rc["D"][~np.isnan(sc)]).max() < 1e-9)
    f = rc["fiyat1"]
    kapali = 1 - rc["V_ref"] / f + rc["ZM"] / (np.array([.1, .25, .1, .25]) * f)
    C["s_c_formul"] = ak(np.abs(kapali - sc)[~np.isnan(sc)].max() < 1e-9)
    a = G[(G.L == 0) & (G.Y == 1)].set_index(["arac", "x0", "alfa"]).A
    C["SD_esit_S_yildiz"] = ak(np.abs(a["SD"] - a["S*"]).max() < 1e-9)
    b0 = kos(p, x=np.array([.1, .25, .5]), L=np.array([0., 5, 10]))
    C["kapi100_ihbar0_swing0"] = ak(all(np.allclose(kos(p, x=np.array([.1, .25, .5]), L=np.array([0., 5, 10]), **k)["A"], b0["A"], atol=1e-14) for k in (dict(kapi=1.), dict(n=0, vade=2), dict(s=0.))))
    C["gunluk_yuzde10"] = ak(G.en_dusuk.min() >= .9 - 1e-9)
    C["kilitte_satis_yok"] = ak(G.kilit_satildi.max() < 1e-12)
    g0 = G[(G.L == 0) & (G.arac == "B0")]
    C["dilim_toplami_x"] = ak((G.dilim_toplami - G.x0).abs().max() < 1e-12)
    C["eksi_nakit_yok"] = ak(G.eksi_nakit.max() < 1e-12)
    C["ZM_tekduze"] = ak(all((np.diff(h.sort_values(k).ZM) >= -1e-12).all() for k, d in (("x0", ["Y", "alfa"]), ("Y", ["x0", "alfa"])) for _, h in g0.groupby(d)))
    C["E_sinir_ve_nav"] = ak(all(v["sinira_uyar"] and abs(v["nav"] - 1) < 1e-9 for v in bilgi.values()))
    H = {k: pd.Series(v.H, v.kod) for k, v in ports.items()}
    ff = (pz.fiili_dolasim_adet * pz.kapanis / p.N).reindex(p.kod)
    degismeyen = lambda k: {j for j in p.kod[p.H > .08 * ff.to_numpy()] if abs(H[k][j] / H["TLY"][j] - 1) < 1e-12}
    C["muafiyet"] = ak(degismeyen("E1 nakit") <= {"DSTKF", "YKBNK"} and "DSTKF" in degismeyen("E1 nakit") and not degismeyen("E2 nakit")
                       and (H["E2 nakit"] <= .08 * ff * (1 + 1e-9) + (ff.isna()) * 1.).all())
    C["tp2_elle"] = ak(tp2_elle(TP, veri, t.loc["DSTKF"]) < 1e-6)
    m2 = json.loads((veri / "module2_results.json").read_text(encoding="utf8"))["ana_31tem"]
    dt = pd.read_csv(veri / "module2_dtl_ana_31tem.csv").set_index("kod").dtl_20
    C["modul2_ile_ayni"] = ak(abs(p.c - m2["net_tampon"]) < 1e-12 and abs(p.N - m2["fon_toplam_degeri"]) < 1 and (abs(t.dtl / dt.reindex(t.index) - 1) < 1e-9).all() and p.kilit.sum() == 12)
    C["tp2_kapali_formul"], C["tp2_sepet_toplami"] = ak(tp2_hata < 1e-12), ak(tp2_top < 1e-9)
    C["tp2_xmax_en_cok_1"] = ak(tp2_xmax <= 1)
    boz = panel.copy()
    boz.loc[boz.tarih > gun, ["hacim", "kapanis", "kapanis_d", "r", "pd", "hao_pd"]] = 1.2345
    p2, b2, *_ = kur(veri, boz, gun)
    C["sizinti_yok"] = ak(all(np.array_equal(p2[k].H, ports[k].H) and np.array_equal(p2[k].V, ports[k].V) and np.array_equal(p2[k].sig, ports[k].sig) for k in ports))
    return C


def brut(p: Portfoy, b) -> Portfoy:
    """Repo borcu yenilenir: brüt tampon nakit, borç özkaynakla orantılı geri ödenir."""
    g = (b.b_ters_repo + np.nan_to_num(b.b_mevduat) + b.hazir_deger) / p.N
    D = -b.b_repo / p.N
    return replace(p, c=g, D=D, O=p.O + (b.alacak + b.borc) / p.N)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).parents[1] / "data/processed")
    ap.add_argument("--yalniz-denetim", action="store_true", help="kabul denetimlerini koşar, sonuç yazmaz")
    a = ap.parse_args()
    veri, gun = a.out_dir, "2026-07-31"
    d = pd.read_parquet(a.panel, columns=["kod", "tarih", "kapanis", "kapanis_d", "hacim", "pd", "hao_pd", "sermaye"],
                        filters=[("tarih", ">=", pd.Timestamp("2026-03-01")), ("tarih", "<=", pd.Timestamp("2026-09-15")), ("kapanis", ">", 0)]).sort_values(["kod", "tarih"])
    d["r"] = np.log(d.kapanis_d / d.groupby("kod").kapanis_d.shift())
    ports, bilgi, t, b, pz, hmv = kur(veri, d, gun)
    p = ports["TLY"]
    ds = t.loc["DSTKF"]
    TP, tp_bilgi, h1, h2 = tp2(veri, ds.sigma, ds.adv)
    G = izgara(ports)
    C = denetimler(ports, bilgi, t, b, pz, hmv, veri, d, gun, G, h1, h2, TP.filter(like="xmax_").max().max(), TP)
    if a.yalniz_denetim:
        print(json.dumps({**C, "tumu_gecti": all(C.values())}, ensure_ascii=False, indent=1))
        return
    S: dict = dict(etiket="deneme; varsayıma bağlı karşı-olgusal simülasyon", gun=gun, NAV_mlr=p.N / 1e9, kilit_listesi=[str(k) for k in p.kod[p.kilit]], portfoyler=bilgi)

    # etiketler
    E = {s: ozet_etiket(G, s) for s in ("etiket_A", "etiket_ZM")}
    ana = G[(G.Y == 1) & (G.alfa == .2) & G.x0.isin((.10, .25)) & G.L.isin((0, 5))].copy()
    for s, ad in (("etiket_A", "saglam_A"), ("etiket_ZM", "saglam_ZM")):
        ana[ad] = [("(Y, α) içinde sağlam" if len(E[s][k]) == 1 else "varsayıma bağlı") for k in zip(ana.arac, ana.kilit_kapsami, ana.x0, ana.L)]
    MANSET = ["B0", "SK3", "ST2", "ST10", "SD", "S*", "G5", "İ5", "İ20", "UV20", "İ10+SD10", "E1 hisse", "E1 nakit", "E2 hisse", "E3 hisse", "E3 nakit"]
    M = ana[ana.arac.isin(MANSET)].copy()
    M["sira"] = M.arac.map({k: i for i, k in enumerate(MANSET)})
    M["A_fark"], M["ZM_fark"] = M.A - M.A_baz, M.ZM_pay - M.ZM_baz
    M = M.sort_values(["x0", "L", "sira", "kilit_kapsami"])
    sut = ["x0", "L", "arac", "kilit_kapsami", "s", "A", "A_fark", "D", "G", "ZM_mlr", "ZM_pay", "ZM_fark", "eksik", "odenen3", "gun", "bekleme", "iflas", "qv_pay", "etiket_A", "saglam_A", "etiket_ZM", "saglam_ZM"]
    M[sut].round(6).to_csv(veri / "module7_headline.csv", index=False)
    G.drop(columns=["kol", "kilit_satildi", "en_dusuk", "dilim_toplami", "eksi_nakit", "kimlik", "G", "Z", "M", "satilan", "acik", "son_cikan"]).round(6).to_csv(veri / "module7_grid.csv", index=False)
    TP.round(6).to_csv(veri / "module7_tp2.csv", index=False)
    S["tp2"] = tp_bilgi
    S["son_cikan"] = ana[ana.arac.isin(("B0", "ST10", "S*", "İ20", "E1 hisse", "E1 nakit", "E3 hisse", "E3 nakit"))][["x0", "L", "arac", "kilit_kapsami", "son_cikan", "V_ref"]].round(6).to_dict("records")

    # kırılma haritası
    n = len(X0) * len(LS)
    xx, ll = (v.ravel() for v in np.meshgrid(X0, LS, indexing="ij"))
    kir = []
    for Y in YS:
        for al in ALFA:
            kw = dict(x=xx, L=ll.astype(float), Y=Y, alfa=al)
            ys, yh, yc = s_yildiz(p, n, **kw), s_sapka(p, n, **kw), s_yildiz(p, n, "D", **kw)
            r = kos(p, s=np.nan_to_num(ys, nan=1.0), **kw)
            kir.append(pd.DataFrame(dict(x0=xx, L=ll, Y=Y, alfa=al, s_yildiz=ys, s_sapka=yh, s_c=yc, eksik=r["eksik"], gun=r["gun"], iflas=r["iflas"])))
    K = pd.concat(kir, ignore_index=True)
    K["tavan10"], K["tavan2"] = K.s_yildiz > .10, K.s_yildiz > .02
    K["nakit"], K["fiyat"] = K.eksik > 1e-9, (K.s_sapka / K.s_yildiz < .5) & (K.s_yildiz > 1e-9)
    K.round(6).to_csv(veri / "module7_break.csv", index=False)
    S["kirilma_ana"] = K[(K.Y == 1) & (K.alfa == .2)].round(6).to_dict("records")

    # koşu eşikleri ve A(x)
    ar = ["B0", "ST2", "ST10", "SD10", "SD", "G5", "İ5", "İ20", "İ10+SD10", "E1 hisse", "E1 nakit", "E2 hisse", "E3 hisse", "E3 nakit"]
    x, eg = egri(ports, ar)
    S["kosu"], artik = [], 0.0
    for (k, L), A in eg.items():
        sn, h = sabit_nokta(ports, k, L, x, A, (.05, .10, .25), (.5, 1, 2, 5))
        artik = max(artik, h)
        for x0 in (.05, .10, .25):
            bm, bc = kosu_esik(x, A, x0)
            S["kosu"].append(dict(arac=k, L=L, x0=x0, beta_mumkun=bm, beta_kacinilmaz=bc, sabit_nokta={str(be): [round(v, 4) for v in sn[(x0, be)]] for be in (.5, 1, 2, 5)}))
    C["sabit_nokta_artigi"] = artik < 1e-6
    pd.DataFrame({f"{k} L={L}": A[9:600:10] for (k, L), A in eg.items()}, index=pd.Index(x[9:600:10].round(3), name="x")).round(6).to_csv(veri / "module7_curve.csv")

    # tek tek duyarlılıklar (x0 %10 ve %25, L 0 ve 5, Y 1, alfa %20)
    dar = dict(x0=(.10, .25), ys=(1.0,), alfa=(.2,), ls=(0, 5))
    tum = [*ARAC, *PORT_ARAC]
    oz_port, oz_bilgi, *_ = kur(veri, d, gun, ozatd_sermaye=True)
    yon_port, yon_bilgi, *_ = kur(veri, d, gun, kat=2.0)
    ports8, bilgi8, t8, b8, *_ = kur(veri, d, "2026-08-31")
    S["portfoyler_ozatd_sermaye"], S["portfoyler_31agu"], S["portfoyler_yonetici_toplami"] = oz_bilgi, bilgi8, yon_bilgi
    S["kilit_listesi_31agu"] = [str(k) for k in ports8["TLY"].kod[ports8["TLY"].kilit]]
    ters = lambda q: replace(q, c=q.c - b.b_ters_repo / p.N, O=q.O + b.b_ters_repo / p.N)
    brt = lambda q: replace(brut(replace(q, c=p.c), b), c=brut(p, b).c + q.c - p.c, O=q.O + (b.alacak + b.borc) / p.N)
    kollar = {"ana": (ports, {}), "brüt tampon": ({k: brt(v) for k, v in ports.items()}, {}), "ters repo ödenmez": ({k: ters(v) for k, v in ports.items()}, {}),
              "Diğer kalemde %20 gizli kayıp": (ports, dict(mu=.2)), "orantılı dilim": (ports, dict(dilim=1)), "tampon korunur": (ports, dict(koru=1)),
              "φ = 2/3": (ports, dict(phi=2 / 3)), "kilit sonrası hacim %10": (ports, dict(hacim=.1)), "kilitte hacmin %1'i satılır": (ports, dict(kilit_satis=.01)),
              "takas T+2": (ports, dict(takas=1)), "bütün hisseler kilitli": (ports, dict(hepsi=1)), "31.08 portföyü": (ports8, {}), "OZATD paydası sermaye": (oz_port, {}), "yönetici toplamı sınırı": (yon_port, {})}
    duy = []
    ortak = {ad: ek for ad, (pp, ek) in kollar.items() if pp is ports}
    s = izgara(ports, tum, **dar, kollar=ortak)
    duy.append(s)
    for ad, (pp, ek) in kollar.items():
        if pp is not ports:
            s = izgara(pp, tum, **dar)
            duy.append(s[s.kilit_kapsami == "12 hisse"].assign(kol=ad))
    yv = izgara(ports, ["B0", "ST2", "ST3", "ST10", "SK1", "SK3", "G5", "G10", "İ5", "İ10", "İ20", *PORT_ARAC], **dar, yay=10)
    duy.append(yv[yv.kilit_kapsami == "12 hisse"].assign(kol="talep 10 güne yayılı"))
    for ad, ek in (("kapıda ön satış", dict(onsatis=1)),):
        s = izgara(ports, ["B0", "G5", "G10"], **dar, hepsi=0)
        for k in ("G5", "G10"):
            m = s.arac == k
            r = kos(p, x=s.x0[m].to_numpy(), L=s.L[m].to_numpy(float), kapi=ARAC[k]["kapi"], **ek)
            for c in ("A", "D", "ZM", "ZM_pay", "eksik", "gun", "bekleme", "kimlik"):
                s.loc[m, c] = r[c]
        s["etiket_A"], s["etiket_ZM"] = [etiket(q, w) for q, w in zip(s.A, s.A_baz)], [etiket(q, w) for q, w in zip(s.ZM_pay, s.ZM_baz)]
        duy.append(s.assign(kol=ad))
    for ek in (.05, .10):                        # ön kaçış: kapı beklentisi itfayı artırır, kıyas ek itfasız baz
        s = izgara(ports, ["B0", "G5", "G10"], **dar, hepsi=0)
        for k in ("G5", "G10"):
            m = s.arac == k
            r = kos(p, x=s.x0[m].to_numpy() + ek, L=s.L[m].to_numpy(float), kapi=ARAC[k]["kapi"])
            for c in ("A", "D", "ZM", "ZM_pay", "eksik", "gun", "bekleme", "kimlik"):
                s.loc[m, c] = r[c]
        s["etiket_A"], s["etiket_ZM"] = [etiket(q, w) for q, w in zip(s.A, s.A_baz)], [etiket(q, w) for q, w in zip(s.ZM_pay, s.ZM_baz)]
        duy.append(s.assign(kol=f"kapıda ön kaçış +{int(ek*100)} puan"))
    Y_ = pd.concat(duy, ignore_index=True)
    Y_["ZM_mlr"] = Y_.ZM * np.where(Y_.kol == "31.08 portföyü", ports8["TLY"].N, p.N) / 1e9
    ag = Y_[Y_.kol == "ana"].set_index(["arac", "x0", "L"]).gun
    fark = Y_.gun.to_numpy() - ag.reindex(pd.MultiIndex.from_frame(Y_[["arac", "x0", "L"]])).to_numpy()
    Y_["takvim_kaymasi"] = (Y_.kol == "takas T+2") & (fark > 0) & (fark <= 2)       # K-nakit sayılmaz
    C["kimlik_duyarlilik"] = bool(Y_.kimlik.abs().max() < 1e-9)
    C["E_sinir_duyarlilik"] = all(v["sinira_uyar"] and abs(v["nav"] - 1) < 1e-9 for q in (oz_bilgi, bilgi8, yon_bilgi) for v in q.values())
    Y_[["kol", "x0", "L", "arac", "s", "A", "D", "ZM_mlr", "ZM_pay", "eksik", "gun", "bekleme", "takvim_kaymasi", "iflas", "A_baz", "etiket_A", "etiket_ZM"]].round(6).to_csv(veri / "module7_sensitivity.csv", index=False)
    taban = Y_[Y_.kol == "ana"].set_index(["arac", "x0", "L"])
    deg = {}
    for s in ("etiket_A", "etiket_ZM"):
        for _, r in Y_[Y_.kol != "ana"].iterrows():
            if r[s] != taban.loc[(r.arac, r.x0, r.L), s]:
                deg.setdefault(s, {}).setdefault(f"{r.arac} | x0={r.x0} | L={r.L}", {})[r.kol] = f"{taban.loc[(r.arac, r.x0, r.L), s]} → {r[s]}"
    S["etiketi_degistiren_kollar"] = deg
    S["acceptance_checks"] = {**C, "tumu_gecti": all(C.values())}
    (veri / "module7_results.json").write_text(json.dumps(S, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf8")
    print(json.dumps(S["acceptance_checks"], ensure_ascii=False))


if __name__ == "__main__":
    main()
