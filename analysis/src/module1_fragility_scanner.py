#!/usr/bin/env python3
"""Modul 1: ex-ante TEFAS kirilganlik taramasi (PPF ve serbest fonlar).

Kural: ozellikler yalniz CUTOFF (dahil) oncesi satirlardan uretilir. Etiketler
build_features() fonksiyonuna hic verilmez. Kesim sonrasi veri yalnizca
post_hoc_descriptive() icinde, betimleyici ek olarak kullanilir.

Yuksek skor istatistiksel benzerliktir; fon veya kurucu hakkinda usulsuzluk
ya da risk tespiti degildir.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Sabitler
# ---------------------------------------------------------------------------

CUTOFF = pd.Timestamp("2026-09-01")
POSTHOC_END = pd.Timestamp("2026-10-14")
WINDOW = 120
SENSITIVITY_WINDOWS = (60, 250)
MIN_PRICE_DAYS = 60
ALLOCATION_DAYS = 20
SEED = 20260901
N_PERM = 100_000
N_BOOT = 10_000
BONFERRONI_P = 0.025

DISCLAIMER = (
    "Yüksek skor istatistiksel benzerliktir; fon veya kurucu hakkında "
    "usulsüzlük ya da risk tespiti değildir."
)

# TCMB gecelik borc verme orani (basit, yillik %), yururluk tarihiyle.
TAVAN = {
    "2025-04-18": 49.0,
    "2025-07-25": 46.0,
    "2025-09-12": 43.5,
    "2025-10-24": 42.5,
    "2025-12-12": 41.0,
    "2026-01-23": 40.0,
}
TAVAN_URL = (
    "https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB+TR/Main+Menu/"
    "Temel+Faaliyetler/Para+Politikasi/Merkez+Bankasi+Faiz+Oranlari/faiz-oranlari"
)

# SPK Bulteni 2026/61 listesi (7 kurucu, 131 fon).
SPK_URL = "https://spk.gov.tr/data/6aac56ff8f95db07100fd82d/2026-61.pdf"
SPK_LABELS = {
    "TERA": "TLY TP2 TLV THF DOH T3B",
    "PUSULA": "PHB PBH PDG PDC PGH PHN PKD PNU PKZ PRY PKM PCS",
    "ATLAS": "LGO BSH AP5 BAC AP4 ABG LAI KHD BTJ KLH PPT PSE SNY DFI GCD UHS",
    "A1 CAPITAL": "BHN BYZ CBD CAH CHY AJ1 PAB P1A SEH",
    "BULLS": "BLA BOS BBO BP5 BOH BI5 BBN BDO IHY BIK BMU BPZ BSN BUC YLZ",
    "HEDEF": (
        "HLR HEH HAT HKM HIM HPL HDH HBV HDA HVA HMK HGH HGJ HPI HFI HKP HPF "
        "HMV FNT NFK HYV HPH HKJ HVB HVC DUH HDK HPZ KSA HPP HIN"
    ),
    "PARDUS": (
        "AP6 PAO BST PHY BRT BHH PBY BSE BDI AC7 PCH PDH DHI DRH PGE KHA AC8 "
        "IAU AC5 KRH PKU PMH PMP MGE POF POS POB PO9 PPO POI PO8 OHI POU PO7 "
        "AC4 PST PSR SHI CSH PYD PYI PYR"
    ),
}
EXPECTED_LABEL_COUNTS = {
    "TERA": 6, "PUSULA": 12, "ATLAS": 16, "A1 CAPITAL": 9,
    "BULLS": 15, "HEDEF": 31, "PARDUS": 42,
}

# Planin beklentileri (N = gri haric uygun fon, P = y=1).
EXPECTED_UNIVERSES = {"A": (148, 13), "B_full": (1164, 113), "B_HISSE": (236, 108)}
EXPECTED_FOUNDERS = 61
EXPECTED_LOCAL_LABELS = 129

TRACKED = ("TP2", "TLY", "T3B", "DOH", "TLV", "THF")
FAMILIES = ("F1", "F2", "F3", "F4")
FAMILY_SCORE_COLS = {"F1": "F1_pct", "F2": "F2", "F3": "F3", "F4": "F4"}

INFO_COLS = [
    "fonKodu", "fonUnvan", "tarih", "fiyat",
    "tedPaySayisi", "kisiSayisi", "portfoyBuyukluk",
]
INFO_NUMERIC = ["fiyat", "tedPaySayisi", "kisiSayisi", "portfoyBuyukluk"]
DIST_NON_WEIGHT = {"fonKodu", "fonUnvan", "tarih", "bilFiyat", "rn"}


# ---------------------------------------------------------------------------
# Yukleme
# ---------------------------------------------------------------------------

def _to_day(values: pd.Series) -> pd.Series:
    return pd.to_datetime(values).astype("datetime64[ns]").dt.normalize()


def _read_many(directory: Path, pattern: str, columns: list[str] | None) -> pd.DataFrame:
    files = sorted(directory.glob(pattern))
    if not files:
        raise FileNotFoundError(f"'{pattern}' ile eslesen dosya yok: {directory}")
    frames = []
    for path in files:
        frame = pd.read_parquet(path, columns=columns, engine="pyarrow")
        # Dosya bazinda cevrilir: dosyalar arasi tarih tipi farki birlestirmeyi bozmasin.
        frame["tarih"] = _to_day(frame["tarih"])
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def load_info(tefas_dir: Path) -> pd.DataFrame:
    info = _read_many(tefas_dir, "info_YAT_*.parquet", INFO_COLS)
    for col in INFO_NUMERIC:
        info[col] = pd.to_numeric(info[col], errors="coerce").astype("float64")
    info.loc[~(info["fiyat"] > 0), "fiyat"] = np.nan
    info = info.drop_duplicates(["fonKodu", "tarih"], keep="last")
    return info.sort_values(["fonKodu", "tarih"], kind="mergesort").reset_index(drop=True)


def load_dist(tefas_dir: Path) -> pd.DataFrame:
    dist = _read_many(tefas_dir, "dist_YAT_*.parquet", None)
    weights = [c for c in dist.columns if c not in DIST_NON_WEIGHT]
    numeric = {c: pd.to_numeric(dist[c], errors="coerce").astype("float64") for c in weights}
    dist = pd.concat([dist[["fonKodu", "tarih"]], pd.DataFrame(numeric, index=dist.index)], axis=1)
    dist = dist.drop_duplicates(["fonKodu", "tarih"], keep="last")
    return dist.sort_values(["fonKodu", "tarih"], kind="mergesort").reset_index(drop=True)


def load_tlref(makro_path: Path) -> pd.DataFrame:
    tl = pd.read_parquet(makro_path, columns=["tarih", "tlref"], engine="pyarrow")
    tl["tarih"] = _to_day(tl["tarih"])
    tl["tlref"] = pd.to_numeric(tl["tlref"], errors="coerce").astype("float64")
    return tl.sort_values("tarih", kind="mergesort").reset_index(drop=True)


def load_labels() -> pd.DataFrame:
    rows = [
        {"kod": code, "spk_kurucu": founder}
        for founder, codes in SPK_LABELS.items()
        for code in codes.split()
    ]
    labels = pd.DataFrame(rows)
    counts = labels["spk_kurucu"].value_counts().to_dict()
    assert len(labels) == 131, f"etiket sayisi 131 degil: {len(labels)}"
    assert labels["kod"].is_unique, "etiket kodlarinda tekrar var"
    assert counts == EXPECTED_LABEL_COUNTS, f"kurucu dagilimi farkli: {counts}"
    return labels


# ---------------------------------------------------------------------------
# Unvan, kurucu, evren
# ---------------------------------------------------------------------------

def norm_title(title: object) -> str:
    if not isinstance(title, str):
        return ""
    text = title.replace("İ", "I").replace("ı", "I")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return " ".join(text.upper().split())


def parse_founder(normalized: str) -> tuple[str, bool]:
    match = re.match(r"^(.*?)\s+(PORTFOY|PYS)\b", normalized)
    if match:
        return match.group(1).strip(), True
    return normalized, False


def build_universe(normalized: str) -> tuple[str | None, str | None]:
    """(evren, tabaka). PARA PIYASASI once gelir: A evreni serbest PPF'leri de kapsar."""
    if "PARA PIYASASI" in normalized:
        return "A", "KATILIM" if "KATILIM" in normalized else "KONVANSIYONEL"
    if "SERBEST" not in normalized:
        return None, None
    if "DOVIZ" in normalized:
        asset = "DOVIZ"
    elif "HISSE SENEDI" in normalized:
        asset = "HISSE"
    else:
        asset = "DIGER"
    private = re.search(r"\bOZEL\b(?!\s+SEKTOR)", normalized) is not None
    return "B", f"{asset}_OZEL" if private else asset


