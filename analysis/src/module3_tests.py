"""Modül 3 kabul denetimleri: elle çözülmüş küçük ağlar (veri gerekmez) ve veri üstünde özellik testleri."""
from __future__ import annotations

import math

import numpy as np

import module3_contagion as m


def ag(E, C, D, H, P, sig, V, kur, W=None, repo=(), pay=None, F=None):
    E, H, P = np.array(E, float), np.array(H, float), np.array(P, float)
    n, k = H.shape
    r = list(zip(*repo)) if repo else [[], [], [], []]
    g = m.Ag([f"F{i}" for i in range(n)], np.array(kur), E, np.array(C, float), np.array(D, float), H, np.zeros((n, k)) if F is None else np.array(F, float),
             np.zeros((n, n)) if W is None else np.array(W, float), np.zeros(n), [f"K{j}" for j in range(k)], P, np.array(sig, float), np.array(V, float), np.array(V, float),
             np.full(k, 1e12) if pay is None else np.array(pay, float), np.full(k, 1e12), np.array(r[0], int), np.array(r[1], int), np.array(r[2], float), np.array(r[3], float),
             np.zeros(n), np.zeros(n), np.ones(n, bool), np.zeros(n, bool))
    g.ek["kalan"] = E - (g.C + np.bincount(g.Ri, g.Rd, n) + H @ P + g.W.sum(axis=1) - g.D)
    return g


def yakin(a, b, t=1e-9):
    return bool(abs(a - b) <= t * max(1.0, abs(b)))


def elle() -> dict:
    t = {}
    # 1) Tek hisse, iki fon. A: 1000 hisse @1, itfa 100. sigma=0.1, V=100. Elle: tur 1 satış 100 -> P=exp(-0.1)
    g = ag([1000, 500], [0, 0], [0, 0], [[1000], [500]], [1.0], [0.1], [100.0], [0, 1])
    s = np.array([100.0, 0.0])
    r = m.kos(g, s, m.Ayar(denetle=True, siki=True), 0)
    p1 = math.exp(-0.1)
    # sonraki turlar: eksik nakit devreder; elle aynı özyineleme
    q, p, kalan, LA, LB, h = 0.0, 1.0, 100.0, 0.0, 0.0, 1000.0
    for _ in range(r["tur"]):
        dq = kalan / p
        q += dq
        yp = math.exp(-0.1 * math.sqrt(q / 100.0))
        o = (p + yp) / 2
        LA += dq * (p - o) + (h - dq) * (p - yp); LB += 500 * (p - yp)
        kalan -= dq * o; h -= dq; p = yp
    t["elle_tek_hisse_ilk_tur"] = yakin(r["iz"][0], 100 * (1 - (1 + p1) / 2) + 900 * (1 - p1) + 500 * (1 - p1))
    t["elle_tek_hisse_son"] = yakin(r["fon_zarar"][0], LA) and yakin(r["fon_zarar"][1], LB) and yakin(LB, 500 * (1 - p))
    t["elle_muhasebe"] = r["hata"] < 1e-12
    # 2) Kaldıraçlı fon, etki yok (sigma=0): E=100, D=50, hisse 150; itfa 10 -> borç 5 azalır, 15 satılır, D/E=0.5
    g = ag([100.0], [0], [50.0], [[150.0]], [1.0], [0.0], [1.0], [0])
    r = m.kos(g, np.array([10.0]), m.Ayar(denetle=True, siki=True), 0)
    t["elle_kaldirac"] = yakin(r["H"][0, 0], 135) and yakin(r["D"][0], 45) and yakin(r["E"][0], 90) and yakin(r["qf"][0], 15)
    # 3) Kaldıraçlı fonda fiyat zararı: komşu satışı p=0.9 yaparsa E=150-100=50, zarar 15, D/E=2 -> toplam borç hedefi 2E
    g = ag([50.0, 1000.0], [0, 0], [100.0, 0], [[150.0], [1000.0]], [1.0], [0.1], [1e3], [1, 0])
    r = m.kos(g, np.array([0.0, 100.0]), m.Ayar(denetle=True, siki=True), 0)
    t["kaldirac_orani_korunur"] = yakin(r["D"][0] / r["E"][0], 2.0, 1e-5) and r["hata"] < 1e-12
    # 4) Birbirinin payını tutan iki fon (farklı kurucu): A, B'nin %40'ını; B, A'nın %20'sini tutuyor. L = (I-Pi)^-1 z
    g = ag([100.0, 100.0, 1e4], [0, 0, 0], [0, 0, 0], [[60.0, 0], [0, 80.0], [1e4, 0]], [1.0, 1.0], [0.05, 0.05], [1e3, 1e3], [0, 1, 2], W=[[0, 40, 0], [20, 0, 0], [0, 0, 0]])
    r = m.kos(g, np.array([0, 0, 1000.0]), m.Ayar(denetle=True, siki=True), 2)
    d = 1 - math.exp(-0.05)                                                  # ilk tur: 1000 satış, V=1000
    LA = 60 * d / (1 - 0.4 * 0.2)
    t["elle_karsilikli_pay"] = yakin(r["iz"][0] - (1000 * d / 2 + 9000 * d), LA * 1.2, 1e-9)
    # 5) Kurucu içi pay konsolide: A (kurucu 1) aynı kurucudan B'nin %50'sini tutar
    g = ag([50.0, 100.0, 1000.0], [0, 0, 0], [0, 0, 0], [[0.0], [100.0], [1000.0]], [1.0], [0.1], [100.0], [1, 1, 0], W=[[0, 50, 0], [0, 0, 0], [0, 0, 0]])
    r = m.kos(g, np.array([0, 0, 50.0]), m.Ayar(siki=True), 0)
    t["elle_konsolidasyon"] = yakin(r["kurucu_zarar"][1], 100 * r["dusus"][0]) and yakin(g.dis[1], 50)
    # 6) Teminat eşiği: borç 96'ya karşı 100 değer, oran 1.0417; eşik 0.9 ancak fiyat < 0.864 olunca aşılır
    def tem(x, esik):
        g = ag([1000.0, 200.0], [0, 104.0], [0, 0], [[1000.0], [0.0]], [1.0], [0.1], [100.0], [0, 1], repo=[(1, 0, 96.0, 100.0)])
        return m.kos(g, np.array([x, 0.0]), m.Ayar(esik=esik, denetle=True, siki=True), 0)
    a, b = tem(50.0, 0.9), tem(300.0, 0.9)
    t["elle_teminat_esigi"] = (a["ilk_tetik"] is None and yakin(a["fon_zarar"][1], 0) and b["ilk_tetik"] is not None and b["fon_zarar"][1] > 0
                               and yakin(tem(300.0, None)["fon_zarar"][1], 0) and b["hata"] < 1e-12)
    # 7) T2: 96 borç, 80 teminat, etki yok -> zarar 16
    g = ag([200.0], [104.0], [0], [[0.0]], [1.0], [0.0], [1.0], [1], repo=[(0, 0, 96.0, 80.0)])
    r = m.kos(g, np.zeros(1), m.Ayar(siki=True), None, zorla=np.array([True]))
    t["elle_t2_acik"] = yakin(r["fon_zarar"][0], 16.0)
    # 8) K1: ağırlıklar 40/30/6/4 (+20 nakit) -> 6 ve 30 %5'e, 40 %20'ye iner
    g = ag([100.0], [20.0], [0], [[40.0, 30.0, 6.0, 4.0]], [1.0] * 4, [0.1] * 4, [1.0] * 4, [0])
    k = m.kural(g, True, None, "nakit", "fon")
    t["elle_k1_kirpma"] = bool(np.allclose(k.H[0], [20, 5, 5, 4])) and yakin(k.C[0], 66)
    return {a: bool(b) for a, b in t.items()}


