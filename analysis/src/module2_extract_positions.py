"""Modül 2, adım 1: KAP aylık portföy raporu PDF'lerinden türetilmiş tablolar.

PDF'ler depoya girmez. Girdi klasöründeki adlar: <FON>_<YYYY.AA>.pdf (ör. TLY_2026.07.pdf).
Çıktı: module2_positions.csv, module2_repo_collateral.csv, module2_balance.csv
"""
from __future__ import annotations

import argparse
import logging
import re
from collections import defaultdict
from pathlib import Path

import pandas as pd
import pypdf

logging.getLogger("pypdf").setLevel(logging.CRITICAL)
SAYI = r"-?\d[\d.]*,\d+"
AY_SONU = {"2026.06": "2026-06-30", "2026.07": "2026-07-31", "2026.08": "2026-08-31"}


def sayi(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def satirlar(pdf: Path) -> list[str]:
    metin = "\n".join(p.extract_text(extraction_mode="layout") or "" for p in pypdf.PdfReader(pdf).pages)
    return [re.sub(r" {3,}", " | ", s.strip()) for s in metin.split("\n")]


def oku(pdf: Path):
    fon, ay = pdf.stem.split("_")
    tarih = AY_SONU[ay]
    L = satirlar(pdf)
    bolum, poz, tem, toplam = "", defaultdict(lambda: [0.0, 0.0, 0.0]), defaultdict(lambda: [0.0, 0.0, 0.0]), {}
    bilanco = {}
    basliklar = {"HİSSE SENETLERİ": "hisse", "BORÇLANMA SENETLERİ": "borclanma", "T.REPO": "ters_repo",
                 "MEVDUAT": "mevduat", "KİRA SERTİFİKALARI": "kira", "REPO": "repo", "DİĞER": "diger"}
    for s in L:
        if s in basliklar:
            bolum = basliklar[s]
            continue
        if s.upper().startswith(("VIOP", "VİOP", "IV-FON", "VADELİ")):
            bolum = ""
        if s.startswith("GRUP TOPLAMI") and bolum:
            # Bölüm toplamı, alt toplamların mutlak değerce en büyüğüdür; başlığı tanınmayan
            # sonraki bölümün toplamı onu ezemez. Art arda iki eşit satır bölümü kapatır.
            v = re.findall(SAYI, s)
            if len(v) >= 2:
                yeni = sayi(v[1])
                if abs(yeni) >= abs(toplam.get(bolum, 0.0)):
                    toplam[bolum] = yeni
        for ad, desen in (("portfoy_degeri", r"^A-\)FON PORTFÖY"), ("hazir_deger", r"^B-\)HAZIR"),
                          ("alacak", r"^C-\)ALACAK"), ("borc", r"^E-\)BORÇ"), ("fon_toplam_degeri", r"^FON TOPLAM DEĞERİ \|")):
            if re.search(desen, s):
                bilanco[ad] = sayi(re.findall(SAYI, s)[0])
        m = re.match(r"^([A-Z0-9]{4,6}) \| TL \|", s)
        if not m:
            continue
        v = [sayi(x) for x in re.findall(rf"(?<![\d/]){SAYI}(?!\d)", s)]
        if bolum == "hisse" and len(v) >= 6:
            poz[m[1]][0] += v[0]; poz[m[1]][1] += v[3]; poz[m[1]][2] = v[2]
        elif bolum == "ters_repo" and len(v) >= 6:
            # v: faiz, vade tutarı, faiz, teminat adedi, tutar, faiz, değer, oranlar
            tem[m[1]][0] += v[6]; tem[m[1]][1] += v[3]; tem[m[1]][2] += v[0] * v[6]
    p = pd.DataFrame([dict(fon=fon, tarih=tarih, kod=k, adet=a, fiyat=f, deger=d) for k, (a, d, f) in poz.items()])
    t = pd.DataFrame([dict(fon=fon, tarih=tarih, kod=k, repo_tutari=a, teminat_adet=b, ort_faiz=c / a)
                      for k, (a, b, c) in tem.items()])
    b = dict(fon=fon, tarih=tarih, **bilanco, **{f"b_{k}": v for k, v in toplam.items()})
    fark = abs(p.deger.sum() - toplam["hisse"]) / toplam["hisse"] if len(p) and "hisse" in toplam else None
    b["hisse_mutabakat_farki"] = fark
    b["pdf_olusturma"] = str(pypdf.PdfReader(pdf).metadata.get("/CreationDate"))
    b["pdf_duzenleme"] = str(pypdf.PdfReader(pdf).metadata.get("/ModDate"))
    return p, t, b


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf-dir", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).parents[1] / "data/processed")
    a = ap.parse_args()
    P, T, B = zip(*[oku(f) for f in sorted(a.pdf_dir.glob("*_20*.pdf"))])
    poz = pd.concat([x for x in P if len(x)]).sort_values(["fon", "tarih", "deger"], ascending=[True, True, False])
    tem = pd.concat([x for x in T if len(x)]).sort_values(["fon", "tarih", "repo_tutari"], ascending=[True, True, False])
    bil = pd.DataFrame(B)
    poz.to_csv(a.out_dir / "module2_positions.csv", index=False)
    tem.to_csv(a.out_dir / "module2_repo_collateral.csv", index=False)
    bil.to_csv(a.out_dir / "module2_balance.csv", index=False)
    print(bil.T.to_string()); print(tem.to_string())


if __name__ == "__main__":
    main()