# ---------------------------------------------------------------------------
# Ozellikler
# ---------------------------------------------------------------------------

def _asof(ref_dates: np.ndarray, ref_values: np.ndarray, query: np.ndarray) -> np.ndarray:
    """Her sorgu tarihi icin o tarihte veya oncesinde bilinen son deger."""
    idx = np.searchsorted(ref_dates, query, side="right") - 1
    out = np.full(len(query), np.nan)
    ok = idx >= 0
    out[ok] = ref_values[idx[ok]]
    return out


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    if len(a) < 3:
        return np.nan
    da, db = a - a.mean(), b - b.mean()
    denom = math.sqrt(float((da * da).sum()) * float((db * db).sum()))
    return float((da * db).sum() / denom) if denom > 0 else np.nan


def f1_premium(prices: np.ndarray, dates: np.ndarray, gaps: np.ndarray) -> dict:
    """Yillik bilesik fon getirisi eksi ayni araliktaki bilesik koridor tavani."""
    cap_dates = np.array(list(TAVAN.keys()), dtype="datetime64[ns]")
    cap_values = np.array(list(TAVAN.values()), dtype="float64")
    days = int(gaps.sum())
    cap = _asof(cap_dates, cap_values, dates[:-1])
    r_fund = float((prices[-1] / prices[0]) ** (365.0 / days) - 1.0)
    growth = float(np.prod(1.0 + cap * gaps / 36500.0))
    r_cap = float(growth ** (365.0 / days) - 1.0) if np.isfinite(growth) else np.nan
    return {"R_fon": r_fund, "R_tavan": r_cap, "F1": r_fund - r_cap}


def f2_smoothing(prices, dates, gaps, universe, tl_dates, tl_values) -> dict:
    """TLREF uzeri getiride sira otokorelasyonu ve Sharpe."""
    rf = np.log1p(_asof(tl_dates, tl_values, dates[:-1]) / 36500.0)
    log_ret = np.log(prices[1:] / prices[:-1])
    excess = log_ret / gaps - rf if universe == "A" else log_ret - gaps * rf
    excess = excess[np.isfinite(excess)]

    out = {
        "rho1": np.nan, "sharpe": np.nan, "vr5": np.nan, "xi": np.nan,
        "uc_getiri": int(np.any(np.abs(prices[1:] / prices[:-1] - 1.0) > 0.25)),
    }
    if len(excess) < 10:
        return out
    ranks = pd.Series(excess).rank(method="average").to_numpy()
    out["rho1"] = _pearson(ranks[1:], ranks[:-1])
    std = float(excess.std(ddof=1))
    if std > 1e-15:
        out["sharpe"] = float(excess.mean() / std)
        var1 = float(excess.var(ddof=1))
        sums5 = np.convolve(excess, np.ones(5), mode="valid")
        out["vr5"] = float(sums5.var(ddof=1) / (5.0 * var1))
    if np.isfinite(out["rho1"]) and 0.0 <= out["rho1"] <= 0.5:
        out["xi"] = 1.0 / (1.0 + 2.0 * out["rho1"])
    return out


