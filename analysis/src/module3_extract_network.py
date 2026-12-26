"""Modül 3, adım 1: KAP portföy raporlarından ağ tabloları (hisse, fon payı, repo, BPP, vadeli).

PDF'ler depoya girmez. Girdi klasöründeki adlar: <FON>_<YYYY.AA>.pdf (ör. TLY_2026.07.pdf).
Mutabakat dört kademedir; tutmayan rapor atılmaz, `mutabik = False` ile işaretlenir:
  1. satır     adet x fiyat = değer (hisse, fon payı, vadeli)
  2. bölüm     satır toplamı = bölümün GRUP TOPLAMI
  3. portföy   bölüm toplamları (+ türev) = FON PORTFÖY DEĞERİ
  4. bilanço   A + B + C + D + E = FON TOPLAM DEĞERİ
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
AY_SONU = {"2026.07": "2026-07-31", "2026.08": "2026-08-31"}
SAYI = re.compile(r"(?<![\d.,])-?\d[\d.]*,(?:\d{6}|\d{2})")   # bitişik basılmış sayıları da ayırır
SAYI_BITISIK = re.compile(r"-?\d{1,3}(?:\.\d{3})*,(?:\d{6}|\d{2})")
BOLUM = {"HİSSE SENETLERİ": "hisse", "BORÇLANMA SENETLERİ": "borclanma", "T.REPO": "ters_repo", "REPO": "repo",
         "TPP": "para_piyasasi", "TPP BORÇLANMA": "para_piyasasi", "MEVDUAT": "mevduat", "KATILIM HESABI": "katilim",
         "KİRA SERTİFİKALARI": "kira", "DİĞER": "diger", "VIOP Nakit Teminatı": "viop_teminat", "TÜREV": "turev",
         "TÜREV İŞLEMLER": "turev", "Taahhüt Sözleşmesi Satış": "taahhut", "AÇIĞA SATIŞ": "aciga_satis",
         "ÖDÜNÇ ALMA": "odunc"}
TOL = 1e-6


def sayi(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def sayilar(s: str) -> list[float]:
    return [sayi(x) for x in SAYI_BITISIK.findall(re.sub(r"\d{2}/\d{2}/\d{2}", " ", s))]


def metin(pdf: Path) -> list[str]:
    """Metin <pdf-klasörü>/txt altında önbelleklenir; PDF değiştiyse yeniden çıkarılır. Tek süreç."""
    o = pdf.parent / "txt" / f"{pdf.stem}.txt"
    if not o.exists() or o.stat().st_mtime < pdf.stat().st_mtime:
        o.parent.mkdir(exist_ok=True)
        o.write_text("\n".join(p.extract_text(extraction_mode="layout") or "" for p in pypdf.PdfReader(pdf).pages), encoding="utf8")
    return o.read_text(encoding="utf8").split("\n")


def uclu(v: list[float], carpan: float = 1.0) -> tuple[float, float, float] | None:
    """adet x fiyat x çarpan = değer koşulunu sağlayan (adet, fiyat, değer)."""
    for i in range(1, len(v) - 1):
        if v[0] and v[i] and abs(v[0] * v[i] * carpan - v[i + 1]) <= 0.02 + 0.006 * abs(v[i]) * carpan + 1e-5 * abs(v[i + 1]):
            return v[0], v[i], v[i + 1]
    return None


def ham_sayi(s: str) -> float | None:
    """Atlas tablosunda sayılar hem 1.234,56 hem 1234,56 hem 1234 biçiminde basılıdır."""
    s = s.strip().rstrip("%")
    return sayi(s) if re.fullmatch(r"-?\d[\d.]*(,\d+)?(E-?\d+)?", s) else None


def oku_atlas(ek: dict, L: list[str]) -> tuple[list, list, list, list, dict]:
    ad = {"HİSSE SENETLERİ": "hisse", "KATILMA BELGELERİ": "diger", "REPO / TERS REPO": "ters_repo", "PARA PİYASASI": "para_piyasasi",
          "MEVDUAT": "mevduat", "KATILMA HESAPLARI": "katilim", "KİRA SERTİFİKALARI": "kira", "VİOP İŞLEMLERİ": "turev", "VİOP NAKİT TEMİNAT İŞLEMLERİ": "viop_teminat"}
    hisse, pay, borc, okunamayan = [], [], [], []
    top, satir_top, bil = defaultdict(float), defaultdict(float), {}
    bolum = None
    for ham in L:
        s = ham.strip()
        if s.startswith("5- AY"):
            break
        if m := re.match(r"^[A-Z]\) (.+)$", s):
            bolum = ad.get(m[1].strip(), "borclanma")
            continue
        for k, d in (("a", "A. FON PORTFÖY DEĞ"), ("hazir_deger", "B. HAZIR"), ("alacak", "C. ALACAK"), ("diger_varlik", "D. DİĞER VAR"),
                     ("borc", "E. BORÇ"), ("fon_toplam_degeri", "FON TOPLAM DEĞERİ ")):
            if s.startswith(d) and sayilar(s):
                bil[k] = abs(sayilar(s)[0]) * (-1 if k == "borc" else 1)
                bolum = None
        if not bolum:
            continue
        h = [x.strip() for x in re.split(r"\s{2,}", s)]
        if h[0] == "TOPLAM:":
            top[bolum] += ham_sayi(h[2])
            continue
        v = [x for x in map(ham_sayi, h[1:]) if x is not None]
        if len(v) < 2 or bolum not in ("hisse", "diger", "ters_repo", "para_piyasasi"):
            continue
        satir_top[bolum] += v[1]
        if bolum == "hisse":
            hisse.append(dict(**ek, bolum="hisse", kod=h[0], etiket="", adet=v[0], fiyat=round(v[1] / v[0], 6), deger=v[1]))
        elif bolum == "diger":
            pay.append(dict(**ek, ihrac=h[0], doviz="TL", adet=v[0], fiyat=round(v[1] / v[0], 6), deger=v[1]))
        else:
            k = re.match(r"^(?:TERS )?REPO - (\S+)", h[0])
            borc.append(dict(**ek, bolum=bolum, kod=k[1] if k else "TPP", faiz=None, teminat_adet=None, deger=v[1]))
    bil["portfoy_degeri"] = bil.get("a")
    b = dict(**ek, **bil, **{f"b_{k}": x for k, x in top.items()}, okunamayan_satir=0)
    b["fark_bolum"] = max((abs(satir_top[k] - top[k]) / max(abs(top[k]), 1.0) for k in top
                           if k in ("hisse", "diger", "ters_repo", "para_piyasasi")), default=0.0)
    b["fark_portfoy"] = abs(sum(x for k, x in top.items() if k != "turev") / bil["a"] - 1)
    b["fark_bilanco"] = abs(sum(bil[k] for k in ("a", "hazir_deger", "alacak", "diger_varlik", "borc")) / bil["fon_toplam_degeri"] - 1)
    b["mutabik"] = bool(max(b["fark_bolum"], b["fark_portfoy"], b["fark_bilanco"]) < TOL)
    b["_satirlar"] = []
    return hisse, pay, borc, [], b


def oku(pdf: Path) -> tuple[list, list, list, list, dict]:
    fon, ay = pdf.stem.split("_")[:2]
    ek = dict(fon=fon, tarih=AY_SONU[ay])
    hisse, pay, borc, vadeli, okunamayan = [], [], [], [], []
    top, satir_top = defaultdict(float), defaultdict(float)
    bil: dict = {}
    disarida = 0.0
    bolum, acik, basladi, yon = None, False, False, ""
    L = metin(pdf)
    if any("KURUCUNUN ÜNVANI" in x and "ATLAS PORTFÖY" in x for x in L):
        if any(re.search(r"FON (TOPLAM|PORTFÖY) DEĞERİ .*\d\.\d{2}\b", x) for x in L):      # bazı raporlar 1,234.56 biçiminde basılı
            L = [re.sub(r"(?<=\d)[.,](?=\d)", lambda m: "," if m[0] == "." else ".", x) for x in L]
        return oku_atlas(ek, L)
    for ham in L:
        s = ham.strip()
        if s.startswith("III-FON PORT"):
            basladi = True
            continue
        for ad, d in (("portfoy_degeri", "FON PORTFÖY DEĞERİ"), ("a", "A-)FON PORTFÖY"), ("hazir_deger", "B-)HAZIR"),
                      ("alacak", "C-)ALACAK"), ("diger_varlik", "D-)DİĞER VAR"), ("borc", "E-)BORÇ"),
                      ("fon_toplam_degeri", "FON TOPLAM DEĞERİ")):
            if s.startswith(d) and sayilar(s) and ad not in bil:
                bil[ad] = sayilar(s)[0]
        if "portfoy_degeri" in bil or not basladi:
            continue
        if not acik and ham[:1].strip() and s in BOLUM:
            bolum, acik, yon = BOLUM[s], True, ""
            continue
        if ham.startswith("GRUP TOPLAMI"):
            v = sayilar(s)
            if bolum and len(v) >= 2:
                # Borsada işlem gören vadelinin portföy payı 0 yazılır; forward ve vaad değeri portföye girer.
                top["sozlesme" if bolum == "turev" and v[-1] else bolum] += v[1]
                if bolum == "diger" and v[-2] == 0 and v[-1]:   # hazır değerler içinde sayılan döviz
                    disarida += v[1]
            acik = False
            continue
        if s.startswith("GRUP TOPLAMI") or not bolum:
            continue
        if s in ("Uzun", "Kısa"):
            yon = s
        v = sayilar(s)
        if len(v) < 3:
            continue
        if bolum in ("hisse", "aciga_satis", "odunc") and (m := re.match(r"^(?:Tem\.Ver\. )?([A-Z0-9]{3,6})\b(.*?)\sTL\s", s)):
            if v[0] == 0 and abs(v[-4]) < 1:     # 0,00 adet basılmış kesirli kalıntı
                satir_top[bolum] += v[-4]
            elif u := uclu(v):
                hisse.append(dict(**ek, bolum=bolum, kod=m[1], etiket="Repo Tem." if s.startswith("Tem.Ver.") else m[2].strip(" _"), adet=u[0], fiyat=u[1], deger=u[2])); satir_top[bolum] += u[2]
            else:
                okunamayan.append(s)
        elif bolum in ("hisse", "aciga_satis", "odunc") and len(v) >= 6:
            okunamayan.append(s)                 # sessizce düşen satır olmasın
        elif bolum == "turev":
            m = re.match(r"^([FO]_\S+)", s)
            if m and (u := uclu(v, 100.0) or uclu(v, 1000.0) or uclu(v, 10.0) or uclu(v, 1.0)):
                vadeli.append(dict(**ek, sozlesme=m[1], yon=yon, adet=u[0], fiyat=u[1], deger=u[2]))
                satir_top[bolum] += u[2]
            elif m and " USD " in s:             # döviz sözleşmesi: değer rapordan, çarpan ve kur denetlenmez
                vadeli.append(dict(**ek, sozlesme=m[1], yon=yon, adet=v[0], fiyat=None, deger=v[-4]))
                satir_top[bolum] += v[-4]
            elif not m and (k := re.match(r"^(\S+)", s)):   # forward ve vaad
                borc.append(dict(**ek, bolum="sozlesme", kod=k[1], faiz=None, teminat_adet=None, deger=v[-4]))
                satir_top["sozlesme"] += v[-4]
            else:
                okunamayan.append(s)
        elif bolum == "diger":
            m = re.match(r"^(.*?)\s{2,}(TL|USD|EUR)\b", s) or re.match(r"^(\S+)()", s)
            if u := uclu(v):
                pay.append(dict(**ek, ihrac=m[1].strip(), doviz=m[2], adet=u[0], fiyat=u[1], deger=u[2])); satir_top[bolum] += u[2]
            else:
                okunamayan.append(s)
        elif bolum in ("ters_repo", "repo", "para_piyasasi"):
            k = re.match(r"^([A-Z0-9]{3,12})\b", s)
            if not k:
                okunamayan.append(s)
                continue
            # Satır sonu sabittir: ..., [teminat adedi], tutar, faiz, değer, %grup, %FPD, %FTD
            if len(v) < (7 if bolum != "para_piyasasi" else 6):
                okunamayan.append(s)
                continue
            borc.append(dict(**ek, bolum=bolum, kod=k[1], faiz=v[-5], teminat_adet=v[-7] if bolum != "para_piyasasi" else None, deger=v[-4]))
            satir_top[bolum] += v[-4]
    b = dict(**ek, **bil, **{f"b_{k}": x for k, x in top.items()})
    b["okunamayan_satir"] = len(okunamayan)
    ilgili = [k for k in top if k in ("hisse", "aciga_satis", "odunc", "diger", "ters_repo", "repo", "para_piyasasi", "turev", "sozlesme")]
    b["fark_bolum"] = max((abs(satir_top[k] - top[k]) / max(abs(top[k]), 1.0) for k in ilgili), default=0.0)
    if "fon_toplam_degeri" in bil and "portfoy_degeri" in bil:
        p = bil["portfoy_degeri"]
        b["fark_portfoy"] = abs(sum(x for k, x in top.items() if k != "turev") - disarida - p) / max(abs(p), 1.0)
        b["fark_bilanco"] = abs(sum(bil.get(k, 0.0) for k in ("a", "hazir_deger", "alacak", "diger_varlik", "borc"))
                                / bil["fon_toplam_degeri"] - 1)
    b["mutabik"] = bool(not okunamayan and max(b["fark_bolum"], b.get("fark_portfoy", 1), b.get("fark_bilanco", 1)) < TOL)
    b["_satirlar"] = okunamayan[:3]
    return hisse, pay, borc, vadeli, b


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf-dir", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).parents[1] / "data/processed")
    a = ap.parse_args()
    dosya = [f for f in sorted(a.pdf_dir.glob("*_2026.0[78].pdf"))]
    H, P, B, V, D = zip(*map(oku, dosya))
    d = pd.DataFrame(D)
    pd.set_option("display.width", 220, "display.max_rows", 300, "display.max_columns", 40, "display.max_colwidth", 200)
    kotu = d[~d.mutabik]
    print(f"rapor {len(d)}, mutabık {int(d.mutabik.sum())}")
    if len(kotu):
        print(kotu[["fon", "tarih", "okunamayan_satir", "fark_bolum", "fark_portfoy", "fark_bilanco", "_satirlar"]].to_string())
    top = lambda x: pd.DataFrame([r for y in x for r in y])
    h = top(H).groupby(["fon", "tarih", "bolum", "kod", "etiket", "fiyat"], as_index=False)[["adet", "deger"]].sum()
    r = top(B); r["fxd"], r["tb"] = r.faiz * r.deger, r.teminat_adet / r.deger
    g = r.groupby(["fon", "tarih", "bolum", "kod"])
    r = g[["teminat_adet", "deger", "fxd"]].sum(min_count=1).assign(medyan_teminat_adet_tl=g.tb.median()).reset_index()
    r["ort_faiz"] = r.pop("fxd") / r.deger
    for ad, t in (("equity", h), ("fund_units", top(P)), ("funding", r), ("futures", top(V)), ("balance", d.drop(columns="_satirlar"))):
        t.to_csv(a.out_dir / f"module3_{ad}.csv", index=False)


if __name__ == "__main__":
    main()