def ozellik(g: m.Ag) -> dict:
    """Gerçek ağ üzerinde değişmezler."""
    t = {}
    n = len(g.fon)
    A, T1 = m.Ayar(denetle=True, siki=True), m.Ayar(esik=0.9, denetle=True, siki=True)
    t["sok_yoksa_zarar_0"] = m.kos(g, np.zeros(n), T1)["fon_zarar"].sum() == 0
    kapali, art, muh, sinir, yak, dis_ok = True, True, 0.0, True, True, True
    for j in range(len(m.KURUCU)):
        s = m.sok(g, j, 0.10)
        r = m.kos(g, s, replace_(T1, k_hisse=False, k_pay=False, k_teminat=False), j)
        kapali &= abs(np.delete(r["kurucu_zarar"], j)).sum() < 1e-6 * g.E.sum() * 1e-6
        dizi = [m.kos(g, m.sok(g, j, x), T1, j) for x in (0.05, 0.10, 0.25)]
        yd = [m.kos(g, s, replace_(T1, Y=y), j) for y in (0.5, 1, 1.5, 2)]
        bd = [m.kos(g, s, replace_(T1, beta=b), j) for b in (0, 0.5, 1)]
        for d in (dizi, yd, bd):
            z = [r["fon_zarar"].sum() for r in d]
            art &= all(b >= a * (1 - 1e-9) for a, b in zip(z, z[1:]))
            muh = max(muh, *(r["hata"] for r in d))
            sinir &= all((r["H"] >= -1e-6).all() and (r["E"] >= -1e-3).all() and ((r["qf"] <= g.H.sum(0) + 1e-6)).all() for r in d)
        yak &= all(r["yakinsadi"] for r in dizi)
        dis_ok &= abs(s.sum() - 0.1 * (g.E - (g.W * g.ici).sum(0))[g.kur == j].sum()) < 1
    t.update(kanallar_kapali_zarar_0=kapali, zarar_x_Y_beta_ile_artar=art, muhasebe_her_turda_kapanir=muh < 1e-9, stok_ve_nav_sinirlari=sinir,
             ana_kosular_yakinsadi=yak, sok_dis_nav_uzerinden=dis_ok, _muhasebe_azami_hata=muh)
    # fon sırası
    p = np.random.default_rng(0).permutation(n)
    ters = np.argsort(p)
    g2 = m.replace(g, fon=[g.fon[i] for i in p], kur=g.kur[p], E=g.E[p], C=g.C[p], D=g.D[p], H=g.H[p], F=g.F[p], W=g.W[np.ix_(p, p)], X=g.X[p], Ri=ters[g.Ri],
                   gorunen=g.gorunen[p], gyf=g.gyf[p], ost=g.ost[p], ppf=g.ppf[p], ek=dict(g.ek, kalan=g.ek["kalan"][p]))
    a, b = m.kos(g, m.sok(g, 0, .1), T1, 0), m.kos(g2, m.sok(g2, 0, .1), T1, 0)
    t["fon_sirasi_etkisiz"] = bool(np.allclose(a["fon_zarar"][p], b["fon_zarar"], rtol=1e-9))
    return {k: (bool(v) if not k.startswith("_") else float(v)) for k, v in t.items()}


def replace_(a, **k):
    from dataclasses import replace
    return replace(a, **k)


if __name__ == "__main__":
    for a, b in elle().items():
        print("GEÇTİ" if b else "KALDI", a)