def f3_allocation(alloc: pd.DataFrame | None, universe: str) -> dict:
    """Son ALLOCATION_DAYS gunun ortalama varlik dagilimindan alt ozellikler."""
    keys = ["karsi_taraf", "ozel_kredi", "sinif_hhi", "kaldirac",
            "tani_tr", "tani_hs", "tani_yyf", "tani_vint", "tani_vmtl_khtl"]
    out = {k: np.nan for k in keys}
    if alloc is None or alloc.empty:
        return out
    values = alloc.drop(columns=["fonKodu", "tarih"]).dropna(how="all")
    if values.empty:
        return out
    w = values.fillna(0.0).mean(axis=0)

    def total(*cols: str) -> float:
        return float(sum(w.get(c, 0.0) for c in cols))

    positive = w.clip(lower=0.0)
    gross = float(positive.sum())
    out["tani_tr"] = total("tr")
    out["tani_hs"] = total("hs")
    out["tani_yyf"] = total("yyf")
    out["tani_vint"] = total("vint")
    out["tani_vmtl_khtl"] = total("vmtl", "khtl")
    if gross <= 0:
        return out
    if universe == "A":
        out["karsi_taraf"] = max(total("tr", "btas"), 0.0) / gross
        out["ozel_kredi"] = max(total("ost", "fb", "osks", "vdm", "bb", "osdb", "oksyd"), 0.0) / gross
    else:
        out["sinif_hhi"] = float(((positive / gross) ** 2).sum())
        out["kaldirac"] = -sum(min(0.0, total(c)) for c in ("r", "bpp", "tpp")) + 0.0
    return out


def f4_flow(window: pd.DataFrame) -> dict:
    """Yatirimci basina buyukluk ve pencere ici net akim."""
    price = window["fiyat"].to_numpy()
    shares = window["tedPaySayisi"].to_numpy()
    aum = window["portfoyBuyukluk"].to_numpy()
    investors = float(window["kisiSayisi"].iloc[-1])
    aum_last = float(aum[-1])

    per_head = math.log(aum_last / investors) if aum_last > 0 and investors > 0 else np.nan
    flows = np.diff(shares) * price[1:]
    positive_aum = aum[aum > 0]
    if positive_aum.size and np.isfinite(flows).any():
        net_flow = float(np.nansum(flows) / positive_aum.mean())
    else:
        net_flow = np.nan
    growth = float(aum_last / aum[0] - 1.0) if aum[0] > 0 and aum_last > 0 else np.nan
    return {
        "kisi_basi": per_head, "net_akim": net_flow, "aum_buyume": growth,
        "aum_kesim": aum_last, "kisi_kesim": investors,
    }


def _pct(frame: pd.DataFrame, col: str) -> pd.Series:
    """Tabaka ici yuzdelik: (ortalama sira - 0.5) / n."""
    grouped = frame.groupby(["evren", "tabaka"])[col]
    return (grouped.rank(method="average") - 0.5) / grouped.transform("count")


def composite(frame: pd.DataFrame, families=FAMILIES, min_filled: int = 3) -> pd.Series:
    values = frame[[FAMILY_SCORE_COLS[f] for f in families]]
    return values.mean(axis=1).where(values.notna().sum(axis=1) >= min_filled)


def build_features(info: pd.DataFrame, dist: pd.DataFrame, tlref: pd.DataFrame,
                   window: int = WINDOW):
    """Ex-ante ozellik matrisi. Etiket almaz; kesimi kendi icinde uygular.

    Donus: (features, min_gozlem_alti, kurucu_haritasi, ayristirilamayan, kesimde_fiyatli)
    """
    info = info[info["tarih"] <= CUTOFF]
    dist = dist[dist["tarih"] <= CUTOFF]
    tlref = tlref[tlref["tarih"] <= CUTOFF].dropna(subset=["tlref"])
    tl_dates = tlref["tarih"].to_numpy(dtype="datetime64[ns]")
    tl_values = tlref["tlref"].to_numpy()

    priced_all = info[info["fiyat"].notna()]
    per_day = priced_all.groupby("tarih").size().sort_index()
    trading_days = per_day[per_day >= 0.5 * per_day.median()].index
    alloc_days = trading_days[-ALLOCATION_DAYS:]
    alloc_groups = {
        code: group for code, group in dist[dist["tarih"].isin(alloc_days)].groupby("fonKodu")
    }

    rows, short_rows = [], []
    founder_map: dict[str, str] = {}
    unparsed: list[str] = []
    priced_at_cutoff: set[str] = set()

    for code, history in info.groupby("fonKodu", sort=True):
        title = history["fonUnvan"].iloc[-1]
        normalized = norm_title(title)
        founder, parsed = parse_founder(normalized)
        founder_map[code] = founder

        priced = history[history["fiyat"].notna()]
        if priced.empty or priced["tarih"].iloc[-1] != CUTOFF:
            continue
        priced_at_cutoff.add(code)
        if not parsed:
            unparsed.append(code)

        universe, stratum = build_universe(normalized)
        if universe is None:
            continue
        base = {
            "kod": code, "unvan": title, "kurucu": founder, "evren": universe,
            "tabaka": stratum, "n_fiyat_gunu": int(len(priced)),
        }
        if len(priced) < MIN_PRICE_DAYS:
            short_rows.append(base)
            continue

        frame = priced.tail(window + 1)
        prices = frame["fiyat"].to_numpy()
        dates = frame["tarih"].to_numpy(dtype="datetime64[ns]")
        gaps = np.diff(dates).astype("timedelta64[D]").astype("int64").astype("float64")

        row = dict(base)
        row["pencere"] = int(len(frame) - 1)
        row["unvan_hisse"] = int("HISSE SENEDI" in normalized)
        row.update(f1_premium(prices, dates, gaps))
        row.update(f2_smoothing(prices, dates, gaps, universe, tl_dates, tl_values))
        row.update(f3_allocation(alloc_groups.get(code), universe))
        row.update(f4_flow(frame))
        rows.append(row)

    features = pd.DataFrame(rows)
    if features.empty:
        raise RuntimeError("uygun fon yok: kesim tarihinde fiyat bulunamadi")

    for col in ("F1", "rho1", "sharpe", "karsi_taraf", "ozel_kredi",
                "sinif_hhi", "kaldirac", "kisi_basi", "net_akim"):
        features[f"{col}_pct"] = _pct(features, col)

    features["F2"] = features[["rho1_pct", "sharpe_pct"]].mean(axis=1)
    is_a = features["evren"] == "A"
    f3_a = features[["karsi_taraf_pct", "ozel_kredi_pct"]].mean(axis=1)
    f3_b = features[["sinif_hhi_pct", "kaldirac_pct"]].mean(axis=1)
    features["F3"] = f3_a.where(is_a, f3_b)
    features["F4"] = features[["kisi_basi_pct", "net_akim_pct"]].mean(axis=1)
    features["SKOR"] = composite(features)

    short = pd.DataFrame(short_rows, columns=[
        "kod", "unvan", "kurucu", "evren", "tabaka", "n_fiyat_gunu"])
    return features, short, founder_map, unparsed, priced_at_cutoff


# ---------------------------------------------------------------------------
# Sizinti testi
# ---------------------------------------------------------------------------

def leakage_test(info, dist, tlref, baseline: pd.DataFrame) -> None:
    """Kesim sonrasi tum degerler bozulunca ozellikler birebir ayni kalmali."""
    rng = np.random.default_rng(SEED)
    bad_info, bad_dist, bad_tl = info.copy(), dist.copy(), tlref.copy()

    mask = (bad_info["tarih"] > CUTOFF).to_numpy()
    assert mask.any(), "sizinti testi icin kesim sonrasi satir yok"
    for col in INFO_NUMERIC:
        bad_info.loc[mask, col] = rng.uniform(1.0, 1e9, int(mask.sum()))
    bad_info.loc[mask, "fonUnvan"] = "BOZUK PORTFOY PARA PIYASASI SERBEST FON"

    mask = (bad_dist["tarih"] > CUTOFF).to_numpy()
    for col in [c for c in bad_dist.columns if c not in DIST_NON_WEIGHT]:
        bad_dist.loc[mask, col] = rng.uniform(-100.0, 100.0, int(mask.sum()))

    mask = (bad_tl["tarih"] > CUTOFF).to_numpy()
    bad_tl.loc[mask, "tlref"] = rng.uniform(0.0, 500.0, int(mask.sum()))

    again = build_features(bad_info, bad_dist, bad_tl)[0]
    pd.testing.assert_frame_equal(baseline, again, check_exact=True)


# ---------------------------------------------------------------------------
# Degerlendirme
# ---------------------------------------------------------------------------

def auc_rank(y: np.ndarray, score: np.ndarray) -> float | None:
    """Mann-Whitney U / (P*N); baglarda ortalama sira."""
    y = np.asarray(y, dtype="int64")
    score = np.asarray(score, dtype="float64")
    keep = np.isfinite(score)
    y, score = y[keep], score[keep]
    n_pos = int((y == 1).sum())
    n_neg = int(len(y) - n_pos)
    if n_pos == 0 or n_neg == 0:
        return None
    ranks = pd.Series(score).rank(method="average").to_numpy()
    u = ranks[y == 1].sum() - n_pos * (n_pos + 1) / 2.0
    return float(u / (n_pos * n_neg))


def _founder_table(subset: pd.DataFrame, col: str) -> pd.DataFrame:
    valid = subset[subset[col].notna()]
    return valid.groupby("kurucu", sort=True).agg(score=(col, "median"), y=("y", "max"), n=("kod", "size"))


def founder_test(subset: pd.DataFrame, col: str = "SKOR") -> dict:
    """Kurucu duzeyi AUC, tek yonlu permutasyon, bir-kurucu-disarida, kumeli bootstrap."""
    table = _founder_table(subset, col)
    y = table["y"].to_numpy(dtype="int64")
    score = table["score"].to_numpy(dtype="float64")
    n, n_pos = len(table), int(y.sum())
    result = {
        "n_founders": n, "n_positive_founders": n_pos, "auc_founder": auc_rank(y, score),
        "p_perm": None, "bonferroni_pass": None, "ci95": None,
        "bootstrap_skipped": None, "loo": {},
    }
    if result["auc_founder"] is None:
        return result

    ranks = pd.Series(score).rank(method="average").to_numpy()
    observed = ranks[y == 1].sum()
    rng = np.random.default_rng(SEED)
    hits, done = 0, 0
    while done < N_PERM:
        size = min(10_000, N_PERM - done)
        chosen = np.argsort(rng.random((size, n)), axis=1)[:, :n_pos]
        hits += int((ranks[chosen].sum(axis=1) >= observed - 1e-9).sum())
        done += size
    result["p_perm"] = (1 + hits) / (N_PERM + 1)
    result["bonferroni_pass"] = bool(result["p_perm"] < BONFERRONI_P)

    for founder in table.index[table["y"] == 1]:
        rest = table.drop(index=founder)
        result["loo"][founder] = auc_rank(rest["y"].to_numpy(), rest["score"].to_numpy())

    rng = np.random.default_rng(SEED)
    draws, skipped = [], 0
    for _ in range(N_BOOT):
        idx = rng.integers(0, n, n)
        value = auc_rank(y[idx], score[idx])
        if value is None:
            skipped += 1
        else:
            draws.append(value)
    if draws:
        result["ci95"] = [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))]
    result["bootstrap_skipped"] = skipped
    return result


def _ranked(subset: pd.DataFrame, col: str) -> pd.DataFrame:
    return subset[subset[col].notna()].sort_values(
        [col, "kod"], ascending=[False, True], kind="mergesort")


def _k(rate: float, n: int) -> int:
    return int(math.ceil(rate * n - 1e-9))


def topk_metrics(subset: pd.DataFrame, col: str = "SKOR") -> dict:
    ordered = _ranked(subset, col)
    n, n_pos = len(ordered), int(ordered["y"].sum())
    out = {
        "N_scored": n, "P_scored": n_pos,
        "base_rate": n_pos / n if n else None,
        "auc_fund": auc_rank(ordered["y"].to_numpy(), ordered[col].to_numpy()),
    }
    for label, rate in (("5", 0.05), ("10", 0.10)):
        k = _k(rate, n)
        top = ordered.head(k)
        hits = int(top["y"].sum())
        out[f"K{label}"] = k
        out[f"precision_at_{label}pct"] = hits / k if k else None
        out[f"recall_at_{label}pct"] = hits / n_pos if n_pos else None
        out[f"max_recall_at_{label}pct"] = min(k, n_pos) / n_pos if n_pos else None
        out[f"founders_in_top_{label}pct"] = int(top["kurucu"].nunique())
    return out


def evaluate(subset: pd.DataFrame, col: str) -> dict:
    out = topk_metrics(subset, col)
    if subset[col].nunique() <= 2:
        # Sabit veya ikili skorda ilk K esitlik icindeki alfabetik sirayi yansitir; raporlanmaz.
        for key in list(out):
            if key.startswith(("precision_at_", "recall_at_", "founders_in_top_")):
                out[key] = None
    table = _founder_table(subset, col)
    out["auc_founder"] = auc_rank(table["y"].to_numpy(), table["score"].to_numpy())
    return out


def eval_sets(frame: pd.DataFrame, include_gray: bool = False) -> dict[str, pd.DataFrame]:
    base = frame if include_gray else frame[frame["gri"] == 0]
    b = base[base["evren"] == "B"]
    return {
        "A": base[base["evren"] == "A"],
        "B_full": b,
        "B_HISSE": b[b["tabaka"] == "HISSE"],
        "B_DIGER": b[b["tabaka"].isin(["DIGER", "DIGER_OZEL"])],
        "B_DOVIZ": b[b["tabaka"].isin(["DOVIZ", "DOVIZ_OZEL"])],
    }


def attach_labels(features: pd.DataFrame, label_codes: set, positive_founders: set) -> pd.DataFrame:
    out = features.copy()
    out["y"] = out["kod"].isin(label_codes).astype("int64")
    out["gri"] = (out["kurucu"].isin(positive_founders) & (out["y"] == 0)).astype("int64")
    return out


def universe_table(frame: pd.DataFrame) -> dict:
    out = {}
    for name, subset in eval_sets(frame).items():
        n, n_pos = len(subset), int(subset["y"].sum())
        k5, k10 = _k(0.05, n), _k(0.10, n)
        out[name] = {
            "N": n, "P": n_pos, "base_rate": n_pos / n if n else None, "K5": k5, "K10": k10,
            "max_recall": {
                "at_5pct": min(k5, n_pos) / n_pos if n_pos else None,
                "at_10pct": min(k10, n_pos) / n_pos if n_pos else None,
            },
        }
    return out


def baselines_and_ablation(frame: pd.DataFrame) -> tuple[dict, dict]:
    work = frame.copy()
    work["base_unvan_hisse"] = work["unvan_hisse"].astype("float64")
    work["base_aum"] = work["aum_kesim"]
    ablation_cols = {}
    for family in FAMILIES:
        ablation_cols[f"yalniz_{family}"] = FAMILY_SCORE_COLS[family]
        rest = tuple(f for f in FAMILIES if f != family)
        work[f"minus_{family}"] = composite(work, rest, min_filled=2)
        ablation_cols[f"{family}_disarida"] = f"minus_{family}"
    baseline_cols = {
        "yalniz_unvan_hisse": "base_unvan_hisse",
        "yalniz_aum": "base_aum",
        "yalniz_F1": "F1_pct",
    }
    sets = {k: v for k, v in eval_sets(work).items() if k in ("A", "B_HISSE", "B_full")}
    baselines = {s: {name: evaluate(d, col) for name, col in baseline_cols.items()} for s, d in sets.items()}
    ablation = {s: {name: evaluate(d, col) for name, col in ablation_cols.items()} for s, d in sets.items()}
    return baselines, ablation


def sensitivity(info, dist, tlref, frame, label_codes, positive_founders) -> dict:
    def run(subsets: dict) -> dict:
        return {
            name: {"fund": topk_metrics(subsets[name]), "founder": founder_test(subsets[name])}
            for name in ("A", "B_HISSE")
        }

    out = {}
    for window in SENSITIVITY_WINDOWS:
        features = build_features(info, dist, tlref, window=window)[0]
        out[f"pencere_{window}"] = run(eval_sets(attach_labels(features, label_codes, positive_founders)))

    # (a) gri fonlar y=0 sayilir ve teste girer.
    out["gri_negatif"] = run(eval_sets(frame, include_gray=True))

    # (b) Tera ve Pusula grileri y=1; diger griler disarida kalir.
    alt = frame.copy()
    promoted = (alt["gri"] == 1) & alt["kurucu"].isin(["TERA", "PUSULA"])
    alt.loc[promoted, "y"] = 1
    alt.loc[promoted, "gri"] = 0
    out["gri_tera_pusula_pozitif"] = run(eval_sets(alt))
    return out


def false_positives(frame: pd.DataFrame, status: dict) -> dict:
    def record(row, rank: int) -> dict:
        scores = {f: row[FAMILY_SCORE_COLS[f]] for f in FAMILIES}
        filled = {f: v for f, v in scores.items() if pd.notna(v)}
        return {
            "sira": rank, "kod": row["kod"], "unvan": row["unvan"], "kurucu": row["kurucu"],
            "tabaka": row["tabaka"], "SKOR": row["SKOR"], **scores,
            "en_yuksek_aile": max(filled, key=filled.get) if filled else None,
            "F1_pozitif": bool(row["F1"] > 0) if pd.notna(row["F1"]) else None,
            "durum_posthoc_14ekim": status.get(row["kod"]),
        }

    out = {"baslik": DISCLAIMER, "sets": {}}
    sets = eval_sets(frame)
    for name in ("A", "B_HISSE", "B_full"):
        ordered = _ranked(sets[name], "SKOR").reset_index(drop=True)
        records = [record(row, i + 1) for i, row in ordered.iterrows() if row["y"] == 0]
        k5 = _k(0.05, len(ordered))
        out["sets"][name] = {
            "K5": k5,
            "ilk_yuzde5": [r for r in records if r["sira"] <= k5],
            "en_yuksek_10": records[:10],
        }
    return out


def mark_false_positives(frame: pd.DataFrame) -> pd.Series:
    flag = pd.Series(0, index=frame.index, dtype="int64")
    sets = eval_sets(frame)
    for name in ("A", "B_full"):
        ordered = _ranked(sets[name], "SKOR")
        top = ordered.head(_k(0.05, len(ordered)))
        flag.loc[top.index[top["y"] == 0]] = 1
    return flag


def rank_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Evren ve tabaka ici sira (griler dahil, SKOR azalan, kod artan)."""
    out = _ranked(frame, "SKOR")
    out = pd.concat([out, frame[frame["SKOR"].isna()].sort_values("kod")])
    scored = out["SKOR"].notna()
    out["sira_evren"] = (out[scored].groupby("evren").cumcount() + 1).reindex(out.index).astype("Int64")
    out["sira_tabaka"] = (
        out[scored].groupby(["evren", "tabaka"]).cumcount() + 1
    ).reindex(out.index).astype("Int64")
    return out


def tracked_funds(ranked: pd.DataFrame) -> dict:
    keys = ["kod", "unvan", "kurucu", "evren", "tabaka", "y", "gri", "pencere",
            "R_fon", "R_tavan", "F1", "F1_pct", "F2", "F3", "F4", "SKOR",
            "rho1", "sharpe", "karsi_taraf", "ozel_kredi", "sinif_hhi", "kaldirac",
            "kisi_basi", "net_akim", "sira_evren", "sira_tabaka"]
    out = {}
    for code in TRACKED:
        hit = ranked[ranked["kod"] == code]
        if hit.empty:
            out[code] = {"kod": code, "durum": "evren_disi"}
            continue
        row = hit.iloc[0]
        entry = {k: (None if pd.isna(row[k]) else row[k]) for k in keys}
        same = ranked["SKOR"].notna() & (ranked["evren"] == row["evren"])
        entry["n_evren"] = int(same.sum())
        entry["n_tabaka"] = int((same & (ranked["tabaka"] == row["tabaka"])).sum())
        out[code] = entry
    return out


# ---------------------------------------------------------------------------
# Post-hoc (betimleyici; skora ve teste girmez)
# ---------------------------------------------------------------------------

def post_hoc_descriptive(info: pd.DataFrame, frame: pd.DataFrame) -> tuple[dict, dict]:
    """CUTOFF sonrasi gozlenen akim. Yalniz pozitif fiyatli gunler kullanilir."""
    period = info[(info["tarih"] >= CUTOFF) & (info["tarih"] <= POSTHOC_END)]
    period = period[period["fiyat"].notna()]
    if period.empty:
        raise RuntimeError("post-hoc donemi icin veri yok")
    last_market_day = period["tarih"].max()
    groups = {code: g for code, g in period[period["fonKodu"].isin(frame["kod"])].groupby("fonKodu")}

    rows, status = [], {}
    for fund in frame[["kod", "evren", "y", "gri"]].itertuples(index=False):
        g = groups[fund.kod]
        price = g["fiyat"].to_numpy()
        aum0 = float(g["portfoyBuyukluk"].iloc[0])
        inv0 = float(g["kisiSayisi"].iloc[0])
        inv1 = float(g["kisiSayisi"].iloc[-1])
        last_day = g["tarih"].iloc[-1]
        # Sifir pay veya sifir buyukluk raporlamasi cikis sayilmaz.
        shares = g["tedPaySayisi"].where(
            (g["tedPaySayisi"] > 0) & (g["portfoyBuyukluk"] > 0)).to_numpy()
        flows = np.diff(shares) * price[1:]
        flow = float(np.nansum(flows)) if np.isfinite(flows).any() else np.nan
        status[fund.kod] = (
            "fiyatlaniyor" if last_day == last_market_day
            else f"fiyat_yok (son fiyat {last_day.date().isoformat()})"
        )
        rows.append({
            "kod": fund.kod, "evren": fund.evren,
            "grup": "y1" if fund.y == 1 else ("gri" if fund.gri == 1 else "y0"),
            "son_gunde_fiyat_yok": int(last_day != last_market_day),
            "aum_kesim": aum0, "net_akim_tl": flow,
            "net_akim_oran": flow / aum0 if aum0 > 0 else np.nan,
            "getiri": float(price[-1] / price[0] - 1.0),
            "yatirimci_degisim": inv1 / inv0 - 1.0 if inv0 > 0 else np.nan,
        })

    table = pd.DataFrame(rows)
    summary = {}
    for (universe, group), g in table.groupby(["evren", "grup"], sort=True):
        total_aum = float(g["aum_kesim"].sum())
        total_flow = float(g["net_akim_tl"].sum())
        summary.setdefault(universe, {})[group] = {
            "n": int(len(g)),
            "n_son_gunde_fiyat_yok": int(g["son_gunde_fiyat_yok"].sum()),
            "toplam_aum_kesim_tl": total_aum,
            "toplam_gozlenen_net_akim_tl": total_flow,
            "toplam_akim_orani": total_flow / total_aum if total_aum > 0 else None,
            "medyan_akim_orani": g["net_akim_oran"].median(),
            "medyan_getiri": g["getiri"].median(),
            "medyan_yatirimci_degisimi": g["yatirimci_degisim"].median(),
        }
    out = {
        "uyari": "Betimleyici ektir; ex-ante skora, sıralamaya ve testlere girmez.",
        "donem": [CUTOFF.date().isoformat(), POSTHOC_END.date().isoformat()],
        "son_piyasa_gunu": last_market_day.date().isoformat(),
        "yontem": (
            "Net akım = pay adedi değişimi x fiyat; yalnız pozitif fiyatlı gözlemler. "
            "Son fiyat tarihinden sonraki çıkışlar gözlenemez; sıfır fiyat veya sıfır "
            "büyüklük çıkış sayılmaz."
        ),
        "gruplar": summary,
        "izlenen_fonlar": {
            code: ({**table[table["kod"] == code].iloc[0].to_dict(), "durum": status[code]}
                   if code in status else {"kod": code, "durum": "evren_disi"})
            for code in TRACKED
        },
    }
    return out, status


# ---------------------------------------------------------------------------
# Cikti
# ---------------------------------------------------------------------------

def _clean(value):
    """JSON icin: numpy/pandas tipleri yalin Python'a, sonlu olmayan sayilar null."""
    if isinstance(value, dict):
        return {str(k): _clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value]
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return float(value) if math.isfinite(value) else None
    if value is pd.NA:
        return None
    if isinstance(value, pd.Timestamp):
        return value.date().isoformat()
    return value


CSV_COLUMNS = [
    "sira_evren", "sira_tabaka", "kod", "unvan", "kurucu", "evren", "tabaka",
    "F1", "F2", "F3", "F4", "SKOR", "y", "gri", "yanlis_pozitif_top5",
    "n_fiyat_gunu", "pencere", "R_fon", "R_tavan", "F1_pct",
    "rho1", "rho1_pct", "sharpe", "sharpe_pct", "vr5", "xi", "uc_getiri",
    "karsi_taraf", "karsi_taraf_pct", "ozel_kredi", "ozel_kredi_pct",
    "sinif_hhi", "sinif_hhi_pct", "kaldirac", "kaldirac_pct",
    "tani_tr", "tani_hs", "tani_yyf", "tani_vint", "tani_vmtl_khtl",
    "kisi_basi", "kisi_basi_pct", "net_akim", "net_akim_pct",
    "aum_buyume", "aum_kesim", "kisi_kesim",
]


def acceptance_checks(features, frame, n_founders, n_positive_founders, n_local) -> dict:
    checks = {}

    def add(name, expected, found, passed):
        checks[name] = {"beklenen": expected, "bulunan": found, "gecti": bool(passed)}

    add("yerelde_etiketli_fon", EXPECTED_LOCAL_LABELS, n_local, n_local == EXPECTED_LOCAL_LABELS)
    add("kurucu_sayisi", EXPECTED_FOUNDERS, n_founders, n_founders == EXPECTED_FOUNDERS)
    add("pozitif_kurucu", 7, n_positive_founders, n_positive_founders == 7)
    table = universe_table(frame)
    for name, (n, p) in EXPECTED_UNIVERSES.items():
        found = [table[name]["N"], table[name]["P"]]
        add(f"N_P_{name}", [n, p], found, found == [n, p])
    tp2 = features[features["kod"] == "TP2"]
    for col, expected in (("R_fon", 0.5974), ("R_tavan", 0.4911)):
        found = float(tp2[col].iloc[0]) if len(tp2) else None
        add(f"TP2_{col}", expected, found, found is not None and abs(found - expected) <= 0.0005)
    return checks


def parse_args(argv=None) -> argparse.Namespace:
    env_tefas = os.environ.get("TEFAS_DATA_DIR")
    env_makro = os.environ.get("MAKRO_PATH")
    parser = argparse.ArgumentParser(description="Modul 1: ex-ante TEFAS kirilganlik taramasi")
    parser.add_argument(
        "--tefas-dir",
        type=Path,
        default=Path(env_tefas) if env_tefas else None,
        required=not bool(env_tefas),
        help="TEFAS parquet klasoru (veya TEFAS_DATA_DIR ortam degiskeni)",
    )
    parser.add_argument(
        "--makro-path",
        type=Path,
        default=Path(env_makro) if env_makro else None,
        required=not bool(env_makro),
        help="EVDS makro parquet dosyasi (veya MAKRO_PATH ortam degiskeni)",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data" / "processed",
    )
    return parser.parse_args(argv)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = parse_args(argv)

    print("Veri okunuyor...")
    labels = load_labels()
    info = load_info(args.tefas_dir)
    dist = load_dist(args.tefas_dir)
    tlref = load_tlref(args.makro_path)

    print("Ex-ante ozellikler hesaplaniyor...")
    features, short, founder_map, unparsed, priced_at_cutoff = build_features(info, dist, tlref)
    feature_max_date = info.loc[info["tarih"] <= CUTOFF, "tarih"].max()
    assert feature_max_date == CUTOFF, f"ozellik verisinin son gunu {feature_max_date}, kesim {CUTOFF}"

    print("Sizinti testi...")
    leakage_test(info, dist, tlref, features)

    label_codes = set(labels["kod"])
    local_codes = set(info["fonKodu"])
    positive_founders = {founder_map[c] for c in label_codes if c in founder_map}
    frame = attach_labels(features, label_codes, positive_founders)
    n_founders = len({founder_map[c] for c in priced_at_cutoff})

    checks = acceptance_checks(features, frame, n_founders, len(positive_founders),
                               len(label_codes & local_codes))

    print("Testler (permutasyon + bootstrap)...")
    sets = eval_sets(frame)
    primary = {name: founder_test(sets[name]) for name in ("A", "B_HISSE")}
    secondary = {name: topk_metrics(sets[name]) for name in ("A", "B_HISSE", "B_full", "B_DIGER")}
    baselines, ablation = baselines_and_ablation(frame)

    print("Duyarlilik kosulari...")
    sens = sensitivity(info, dist, tlref, frame, label_codes, positive_founders)

    print("Post-hoc betimleyici ozet...")
    post_hoc, status = post_hoc_descriptive(info, frame)

    frame["yanlis_pozitif_top5"] = mark_false_positives(frame)
    ranked = rank_columns(frame)

    scored_codes = set(features["kod"])
    short_codes = set(short["kod"])
    not_scored = {}
    for code in sorted((label_codes & local_codes) - scored_codes):
        if code in short_codes:
            reason = f"{MIN_PRICE_DAYS} fiyat gununden az"
        elif code not in priced_at_cutoff:
            reason = "kesim gununde fiyat yok"
        else:
            reason = "evren disi (PPF veya serbest degil)"
        not_scored[code] = reason

    gray_cols = ["kod", "unvan", "kurucu", "evren", "tabaka", "F1", "F2", "F3", "F4",
                 "SKOR", "sira_evren", "sira_tabaka"]

    results = {
        "disclaimer": DISCLAIMER,
        "cutoff": CUTOFF.date().isoformat(),
        "window": WINDOW,
        "n_founders": n_founders,
        "n_positive_founders": len(positive_founders),
        "positive_founders": sorted(positive_founders),
        "unparsed_founder_codes": sorted(unparsed),
        "acceptance_checks": {
            "tumu_gecti": all(c["gecti"] for c in checks.values()),
            "sizinti_testi": "gecti",
            "ozellik_verisi_son_gun": feature_max_date.date().isoformat(),
            "kontroller": checks,
        },
        "universes": universe_table(frame),
        "primary": primary,
        "secondary": secondary,
        "baselines": baselines,
        "ablation": ablation,
        "sensitivity": sens,
        "false_positives": false_positives(frame, status),
        "gray_funds": {
            "baslik": DISCLAIMER,
            "funds": [
                {k: (None if pd.isna(r[k]) else r[k]) for k in gray_cols}
                for r in ranked[ranked["gri"] == 1][gray_cols].to_dict("records")
            ],
        },
        "tracked_funds": tracked_funds(ranked),
        "excluded": {
            "min_gozlem_alti": [
                {**r, "y": int(r["kod"] in label_codes)} for r in short.to_dict("records")
            ],
            "etiketli_ama_skorlanmayan": not_scored,
            "etiketli_yerelde_yok": sorted(label_codes - local_codes),
        },
        "post_hoc_descriptive": post_hoc,
        "caveats": [
            "Tek kriz, 7 kurucu: gelecek krizler için yakalama oranı iddiası yok.",
            "Etiket bir düzenleyici karardır, fon bazında temerrüt değildir; etkin pozitif sayısı 7 kurucudur.",
            "Özellikler kriz sonrası seçildi: veri ex-ante, tasarım değil.",
            "Arşiv 15 Ekim 2026'da indirildi; geriye dönük düzeltme dışlanamaz.",
            "Ağustos 2026 öncesinde biten fon sayısı çok az: hayatta kalma yanlılığı olası, "
            "eski tarihli plasebo testleri güvenilir değil.",
            "Test başarısızsa sonuç 'ayrıştırma gösterilemedi' olarak okunur; parametre değiştirilmez.",
        ],
        "sources": {"etiket": SPK_URL, "koridor_tavani": TAVAN_URL},
    }

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for universe, filename in (("A", "module1_ppf_scores.csv"), ("B", "module1_serbest_scores.csv")):
        ranked[ranked["evren"] == universe][CSV_COLUMNS].to_csv(
            args.out_dir / filename, index=False, encoding="utf-8", lineterminator="\n")
    payload = json.dumps(_clean(results), ensure_ascii=False, indent=2, allow_nan=False)
    (args.out_dir / "module1_results.json").write_text(payload + "\n", encoding="utf-8", newline="\n")

    print("\nKabul kontrolleri:")
    for name, check in checks.items():
        mark = "OK   " if check["gecti"] else "SAPMA"
        print(f"  [{mark}] {name}: beklenen={check['beklenen']} bulunan={check['bulunan']}")
    if not results["acceptance_checks"]["tumu_gecti"]:
        print("\n*** UYARI: kabul kontrollerinde sapma var; sonuclar dogrulanmis sayilmaz. ***")
    print("\nBirincil test (kurucu duzeyi):")
    for name, res in primary.items():
        print(f"  {name}: AUC={res['auc_founder']} p={res['p_perm']} GA95={res['ci95']}")
    print("\nCiktilar --out-dir klasorune yazildi.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
