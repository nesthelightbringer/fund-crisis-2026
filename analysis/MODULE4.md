# Modül 4: Balon ve fiyat davranışı

> Tasarım (bölüm 2–5) 25.12.2026'da, gerçek hisselerde test istatistiği hesaplanmadan kilitlendi. Kilit yereldir; dışarıdan doğrulanabilir bir
> zaman damgası yoktur. Bölüm 3'teki boyut ve güç yalnız yapay veridedir.
> "Patlayıcı fiyat davranışı" istatistiksel bir tanımdır; usulsüzlük tespiti, değerleme hükmü veya nedensellik iddiası değildir.

Soru: `DSTKF`, `OZATD`, `TEHOL` (kıyas: `TRHOL`, `PEKGY`) fiyatları 1 Eylül 2026'dan önce istatistiksel olarak patlayıcı mıydı, sinyal ne
zaman geldi ve bu davranış sıradan hisselerden ayrılıyor muydu?

**Tasarım kör değildir.** Hisseler krizden sonra seçildi ve fiyatlarının çok yükseldiği biliniyordu (`DSTKF` halka arzın ≈44 katı).
Bu büyüklükte bir yükselişte standart testin reddetmesi neredeyse kesindir (bölüm 3). Bilgi taşıyan sorular: ret, fiyat limitinden veya tek bir sabit
sürüklenmeden gelebilir mi; kontrol hisselerinden ayrışıyor mu; sinyal ne zaman geldi.

**Kısa cevap.** Kilitli kurala göre üç birincil hisseden yalnız `OZATD` "patlayıcı fiyat davranışı" ölçütünü geçti (onay günü 20.05.2026). `DSTKF`'nin yükselişi sabit bir sürüklenmeden,
`TEHOL`'unki fiyat limitinin etkisinden ayırt edilemiyor. Kontrollerde A kapısını eşleşenlerin %3–7'si, evrenin %4'ü, yeni halka arzların %16'sı; üç kapıyı (A–B–C) birlikte %3–7, %2 ve %5'i geçiyor. Hedefler kadar sık limite takılan az sayıda kontrolde bu oran
çok daha yüksek (günlerin %10'undan fazlasında limitte olan 16 hissede 5; post-hoc, bölüm 9.1). `OZATD`'nin etiketi 15 seanslık tavan zinciri çıkarılınca da korunuyor, ama Mayıs tarihi zincire bağlı ve sinyal
haftalık veride hiçbir fazda çıkmıyor (bölüm 9.3). Ay sonunda beş hissede ortak bir desen görünmüyor, ama örneklem küçük etkileri göremez.

## 1. Veri denetimi

```bash
python analysis/src/module4_data_audit.py --panel <panel.parquet> --tick <tick_gunluk.parquet>
```

Ortak pencere 12.09.2024 – 31.08.2026 (493 seans): `OZATD`'nin halka arz kilidinin açıldığı günden, 1 Eylül 2026'dan önceki son seansa.
Kaynak: `data/processed/module4_data_audit.json`.

| | DSTKF | OZATD | TEHOL | TRHOL | PEKGY |
|---|---:|---:|---:|---:|---:|
| Panelde ilk gün | 06.02.2025 | 05.09.2024 | 04.01.2000 | 04.01.2000 | 21.02.2018 |
| Test penceresinin başı | **13.02.2025** | 12.09.2024 | 12.09.2024 | 12.09.2024 | 12.09.2024 |
| Seans (T) | **385** | 493 | 493 | 493 (2 hacimsiz) | 493 |
| Takvimde boşluk | 0 | 0 | 0 | 0 | 0 |
| Halka arz kilidi (tek fiyat tavan, çıkarıldı) | 5 | 5 | – | – | – |
| Tavan günü / tek fiyattan | 30 / 0 | 23 / 11 | 52 / 4 | 69 / 18 | 41 / 11 |
| Taban günü / tek fiyattan | 31 / 9 | 8 / 0 | 39 / 11 | 23 / 4 | 20 / 3 |
| Tavan + taban payı | %16 | %6 | %18 | %19 | %12 |
| Bölünme/bedelli düzeltmesi | yok | yok | 1, tutarlı | yok | 2, tutarlı |
| `hao_pd` boş gün | 2 | 2 | 224 | 247 | 2 |
| Ay sonu sayısı | 19 | 24 | 24 | 24 | 24 |

- **`TRHOL` panelde iki koda bölünmüş:** 02.09.2025'e kadar `trhol`, sonra `TRHOL`. Birleştirildi; birleşmeden 03.09.2025'te halka arz edilmiş görünür.
  1–2 Eylül 2025 hacimsiz, 3 Eylül getirisi +%32,4 (günlük limitin dışında; nedeni belgelenmedi).
- Beş hissede bunun dışında limit aşan getiri yok; sermaye olayı günlerinin düzeltilmiş getirileri +%10,0, −%3,4 ve +%9,4.
- Evrende limit dışı 8 getiri var. `POLHO` (sermaye azaltımı düzeltilmemiş, +%319), `QNBFK` (düzeltme ayrılma gününden sonra yazılmış) ve `QNBTR`
  (−%25,7) bozuk seri şüphesiyle kontrolden çıkarıldı (kural: |getiri| > %25). `GSDDE`, `LYDYE` kaldı; `DUNYH` zaten fon payı nedeniyle dışarıda.
- `kapanis_d` temettüyü de düzeltir, XU100 fiyat endeksidir. Temettü ödeyen kontroller göreli seride küçük bir pozitif sürüklenme kazanır.
- **Açılış fiyatı:** panelde yok; yerel tick verisinde 21.04 – 29.07.2026 arası 64 seans var (günlük kapanışla uyumsuz 1 gün). Gece/gün içi ayrıştırması
  yalnız bu dönem için, betimleyici yapılır; öncesi "veri yok". `aof` açılış yerine kullanılmaz.
- Tedbir (VBTS), brüt takas ve kredili işlem yasağı günleri panelde yok: "veri yok".

## 2. Kontrol kümesi

`data/processed/module4_controls.csv`; seçimde sonraki getiri veya test sonucu kullanılmaz.

| Küme | Tanım | Boy |
|---|---|---:|
| **Eşleşen (ana)** | Her hisse için medyan piyasa değeri, medyan hacim ve getiri oynaklığında en yakın 30 hisse (standart log uzaklık). `TEHOL`, `TRHOL`, `PEKGY`: pencereden *önceki* 60 seans; `DSTKF`, `OZATD`: arz sonrası ilk 60 seans | 5 × 30, 118 tekil |
| **Evren (ana)** | Aynı pencerede seansların ≥ %98'inde bulunan ve 31.08.2026'da işlem gören hisseler | ortak: 543; `DSTKF` penceresi: 553 |
| Halka arz (ikincil) | İlk işlem günü `DSTKF`'ninkinin ±6 ayı içinde olanlar, kendi kilitleri açıldıktan sonra | 19 |
| Fonlu (duyarlılık) | Aşağıdaki 21 hisse | 21 |

- **Neden pencere başı:** Ağustos 2026 büyüklüğüyle eşleştirmek, fiyatı patlamış hisseleri kontrol diye seçerdi.
- **`DSTKF`'nin yakın eşi yoktur.** Eşlerinin medyanı 13,8 mlr TL ve %4,8 günlük oynaklık; kendisi 47,8 mlr TL ve %6,1. Bu yüzden `DSTKF`'de evren ve halka arz
  oranları eşleşen kümeyle birlikte okunur. Diğer dört hissede eş medyanı oynaklıkta %8, piyasa değerinde 1,7 kat içindedir; hacimde 2,2 kata kadar ayrılır.
- **Ana kontrolde olmayan 21 hisse** (Modül 3'te görünen fon payı veya teminat payı dolaşımın ≥ %5'i, 31.07.2026): ALKLC, ANELE, ARFYE, BIGEN, BIGTK, DITAS,
  DUNYH, EGEGY, EKSUN, IEYHO, ISKPL, KONKA, MANAS, METEN, ONCSM, PASEU, SELEC, SVGYO, TERA, UFUK, YUNSA. Eleme pencere *sonundaki* bilgiyle yapıldığı
  için D kapısı bu hisseler eklenerek de hesaplanır.
- **Kontroller "temiz" değil, "görünen fon payı düşük"tür:** okunabilen raporlar etiketli kurucuların hisse portföyünün yalnız ≈%28'idir. Gizli fon payı kontrol
  alarm oranını yükseltir ve ayrışmayı zorlaştırır. Pencerede işlemi biten hisseler kümede yoktur (sağ kalma).
- Bir kontrolün alarmı "yanlış pozitif" demek değildir; gerçekten patlayıcı olabilir. Saf yanlış alarm yalnız yapay veride ölçülür.

## 3. Yöntem ve yapay veride boyut/güç

PSY (Phillips, Shi, Yu 2015): Δy_t = a + b·y_{t−1} + c·Δy_{t−1} + e_t, bütün alt pencerelerde sağ kuyruk ADF; BSADF_t = t'de biten pencerelerin en
büyüğü, GSADF = max_t BSADF_t. Kod `src/module4_psy.py` (yalnız numpy, yeni bağımlılık yok; rastgele 50 günde doğrudan OLS ile en büyük fark 6×10⁻¹⁴).
`pyexuber` ve `lppls` kullanılmaz.

**Süreli istatistik S10** = max_t min(BSADF_{t−9..t}): BSADF'nin en az 10 seans üst üste aştığı en yüksek düzey. "En kısa dönem" kuralı sonradan
uygulanan süzgeç olmaktan çıkar, sıfır dağılımının içine girer ve kendi p değerini alır.

**Üç sıfır hipotezi:**
- **A, wild bootstrap:** sürüklenmesiz rassal yürüyüş. Artıklar kendi gününde kalır, işareti rastgele çevrilir (Harvey vd. 2016 mantığı, Rademacher); oynaklık
  deseni ve gecikme katsayısı korunur. Phillips–Shi (2020) bootstrap'ı artıkları iadeli çektiği için deseni bozar; yalnız duyarlılıktır.
- **B, limitli H0:** sürüklenmesiz GARCH(1,1)–t₅ gizli fiyat (0,05; 0,10; 0,85) ve ±%10 günlük limit; gerçekleşmeyen hareket ertesi güne taşar. Oynaklık, yapay
  serinin limit günü payı hissenin kendi payına eşit olacak şekilde ayarlanır.
- **C, sabit sürüklenme:** A ile aynı, ama yollara serinin kendi ortalama getirisi eklenir.

<!-- tablo -->
**Boyut** (gerçekte patlama yok, nominal %5; T = 385, günlük oynaklık %4,5, 1.000 yapay seri, haftalıkta 4.000):

| Yapay veri | GSADF günlük | S10 günlük (A) | S10, Phillips–Shi 2020 | S10, katı H0 (C) | Haftalık, gecikme 0 |
|---|---:|---:|---:|---:|---:|
| Normal, sabit oynaklık | %5 | %5 | %3 | %2 | %5 |
| GARCH, kalın kuyruk | %5 | %6 | %7 | %4 | %5 |
| Oynaklık son üçte birde iki katı | %5 | %5 | %12 | %4 | %6 |
| GARCH + %10 limit | %9 | %7 | %10 | %5 | %7 |
| Oynaklık kayması + %10 limit | %11 | %12 | %14 | %8 | %8 |
| GARCH + limit + günde %0,1 sürüklenme | %8 | %7 | %12 | %6 | %7 |
| GARCH + limit, T = 501 | %8 | %7 | – | %6 | – |
| Oynaklık kayması + limit, T = 501 | %12 | %10 | – | %6 | – |

**Güç** (GARCH + limit; "hızlanan": log fiyat da üstel büyür, "sabit hız": log fiyat doğrusal artar; sonra plato):

| Yükseliş | S10 günlük (A) | Haftalık, gecikme 0 | S10, katı H0 (C) | Sinyal gecikmesi, seans (medyan, çeyrekler) |
|---|---:|---:|---:|---:|
| Hızlanan, ×2, 60 seans | %33 | %28 | %25 | 51 (46–54) |
| Hızlanan, ×4, 60 seans | %88 | %75 | %80 | 46 (41–50) |
| Hızlanan, ×4, 120 seans | %76 | %62 | %55 | 99 (86–108) |
| Hızlanan, ×10, 120 seans | %98 | %96 | %95 | 88 (78–98) |
| Hızlanan, ×10, 240 seans | %92 | %87 | %70 | 196 (171–214) |
| Hızlanan, ×40, 240 seans | %100 | %99 | %98 | 162 (134–181) |
| Sabit hız, ×2, 60 seans | %22 | %17 | %15 | 42 (27–51) |
| Sabit hız, ×4, 60 seans | %77 | %66 | %59 | 28 (17–41) |
| Sabit hız, ×4, 120 seans | %50 | %37 | %29 | 66 (40–94) |
| Sabit hız, ×10, 120 seans | %91 | %86 | %60 | 43 (26–70) |
| Sabit hız, ×10, 240 seans | %66 | %53 | %29 | 112 (68–165) |
| Sabit hız, ×40, 240 seans | %92 | %93 | %58 | 76 (45–119) |
| Bütün örneklemde günde %0,5 sabit | %22 | %17 | %7 | – |
| Bütün örneklemde günde %1 sabit | %62 | %45 | %6 | – |
<!-- /tablo -->

Bu iki tabloda limit günü payı GARCH serilerinde yalnız ≈%5'tür (oynaklık kaymasında ≈%12); gerçek hisselerde %6–19'dur. Tablolar "warp-speed" yöntemle (seri başına tek bootstrap yolu) üretildi.
Gerçekçi limit payında ve seri başına ayrı bootstrap'la sınama:

| Yapay veri (T = 385, limit günü payı %14–16) | A | B | C |
|---|---:|---:|---:|
| *Yanlış alarm:* GARCH, sürüklenme yok | %11 | %5 | %8 |
| *Yanlış alarm:* oynaklık kayması | %12 | %6 | %8 |
| *Yanlış alarm:* normal dağılım | – | %1 | – |
| Günde %1 sabit sürüklenme | %37 | %20 | %9 |
| Hızlanan, ×4, 120 seans | %44 | – | %32 |
| Hızlanan, ×10, 120 seans | – | %70 | – |
| Hızlanan, ×10, 240 seans | %64 | %41 | %48 |
| Hızlanan, ×40, 240 seans | – | %87 | – |
| Sabit hız, ×10, 240 seans | %40 | %22 | %17 |
| Sabit hız, ×40, 240 seans | – | %48 | – |

A ve C: 300 seri, B = 99 (`module4_size_power_seri.json`); B: 500 seri (`module4_limit_gate.json`). "–": bu yöntemle koşulmadı. Yanlış alarmın simülasyon hatası ±2–4 puan.

- **Fiyat limiti yanlış alarmı yükseltir.** Limit payı gerçekçi olduğunda A %5 yerine ≈%11–12, C %8 yanlış alarm verir. B kapısı bunu %1–6'ya indirir; B bu yüzden zorunludur.
- **Güç gerçekçi oynaklıkta ilk tablodan düşüktür.** 240 seansta ×10 artan bir seride B yalnız %41 (hızlanan) ve %22 (sabit hız) reddeder; ×40'ta %87 ve %48.
  Kapıların birlikte geçilme olasılığı en düşük tekil orandan yüksek olamaz. Yani **`DSTKF` ölçeğinde bile "gösterilemedi" sonucu mümkündür** ve "patlama yok" demek değildir.
  `OZATD`'de limit payı düşüktür (%6), güç daha yüksektir.
- **Sabit hızlı yükseliş de "patlayıcı" görünür:** günde %1 sabit sürüklenmede A serilerin %37–62'sinde reddeder, C ≈%6–9'unda. Ama C'nin reddi "hızlanma" demek değildir:
  bir dönem sabit hızla yükselip duran seriler de C'yi %15–60 oranında geçer. C yalnız "bütün pencerede tek bir sabit sürüklenme yetmez" der.
- **S10 standart GSADF'den güçlüdür** ve yanlış alarmı benzerdir. Gecikmesiz günlük test kullanılmaz: limitli veride yanlış alarmı daha yüksektir.
- **Sinyal geç gelir:** ilk tablodaki koşullarda aşım başı gerçek başlangıçtan medyan 28–196 seans sonradır; onay günü 9 seans daha geç.

**Ay sonu gücü** (tek yönlü %5, %80 güç; σ = pencerenin tamamında göreli günlük log getirinin standart sapması):

| | DSTKF | OZATD | TEHOL | TRHOL | PEKGY |
|---|---:|---:|---:|---:|---:|
| Günlük σ | %4,9 | %3,7 | %5,2 | %5,4 | %4,2 |
| Son gün için en küçük görülebilir etki | %2,8 | %1,9 | %2,6 | %2,7 | %2,1 |
| Son gün eksi ertesi gün | %4,1 | %2,7 | %3,8 | %3,9 | %3,1 |

Ben-David vd. (2013) ABD'de çeyrek sonunda %0,30, ertesi gün −%0,25 buldu; bu örneklem o büyüklüğü göremez. Karar: ay sonu bölümü **betimleyicidir**.

**LPPLS yapay veride ayırt etmiyor** (`data/processed/module4_lppls_synthetic.json`, 150'şer seri, 10 pencere): çözümlerin yarısından fazlasında t_c ızgara
sınırına yapışıyor; en az bir "nitelikli" uyum rassal yürüyüşlerin %7'sinde, günde %1 sabit sürüklenmede %33'ünde, gerçekten hızlanan serilerin %57'sinde çıkıyor.

## 4. Tasarım (kilitli)

**K1. Seri.** Ana: göreli log fiyat, ln(düzeltilmiş kapanış / XU100). Endeksle ortak enflasyon ve piyasa trendi çıkar. Etiket yalnız göreli seriden verilir;
nominal log fiyatın A sonucu her etiketin yanına yazılır, çelişirse belirtilir. Hacimsiz gün seriden çıkarılır.

**K2. Pencere.** 12.09.2024 – 31.08.2026; `DSTKF` için 13.02.2025'ten. En kısa alt pencere r0 = 0,01 + 1,8/√T (T = 385: 40, T = 493: 45 seans). İlk r0 seansta
sinyal gelemez: `DSTKF` için 11.04.2025'ten önce tarihleme yapılamaz.

**K3. Test.** Günlük, gecikme 1 (katsayı ±0,95 ile sınırlı), S10. A ve C: hedef ve kıyasta B = 1.999, kontrol ve evrende 499. B: hedef ve kıyasta 1.999 yol; kontrollerde
limit payı ızgarasından ara değer. p = (1 + #{S* ≥ S}) / (B + 1). Tohum 20260901. Standart GSADF yanında verilir, etikete girmez.

**K4. Çoklu test.** Birincil aile `DSTKF`, `OZATD`, `TEHOL`; A kapısında Holm, α = 0,05. B ve C ek koşuldur: hepsinin birden geçilmesi istendiği için (kesişim–birleşim
testi) ayrıca düzeltilmez. `TRHOL` ve `PEKGY` kıyastır; düzeltilmemiş p ve "kıyas" notuyla.

**K5. Karar kapıları.**

| Kapı | Koşul |
|---|---|
| A. Rassal yürüyüş | Holm p < 0,05 |
| B. Fiyat limiti | Limitli H0 altında p < 0,05 |
| C. Sabit sürüklenme | Sabit sürüklenmeli H0 altında p < 0,05 |
| D. Ayrışma | Ölçü Z = (S10 − medyan*) / (%95* − medyan*), kendi A bootstrap dağılımından. Hedef, eşleşen kümenin en üst %10'unda (30 kontrolden en çok 2'si üstünde) **ve** evrenin en üst %5'inde. Bu bir sıralamadır, p değeri değildir |

| Sonuç | Etiket |
|---|---|
| A geçmez | **"Patlayıcı davranış gösterilemedi"** ("patlayıcı değildi" denmez) |
| A geçer, B geçmez | "Güçlü yükseliş; fiyat limitinin etkisinden ayırt edilemiyor" |
| A ve B geçer, C geçmez | "Güçlü yükseliş; sabit bir sürüklenmeden ayırt edilemiyor" |
| **A, B ve C geçer** | **"Patlayıcı fiyat davranışı"**; D geçerse "ve kontrollerden ayrışıyor", geçmezse "ama dönemin genelinden ayrışmıyor" |

"Patlayıcı" kelimesi yalnız son satırda kullanılır. C'nin geçilmesi "hızlanıyor" diye yazılmaz (bölüm 3).

**K6. Kontrol oranı zorunlu.** Her hedef etiketinin yanında iki oran yazılır: kontrollerde A'nın düzeltmesiz alarm oranı ve A–B–C'yi birlikte geçenlerin oranı (eşleşen,
evren, halka arz). Kontroller aynı takvimi paylaştığı için bağımsız değildir; güven aralığı verilmez. Evrende A–B–C oranı > %20 ise "bu dönemde test zayıf ayırt
ediyor" cümlesi etiketin yanına girer.

**K7. Tarihleme.** Yalnız A, B ve C geçerse. Eşik: A ve B'nin %95 eşiklerinin büyüğü. *Aşım başı*: BSADF'nin eşiği en az 10 seans aştığı ilk dönemin ilk günü. *Onay günü*: aynı dönemin 10. günü.
*Bitiş*: dönemin son günü. "Sinyal ne zaman geldi" sorusunun cevabı onay günüdür. Eşik bütün örneklemden hesaplandığı için tarihleme geriye dönüktür; "o gün bilinebilirdi" denmez.
Aşım başı gerçek başlangıç değildir, ondan sonradır (bölüm 3).

**K8. Ay sonu (betimleyici).** Göreli log getiri: (i) ayın son seansı, eksi diğer günlerin ortalaması (ayın ilk seansı bu ortalamaya girmez); (ii) son seans eksi ertesi
seans. 31.08.2026'nın ertesi günü örneklem dışıdır. Permütasyon: her ay için rastgele bir seans; havuzda beş hissede *aynı* takvim günü; (ii)'de gün ve ertesi günü
birlikte taşınır; 10.000 çekim, yön önceden pozitif. Etki, p ve %90 permütasyon aralığı yazılır; eşleşen kontrollerde aynı ölçü yanında verilir. Düşük güç nedeniyle küçük p
"doğrulayıcı kanıt" sayılmaz, büyük p "etki yok" demek değildir. Çeyrek sonu yalnız tabloda.

**K9. Fiyat/hacim (betimleyici).** İlk 60 ve son 60 seansın medyanı: devir hızı (hacim / piyasa değeri) ve Amihud (|getiri| / milyar TL). Log oran, eşleşen
kontrollerdeki yüzdeliğiyle. Pencereler test sonucuna göre seçilmez. Temmuz 2026 Amihud düzeyi [Modül 2](MODULE2.md)'dedir, tekrarlanmaz.

**K10. Gece/gün içi (betimleyici).** Yalnız 21.04 – 29.07.2026: varyans oranı ve birikimli getiride gece payı, eşleşen kontrollerle.

**K11. LPPLS yalnız "deneme".** Izgara araması (`src/module4_lppls.py`), bitiş 31.08.2026, 60–240 seanslık 10 pencere; nitelik süzgeci: B < 0, 0,1 ≤ m ≤ 0,9,
6 ≤ ω ≤ 13, sönüm ≥ 0,5, salınım ≥ 2,5. Yalnız nitelikli pencere payı ve t_c dağılımı, kontrollerdeki payla. Tarih tahmini yazılmaz, manşete girmez.

**K12. Duyarlılık (kısa, sabit, etiketi değiştirmez).** (1) Phillips–Shi 2020 bootstrap; (2) r0 = 60; (3) süre 5 ve 20 seans; (4) bitiş 28.08.2026 ve 31.07.2026;
(5) halka arz kilidi dâhil; (6) XU100 yerine evrenin günlük medyan getirisiyle kurulan, hedefleri içermeyen endeks; (7) `TRHOL` için 03.09.2025 getirisi çıkarılmış seri;
(8) haftalık seri (sondan geriye 5 seansta bir, gecikme 1, en az 2 hafta; beş fazın aralığı). Etiketi değiştirecek varyant açıkça yazılır. Listeye sonradan ekleme yapılmaz.

**K13. Post-hoc.** 31.08.2026 sonrası veri hiçbir teste girmez.

## 5. Kabul denetimleri

1. BSADF, gerçek serilerde rastgele seçilmiş 50 günde doğrudan OLS ile 10⁻⁸ içinde aynıdır.
2. 31.08.2026 sonrası satırlar rastgele bozulunca bütün sonuçlar birebir aynı kalır.
3. Aynı tohumla ikinci koşu aynı sonucu verir. Farklı tohumla A–C kapılarından biri değişirse etiketin yanına "sınırda" yazılır.
4. Kontrol listesi, sonuçlardan önce üretilen `module4_controls.csv` ile aynıdır (SHA-256 `d9b899e3fbe4cb99…`).
5. Hiçbir hedef etiketi, kontrol oranları olmadan yazdırılmaz.
6. Limitli H0'da yapay limit günü payı, hissenin payından en çok 1 puan ayrılır.

## 6. Şerhler

- **31.08.2026 tam anlamıyla "olay öncesi" olmayabilir:** Modül 5'in bulgusuna göre SPK'nın 28.08.2026 tarihli fon rehberi bülteni siteye 29 Ağustos'ta yüklendi;
  ilk tepki seansı 31 Ağustos'tur. Bu yüzden K12-4'te 28.08 bitişi var; ay sonu sonuçları Ağustos 2026 hariç de verilir.
- Test, log fiyatın rassal yürüyüşten hızlı büyümesini arar. Temel değerin hızlı büyümesi de aynı sinyali verir; "balon" hükmü için değerleme gerekir
  (`DSTKF` için [Modül 6](MODULE6.md)).
- `DSTKF` en az 2026'nın üçüncü çeyreğinde BIST 30'daydı ([Modül 7](MODULE7.md)); endekste olduğu sürece kendi yükselişi kıyası da yukarı çeker ve göreli
  seri yükselişi olduğundan küçük gösterir. Endeks beta 1 sayılır; düşük betalı hisse endeks
  düşerken göreli olarak yükselir. K12-6 ve nominal seri bunları sınar.
- A'da artıklar kendi gününden alındığı için uzun yükselişte eşik de yükselir: test tutucu kalır.
- Eşik zaman içinde sabittir; örneklemin ilk aylarında daha az alt pencere olduğundan erken sinyal gecikir.
- B'nin GARCH katsayıları varsayımdır, hisseden tahmin edilmez; duyarlılığı bölüm 3'te üç farklı oynaklık biçimiyle ölçüldü.

## 7. Koşu süresi (tek çekirdek, sessiz mod)

Yapay veride seri başına 4–5,5 ms. A: 1.135 kontrol serisi × 499 ≈ 45 dk. C, yalnız A'yı geçen kontrollerde: en çok ≈ 15 dk. Limit ızgarası ≈ 3 dk. Hedef ve kıyas ≈ 5 dk,
duyarlılık ≈ 5 dk; LPPLS ve betimleyici kısımlar < 1 dk. Toplam ≈ 75 dk; bir dakikalık parçalara bölünür ve kaldığı yerden sürer.

## 8. Tasarım itirazları (Neon High, 25.12.2026)

Tam metin repo dışında: `calisma/m4/neon_tasarim.md`. İtirazların sayısal olanları yapay veride sınandı; 1. itirazın sayılarını üreten betik repo dışındadır (`calisma/m4/dogrula2.py`), çıktısı kaydedilmedi.

| # | İtiraz | Karar |
|---|---|---|
| 1 | C'nin ortalama eklemeli bootstrap'ı tutarsız; trendli regresyon kullanılmalı | **Ret, ölçüldü.** 400'er yapay seride trendli regresyonun yanlış alarmı daha düşük değil (%8 / %7), gücü daha düşük (hızlanan ×4: %50 / %64; ×10: %51 / %60). C'nin tutucu olduğu kabul |
| 2 | Kısıtlı artıklar ve gecikme katsayısı eşiği şişirir; warp-speed tablo gerçek testi ölçmez | **Kabul.** Katsayı ±0,95 ile sınırlandı; ana senaryolar seri başına bootstrap'la yeniden ölçüldü. Eşiğin yükselmesi tutuculuk şerhidir |
| 3 | Haftalık kapı limiti çözmüyor; benzetimde limit günü gerçeğin çok altında | **Kabul.** %14 limit payında haftalık test (gecikme 0) %10 yanlış alarm verdi. B kapısı limitli H0 oldu; haftalık test gecikme 1 ile duyarlılığa geçti |
| 4 | `DSTKF` büyük ve sakin hisselerle eşleşiyor; eleme ve sağ kalma sorunlu | **Kısmen.** Oynaklık eklendi, eski hisselerde eşleştirme pencere öncesine alındı, tek gün eksik hisse atılmıyor, elenen 21 hisse duyarlılığa girdi. `DSTKF`'nin yakın eşi olmadığı yazıldı. Dolaşım eklenmedi: `TEHOL` ve `TRHOL`'da 224 ve 247 gün boş |
| 5 | "Patlayıcı" ile "sabit sürüklenmeden ayırt edilemiyor" aynı etikette; ayrışma ölçüsü ölçeğe bağlı; `OZATD`'nin evreni yok | **Kabul.** C zorunlu oldu, ölçü standartlaştırıldı, B kontrol kümelerinde eşitlendi (499; hedefte 1.999), tek ortak pencereye geçildi, "p" yerine "sıra" denildi. B ve C'ye Holm eklenmedi: kesişim koşuludur |
| 6 | Tarihleme ileriye bakıyor; sabit eşik; pencere başı sapmalı | **Kısmen.** Onay günü eklendi, pencere başı çıkarıldı, tarihlemenin geriye dönük olduğu yazıldı. Zamanla değişen eşik alınmadı: tek eşik bütün günlerde yanlış alarmı birlikte sınırlar |
| 7 | Göreli seri beta 1 varsayıyor; temettü farkı | **Kısmen.** Nominal sonuç her etiketin yanına zorunlu; endeks duyarlılığı hedefleri dışlıyor. XU100 ana seri olarak kaldı: hedefler evren medyanına değil, bilinen endekse göre okunur |
| 8 | Ay sonu permütasyonu eksik tanımlı; σ son 60 günden; "p < 0,05 çıksa bile etki yok" yanlış | **Kabul.** Üçü de düzeltildi |
| 9 | Bazı sayıların kodu yok; belge ile JSON farklı; 7 limit dışı getiri incelenmemiş; bölme koruması yok | **Kabul.** Tablo bitmemiş koşudan yazılmıştı, nihai JSON'la değiştirildi. LPPLS ve ay sonu gücü koda taşındı, bozuk seriler elendi, sayısal koruma eklendi |
| 10 | LPPLS süzgeci uyumdan sonra uygulanıyor | **Ret.** Geniş arayıp sonra süzmek yaygın uygulamadır; aramayı süzgece hapsetmek nitelikli oranını yapay yükseltir. Sıfıra bölme koruması eklendi |

## 9. Sonuçlar

```bash
python analysis/src/module4_run.py --panel <panel.parquet> --ara <repo dışı klasör>
python analysis/src/module4_report.py --panel <panel.parquet> --tick <tick_gunluk.parquet> --ara <aynı klasör>
python analysis/src/module4_posthoc.py --ara <aynı klasör>                            # post-hoc, yapay veri
python analysis/src/module4_posthoc.py --ara <aynı klasör> --panel <panel.parquet>    # post-hoc, gerçek seri
```

Çıktı: `data/processed/module4_results.json`, `module4_control_results.csv`, `module4_bsadf_targets.csv`, `module4_posthoc.json`.

### 9.1 Etiketler

| | DSTKF | OZATD | TEHOL | TRHOL (kıyas) | PEKGY (kıyas) |
|---|---:|---:|---:|---:|---:|
| Pencerede fiyat, nominal / XU100'e göreli | ×29 / ×20 | ×32 / ×21 | ×15 / ×10 | ×226 / ×150 | ×16 / ×10 |
| S10 | 1,95 | 4,32 | 2,09 | 1,32 | 2,42 |
| **A** p, ham | 0,028 | 0,0005 | 0,013 | 0,138 | 0,014 |
| A p, Holm | 0,028 | 0,0015 | 0,026 | – | – |
| **B** p (fiyat limiti) | 0,040 | 0,0015 | **0,057** | 0,197 | 0,024 |
| **C** p (sabit sürüklenme) | **0,086** | 0,001 | 0,027 | 0,526 | 0,036 |
| **D** üstündeki kontrol: eşleşen / evren | 2/30, 16/553 | 0/30, 0/543 | 1/30, 7/543 | 2/30, 70/543 | 0/30, 9/543 |
| Geçilen kapı | A, B, D | A, B, C, D | A, C, D | hiçbiri | A, B, C, D |
| Standart GSADF, ham A p | 0,092 | 0,001 | 0,120 | 0,071 | 0,047 |
| Nominal seri, A / B / C p (A'da Holm; kıyasta ham) | 0,044 / 0,077 / 0,191 | 0,005 / 0,003 / 0,001 | 0,037 / 0,068 / 0,040 | 0,166 / 0,226 / 0,613 | 0,010 / 0,021 / 0,018 |

Etiketler, kontrol oranlarıyla (eşleşen / evren / halka arz; önce A, sonra A–B–C birlikte):

| Hisse | Etiket | Kontrollerde A | Kontrollerde A–B–C |
|---|---|---|---|
| `DSTKF` | **Güçlü yükseliş; sabit bir sürüklenmeden ayırt edilemiyor** | %6,7 / %4,3 / %15,8 | %6,7 / %1,8 / %5,3 |
| `OZATD` | **Patlayıcı fiyat davranışı ve kontrollerden ayrışıyor** (tarih için 9.3'teki şerhle) | %6,7 / %4,4 / %15,8 | %3,3 / %1,8 / %5,3 |
| `TEHOL` | **Güçlü yükseliş; fiyat limitinin etkisinden ayırt edilemiyor** | %3,3 / %4,4 / %15,8 | %3,3 / %1,8 / %5,3 |
| `TRHOL` (kıyas) | Patlayıcı davranış gösterilemedi | %3,3 / %4,4 / %15,8 | %3,3 / %1,8 / %5,3 |
| `PEKGY` (kıyas) | Patlayıcı fiyat davranışı ve kontrollerden ayrışıyor (kırılgan: aşağıdaki limit kıyası ve 9.2) | %6,7 / %4,4 / %15,8 | %3,3 / %1,8 / %5,3 |

Nominal A sonucu hiçbir hissede göreli seriyle çelişmiyor. İkinci tohumla hiçbir kapı değişmedi, bu yüzden bölüm 5'teki anlamıyla "sınırda" notu yok.
Ama %5 civarındaki bir p'nin simülasyon hatası ≈±0,005'tir: `TEHOL`'un B'si (0,057) ve `DSTKF`'ninki (0,040) eşikten kesin biçimde ayrılmaz.

- **Test yükselişin büyüklüğünü ölçmez.** En çok yükselen `TRHOL` (göreli ×150) A'yı bile geçmiyor: yükselişi pencerenin tamamına yayılı ve günlük oynaklığı yüksek.
  "Gösterilemedi" sonucu "normal fiyat hareketi" demek değildir.
- **`DSTKF` nominal seride B kapısını da geçmez** (0,077); nominal serinin etiketi "fiyat limitinden ayırt edilemiyor" olurdu. Diğer dört hissenin etiketi nominal seride aynıdır.
- **Kontroller:** evrenin %4,4'ü A'yı geçer; bu, düzeltilmemiş %5 testte şansla beklenen düzeydir, yani dönem bütün hisselere alarm verdirmiyor. Yeni halka arzlarda oran daha yüksektir
  (19'da 3; üçü B'yi de geçer, biri C'yi). `DSTKF`'nin 30 eşinden ikisi (`HEDEF`, `INVES`) üç kapıyı geçerken `DSTKF` geçmez. 21 fonlu hissede A 2, A–B–C 0'dır; üçünün serisi kısadır (23–159 seans).
- **A tek başına zayıf kanıttır:** gerçekçi limit payında %5 yerine ≈%11–12 yanlış alarm verir (bölüm 3). Bu bozulmayı B kapısı ele alır; `DSTKF` onu az farkla geçer (0,040), `TEHOL` az farkla geçmez (0,057).
- **D, fonlu hisseler dışlanmadan da aynıdır:** komşular yeniden seçilince (`DSTKF`'ye `BIGEN`, `IEYHO`, `TERA` girer) üstteki kontrol sayısı `DSTKF` 2/30, `OZATD` 0/30, `TEHOL` 1/30, `TRHOL` 2/30, `PEKGY` 0/30
  kalır; evrende yalnız `TRHOL`'unki artar (75/559) ve o zaten geçmiyordu.

**Kontrol oranı limit sıklığına çok bağlıdır (post-hoc, bağımsız denetimin bulgusu).** Evrende medyan limit günü payı ≈%3'tür; hedeflerde `OZATD` %6, diğerlerinde %12–19. Test penceresindeki limit payına göre:

| Kontrol | n | A | A–B–C |
|---|---:|---:|---:|
| Ortak evren, limit payı ≤ %3 | 303 | 7 (%2) | 1 (%0,3) |
| Ortak evren, %3–10 | 224 | 10 (%4) | 4 (%2) |
| **Ortak evren, > %10** | 16 | 7 (%44) | **5 (%31)** |
| `DSTKF` evreni, > %10 | 27 | 7 (%26) | 4 (%15) |

Limit payı en yakın 30 kontrolle kıyaslanınca Z'si hedefin üstünde olan kontrol sayısı `OZATD` 0, `TEHOL` 4, `DSTKF` 5, `PEKGY` 5, `TRHOL` 11'dir; D kapısı en çok 2'ye izin verir. Yani bu kıyasta yalnız
**`OZATD` ayrışır**; `PEKGY`'nin "kontrollerden ayrışıyor" eki ile `DSTKF` ve `TEHOL`'un D sonucu eş seçimine bağlıdır. Limit payı pencere *içinde* ölçülür ve yükselişin kendisinden etkilenir, gruplar da küçüktür;
bu yüzden kilitli sonucun yerine geçmez.

### 9.2 Duyarlılık (K12)

Hücreler: varyantta verilecek etiket. "=" ana etiketle aynı; RY "gösterilemedi", FL "fiyat limitinden ayırt edilemiyor", SS "sabit sürüklenmeden ayırt edilemiyor", **P** "patlayıcı".
D kapısı varyantlarda yeniden hesaplanmadı; **P** yalnız A–B–C'nin geçildiğini söyler.

| Varyant | DSTKF (SS) | OZATD (P) | TEHOL (FL) | TRHOL (RY) | PEKGY (P) |
|---|---|---|---|---|---|
| 1. Phillips–Shi 2020 bootstrap | = | = | = | = | = |
| 2. r0 = 60 | = | = | = | = | = |
| 3. Süre 5 seans | RY | = | RY | = | RY |
| 3. Süre 20 seans | FL | = | = | = | SS |
| 4. Bitiş 28.08.2026 | = | = | = | = | = |
| 4. Bitiş 31.07.2026 | FL | = | = | = | = |
| 5. Halka arz kilidi dâhil | FL | = | – | – | – |
| 6. Medyan getiri endeksi | FL | = | **P** | SS | = |
| 7. 03.09.2025 getirisi çıkarılmış | – | – | – | = | – |
| 8. Haftalık, beş faz | 5/5 RY | **5/5 RY** | 4/5 RY, 1/5 **P** | = | 5/5 RY |

- `DSTKF` hiçbir varyantta "patlayıcı" etiketini almaz (en küçük C p'si 0,051). Ana sonuç bu yönde sağlamdır; hangi kapıda takıldığı değişir.
- `OZATD` bütün günlük varyantlarda geçer, haftalık fazların **hiçbirinde** geçmez (ham A p 0,056–0,286).
- `TEHOL` sınırdadır: B p'si 0,057'dir ve medyan endekste 0,046'ya iner. Haftalıkta
  üç kapıyı bir fazda geçen tek hissedir (faz 1; faz 2'de ham p'lerin üçü de < 0,05, Holm'le geçmez). Etiketi "patlayıcı değil" diye okunmamalıdır.
- `TRHOL` medyan endekste A ve B'yi geçer (0,014 / 0,043), C'de kalır (0,102): sonucu endeks seçimine duyarlıdır.
- `PEKGY` kırılgandır: süre kuralı 5 veya 20 seans olunca ve haftalık seride etiketi düşer.

### 9.3 `OZATD`: etiket tavan zincirine bağlı değil, tarih bağlı (post-hoc)

`OZATD` 27.04 – 18.05.2026 arasında **15 seans üst üste** tavan yaptı (göreli ×4,3); sinyal bu zincirin içinde (6 Mayıs) başlıyor. B kapısı limit günlerinin *payını* eşler, art arda
gelmesini eşlemez. Günlük ve haftalık sonuç çeliştiği için, sonuçlar görüldükten sonra yapay veride soruldu: hangi fiyat yolu bu deseni üretir? (T = 493, senaryo başına 150 seri,
B = 199, simülasyon hatası en çok ±8 puan.) **Bu teşhis kilitli tasarımda yoktur, etiketi değiştirmez.**

| Yapay veri (son 85 seans) | Limit payı | Günlük A–B–C birlikte | Haftalık A (beş faz ortalaması) | Günlük A–B–C geçer, haftalık A hiçbir fazda geçmez |
|---|---:|---:|---:|---:|
| Sürüklenme yok | %2 | %3 | %7 | %0 |
| **Tek günde ×4 şok, limitle yayılır; sonra rassal yürüyüş** | %5 | **%76** | %7 | **%64** |
| **Tek günde ×4 şok, limitle yayılır; sonra 70 seansta ×5** | %5 | **%95** | %10 | **%79** |
| Hızlanan, ×20 | %4 | %100 | %95 | %2 |
| Sabit hız, ×20 | %2 | %100 | %80 | %9 |

Son sütun `OZATD`'de görülen desendir. Bağımsız denetimin önerisiyle aynı soru gerçek seride de soruldu (B = 1.999):

| `OZATD`, göreli seri | Artış | S10 | A / B / C, ham p | Aşım başı → onay | Haftalık A, beş faz |
|---|---:|---:|---:|---|---|
| Kilitli sonuç | ×21 | 4,32 | 0,0005 / 0,0015 / 0,001 | 06.05 → 20.05.2026 | 0,06–0,29 |
| Zincirin 15 getirisi sıfırlanmış | ×4,9 | 2,82 | 0,003 / 0,013 / 0,012 | 17.07 → 30.07.2026 | 0,02–0,17 |
| Zincir tek güne sıkıştırılmış | ×21 | 1,88 | 0,022 / 0,034 / **0,279** | (C geçilmez) | 0,004–0,13 |

- Tek seferlik bir yeniden fiyatlama, ±%10 limit yüzünden haftalarca tavan üretir ve günlük üç kapıyı çoğunlukla geçer. **Kilitli tasarım bu alternatifi dışlamaz.**
- `OZATD`'nin deseni, içinde büyük bir şok olan iki senaryoda sık, baştan sona sürekli yükselen iki senaryoda seyrek çıkıyor. Bu bir uyumdur, ispat değildir.
- **Etiket yalnız zincirden gelmiyor:** zincir tamamen çıkarılınca seri yine ×4,9 yükseliyor ve günlük üç kapı yine geçiliyor. Göreli fiyat 18 Mayıs'tan 31 Ağustos'a ×4,5 arttı; S10'un en yüksek düzeyi de
  27 Temmuz – 7 Ağustos'ta oluştu.
- **Mayıs tarihi zincire bağlı:** zincirsiz seride onay 30 Temmuz'a kayıyor. Mayıs'taki sinyalin kendisi, limitle yayılan tek bir şoktan ayırt edilemez.
- **Karşı kanıt:** zincir tek güne sıkıştırılınca C geçilmiyor. Haftalık test ana seride hiçbir fazda geçilmiyor, ama şok sonrası ×5'lik yükselişi de çoğunlukla göremediği için (%10) bu tek başına
  belirleyici değildir.
- `PEKGY`'de de sinyalden (4 Ağustos 2025) hemen önce, 10–29 Temmuz'da 8 ve 4 seanslık tavan zincirleri var; aynı şerh geçerlidir, ama teşhis onun yoluna göre kurulmadı.

### 9.4 Tarihleme (K7)

Yalnız A, B ve C'yi geçen iki hisse tarihlenir; eşik bütün örneklemden hesaplandığı için tarihler geriye dönüktür.

| | Eşik | Aşım başı | **Onay günü** | Bitiş |
|---|---:|---|---|---|
| `OZATD` | 1,77 | 06.05.2026 | **20.05.2026** | 31.08.2026'da sürüyor (79 seans) |
| `PEKGY` (kıyas) | 1,98 | 04.08.2025 | **15.08.2025** | 26.08.2025 (17 seans) |

`DSTKF` ve `TEHOL` için sinyal tarihi verilmez. `OZATD`'nin tarihi tavan zincirine bağlıdır (9.3). Onay, zincirin bitiminden bir seans sonradır; o güne kadar göreli fiyat zincir öncesinin (24 Nisan) ≈4,6 katına
çıkmıştı. Onaydan 31 Ağustos'a ×4,2 daha arttı.

### 9.5 Ay sonu (betimleyici, K8)

Göreli log getiri, yüzde puan; p tek yönlü permütasyon, köşeli parantez %90 permütasyon aralığı. "Yüzdelik" 30 eş içindeki yerdir.

| | Ay | Son gün | p | Yüzdelik | Son gün − ertesi gün | p | Yüzdelik | Çeyrek sonu (n) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DSTKF | 19/18 | −1,01 [−1,78; 1,86] | 0,83 | 20 | −0,54 [−2,21; 2,34] | 0,67 | 40 | −5,06 (6) |
| OZATD | 24/23 | +0,30 [−1,15; 1,08] | 0,31 | 53 | +0,59 [−1,54; 1,50] | 0,25 | 60 | −1,04 (8) |
| TEHOL | 24/23 | +0,67 [−1,85; 1,33] | 0,16 | 73 | +2,13 [−2,06; 1,99] | 0,04 | 97 | −1,10 (8) |
| TRHOL | 24/23 | +0,80 [−1,74; 1,89] | 0,25 | 87 | +0,40 [−2,32; 2,24] | 0,38 | 53 | −1,23 (8) |
| PEKGY | 24/23 | −2,16 [−1,49; 1,31] | 0,99 | 0 | −0,70 [−1,70; 1,79] | 0,75 | 20 | −3,16 (8) |
| Beş hisse, havuz | 24/23 | −0,25 [−0,84; 0,65] | 0,63 | | +0,65 [−0,99; 0,99] | 0,14 | | −2,12 (8) |
| Eşleşen kontroller, havuz | 24/23 | +0,17 [−0,33; 0,33] | 0,20 | | +0,17 [−0,44; 0,45] | 0,27 | | −0,27 (8) |

"Ay" sütunu: son gün / son gün − ertesi gün. `DSTKF`'nin pencerede olduğu aylar daha azdır; kontrol havuzunda yalnız `DSTKF`'ye eşlenen hisseler 2025 Şubat'ta katılır.

- Beş hissede ortak bir ay sonu yükselişi görünmüyor: son gün etkisi üçünde artı, ikisinde eksi. Çeyrek sonları beşinde de eksi, ama yalnız 6–8 gözlem.
- `TEHOL`'un 0,04'ü on bireysel sınamadan biridir; düşük güçte anlamlı çıkan etki büyüklüğü de abartılı olur. Kanıt sayılmaz.
- `TRHOL`'da belgelenmemiş 3 Eylül 2025 sıçraması (+%32,4), hacimsiz iki gün yüzünden 29 Ağustos ay sonunun "ertesi seansı"dır. Çıkarılınca (post-hoc) fark +0,40'tan +2,17'ye, p 0,38'den 0,05'e gelir:
  bu satır tek güne bağlıdır.
- Örneklem küçük etkileri göremez; "etki yok" sonucu çıkmaz. Ağustos 2026 çıkarılınca hiçbir satırın okuması değişmiyor (JSON).

### 9.6 Fiyat/hacim ve gece/gün içi (betimleyici, K9–K10)

İlk 60 ve son 60 seansın medyanı; yüzdelik, 30 eşleşen kontrol içinde.

| | Devir hızı, ilk → son | Yüzdelik | Amihud, ilk → son (\|getiri\| / mlr TL) | Yüzdelik |
|---|---|---:|---|---:|
| DSTKF | %0,84 → %0,21 | 13 | 0,077 → 0,013 | 0 |
| OZATD | %4,85 → %0,72 | 13 | 0,086 → 0,018 | 0 |
| TEHOL | %6,81 → %1,93 | 7 | 0,082 → 0,006 | 0 |
| TRHOL | %2,69 → %0,48 | 7 | 1,048 → 0,066 | 3 |
| PEKGY | %3,52 → %2,52 | 37 | 0,162 → 0,002 | 0 |

Devir hızında fiyat pay ve paydadan sadeleşir: düşüş, el değiştiren **pay oranının** gerçekten azaldığını gösterir. `DSTKF`, `OZATD`, `TEHOL` ve `TRHOL`'da azalma %72–85, eşlerin çoğundan
fazla; `PEKGY`'de %28. `DSTKF` ve `OZATD`'de ilk 60 seans halka arzın hemen sonrasıdır: 19 yeni halka arzda medyan düşüş zaten %65'tir ve `DSTKF` bu grupta sıradandır (42. yüzdelik; `OZATD` 16.). Amihud ise kısmen mekaniktir: fiyat ×10–×200 artınca aynı pay adedi daha çok TL demektir. Düşmesi "hisse likitleşti" diye okunmamalıdır; baskı altındaki düzey [Modül 2](MODULE2.md)'dedir.

Gece/gün içi yalnız 21.04 – 29.07.2026 (63 gece); öncesi "veri yok":

| | Gece/gün içi varyans oranı | Eş medyanı | Gece toplam log getiri | Eş medyanı | Gün içi toplam log getiri | Eş medyanı |
|---|---:|---:|---:|---:|---:|---:|
| DSTKF | 0,58 | 0,12 | −1,02 | +0,20 | +0,71 | −0,44 |
| OZATD | 1,37 | 0,10 | +0,88 | +0,17 | +1,72 | −0,32 |
| TEHOL | 0,13 | 0,10 | +0,12 | +0,19 | +0,43 | −0,30 |
| TRHOL | 0,07 | 0,15 | −0,58 | −0,05 | +0,94 | −0,12 |
| PEKGY | 0,19 | 0,10 | −0,00 | +0,18 | +0,00 | −0,30 |

Getiriler nominaldir. `DSTKF`'de eşlerin gecesi artı, gün içi eksiyken kendisi tersidir. `TRHOL`'da gece eşlerinden daha eksi (−0,58 / −0,05), gün içi artıdır. `DSTKF`'nin gece kaybının −0,84'ü tabandan açılan sekiz geceden gelir;
`OZATD`'nin yüksek oranı tavan zinciriyle aynı dönemdedir. Gece payı yüzde olarak yazılmadı: gece ve gün içi ters işaretliyken pay anlamsızdır.

### 9.7 LPPLS denemesi (K11)

Nitelikli pencere sayısı (10 pencereden): `DSTKF` 0, `OZATD` 3, `TEHOL` 0, `TRHOL` 1, `PEKGY` 0; eşleşen kontrollerde ortalama pay %0,7–2,3. t_c uyumların 4–10'unda ızgara
sınırına yapışıyor. Yöntem yapay veride ayırt etmediği için (bölüm 3) buradan sonuç çıkarılmaz.

### 9.8 Kabul denetimleri

Bölüm 5'teki denetimler geçti: BSADF–OLS farkı en çok 1,7×10⁻¹¹; limitli H0'ın limit payı en çok 0,35 puan ayrılıyor; kontrol listesinin özeti kilittekiyle aynı; 1.135 kontrol serisinin tümü koştu.
Aynı tohumla tekrar, beş hissenin ana koşusunda birebir aynı sonucu verdi.
Denetim 2 kısmidir: kesim sonrası 20.721 satır bozulunca panel okuma çıktısı birebir aynı kaldı, sonraki adımlar yeniden koşulmadı (panelden başka girdileri yoktur; tick verisi 29.07.2026'da biter).
Denetim 5 kodda zorlanır, ayrıca sınanmaz.

## 10. Kilitten sonra verilen kararlar

Kilitli metnin açık bırakmadığı ama kodda seçim gerektiren yerler (sonuçlar görülmeden önce kodlandı):

- K12-1'de C kapısı da Phillips–Shi 2020 çekimiyle kuruldu. LPPLS göreli seride, gece/gün içi ayrıştırması nominal getiride uygulandı.
- Kontrollerde B p'si, T = 385 ve 493 ızgaralarından yakın olanından ara değerdir. Hedefte B = 1.999, kontrolde 499 yol olduğundan Z'nin paydası kontrolde daha gürültülüdür.
- Limit günü payı nominal getiriden ölçülür; S10 göreli seridedir. B'nin sıfır dağılımında endeks oynaklığı yoktur.
- Ay sonu ölçüsünde pencerenin ilk gününün getirisi (önceki seanstan geldiği için) kullanılmaz.

Sonuçlar görüldükten **sonra** değişen veya eklenenler; hiçbiri etiket, kapı veya D sonucu değiştirmedi:

- 9.1'deki limit payı kıyası ve 9.3'teki post-hoc teşhis.
- Fonlu hisselerle D duyarlılığı: ilk kod 21 hisseyi kendi pencereleriyle ve eşleştirmeden kümeye ekliyordu. Şimdi hedefin penceresinde hesaplanıyor ve 30 komşu yeniden seçiliyor.
- Ay sonu kontrol havuzu: `DSTKF`'yle ortak eşlerin ilk beş ayı yanlışlıkla atılıyordu, düzeltildi (son gün +0,16 → +0,17). Hacimsiz günlerden sonra endeks getirisi tek seansı kapsıyordu;
  K1'deki göreli serinin farkına geçildi (yalnız `TRHOL` etkilendi: son gün − ertesi gün +0,56 → +0,40).
- K10'daki "gece payı" yazılmadı (gerekçe 9.6'da). `TRHOL` için 03.09.2025 hariç ay sonu satırı eklendi.

## 11. Ne söylenebilir, ne söylenemez

- **Söylenebilir:** Beş hissenin hepsi 1 Eylül 2026'dan önce endekse göre 10–150 kat yükseldi. Kilitli kurala göre üç birincil hisseden yalnız `OZATD` patlayıcı davranış ölçütünü geçti ve
  543 hisselik evrende en üst sıradaydı. Bu sonuç tavan zinciri çıkarılınca
  ve limit sıklığı benzer kontrollerle kıyaslanınca da korunuyor; haftalık veride ise görünmüyor.
- **Söylenemez:** "`DSTKF` balondu / değildi", "`OZATD` sinyali 20 Mayıs'ta kesinleşti", "fiyatlar yapay yükseltildi", "test krizi önceden haber verirdi". Test nedeni, niyeti ve temel değeri ölçmez.
- **`DSTKF` için gösterilemeyen şey** yükselişin kendisi değil, tek bir sabit sürüklenmeden farklı olduğudur. Yükseliş pencereye yayılıysa C'nin geçilmemesi doğru sonuçtur; yaklaşık bir yıla sığan bir
  yükselişte ise C çoğu zaman yetersiz kalır (240 seansta ×10: gerçekçi limit payında %17–48; ×40 yalnız düşük limit payında ölçüldü: %58–98). Bu test ikisini ayıramaz; değerleme tarafı [Modül 6](MODULE6.md)'dadır.

## 12. Sonuç itirazları (Neon High, 25.12.2026)

Tam metin repo dışında: `calisma/m4/neon_sonuc.md`. Sayılar kaynaktan doğrulandı.

| # | İtiraz | Karar |
|---|---|---|
| 1 | `OZATD` teşhisi fazla ileri gidiyor: S10 zirvesi Temmuz–Ağustos'ta, zincirden sonra ×4,5 artış var, haftalık test "şok + yükseliş"i de göremiyor; tek faz ve B = 99 | **Kabul.** 9.3 daraltıldı, beş faz ve B = 199 ile yeniden koşuldu, "yükselişin büyük bölümünden sonra uyarır" cümlesi çıkarıldı. Bağımsız denetimden sonra bir kez daha daraltıldı (bölüm 13) |
| 2 | Fonlu hisselerle D duyarlılığı farklı pencereleri karıştırıyor | **Kabul.** Kod düzeltildi, komşular yeniden seçildi. Sonuç değişmedi |
| 3 | Devir hızındaki düşüş mekanik değil, fiyat sadeleşir | **Kabul.** Açıklama yanlıştı, düzeltildi |
| 4 | Holm p'si yanlış alarm oranıyla, ay sonu etkisi %80 güç eşiğiyle kıyaslanamaz | **Kabul.** İki gerekçe de değiştirildi |
| 5 | Kontrol havuzu bazı eşlerin ilk aylarını atıyor; `TRHOL` ay sonu tek güne bağlı | **Kabul.** Düzeltildi ve yazıldı |
| 6 | K6, K8, K10'dan yazılmamış sapmalar; bazı sayılar çıktılarda yok | **Kabul.** Aralıklar, çeyrek sonları, eş medyanları tabloda; kısa cevapta bütün kontrol oranları; sayılar `betim` alanında. Tabandan açılan gece sayısı dokuz değil sekizdi |
| 7 | `DSTKF` güç yorumu ×10 senaryosundan alınmış | **Kabul.** "Düşük güç" ile "sıfır hipotezine uyum" ayrıldı |
| 8 | Halka arz oranı, `DSTKF`'nin iki eşi, `TEHOL` haftalık, `TRHOL` medyan endeks yorumsuz; varyantlarda D yok | **Kabul.** Hepsi yazıldı |
| 9 | `DSTKF` nominal seride B'yi geçmiyor; kabul bayrağı kısmi denetimleri örtüyor | **Kabul.** Yazıldı; JSON'a kapsam alanı eklendi; aynı tohum denetimi beş hisseye genişletildi |
| 10 | Yuvarlama, gözlem sayısı ve "499" ifadesi | **Kabul.** Düzeltildi |

## 13. Bağımsız denetim (25.12.2026)

Kodu yazmayan, konuşma geçmişini görmeyen bir model (Claude Opus, high) ham panelden kendi regresyon ve bootstrap koduyla yeniden hesapladı. S10 değerleri, sinyal tarihleri, kontrol kümeleri ve beş hissenin bütün kapıları
aynı çıktı; kilitli bölümler kilit kopyasıyla birebir aynı bulundu. Karar: "düzeltmeyle yayımlanabilir". Kritik bulgu yok; bulgular yeniden hesaplanıp işlendi:

| Bulgu | Ciddiyet | İşlem |
|---|---|---|
| Kontrol oranı sakin hisselerden geliyor; limit payı yüksek kontrollerde çok daha yüksek | Orta | **Kabul.** 9.1'e tablo ve kıyas, kısa cevaba cümle eklendi |
| "Bu verilerle ayrılamaz" hükmü kanıtı aşıyor; zincirsiz seride de kapılar geçiliyor | Orta | **Kabul.** Kendi kodumuzla doğrulandı; 9.3 yeniden yazıldı, şerh tarihe daraltıldı |
| `DSTKF`'nin endeks üyeliği, `TRHOL` gece cümlesi, halka arz devir etkisi, simülasyon hatası | Küçük | **Kabul.** Yazıldı |
| `TRHOL` ay sonunda hisse ve endeks farklı aralığı kapsıyor | Küçük | **Kabul.** Kod düzeltildi; okuma değişmedi |
| Tasarım itirazı 1'in sayıları repodan üretilemiyor | Küçük | **Kabul.** Bölüm 8'e yazıldı |
| `analysis/README.md` Modül 4'e bağlantı vermiyor | Küçük | Ortak dosya; üst agent'a bildirildi |

Denetçinin yeniden koşmadıkları: bölüm 3'ün boyut/güç simülasyonları, LPPLS ve K12 varyantları (yalnız JSON'la karşılaştırıldı). Kilit zamanı dışarıdan doğrulanamaz.
Denetimden sonraki düzeltmeler ikinci bir bağımsız denetimden geçmedi.

## Kaynaklar

- Phillips, P. C. B., Shi, S. ve Yu, J. (2015). Testing for Multiple Bubbles: Historical Episodes of Exuberance and Collapse in the S&P 500.
  *International Economic Review*, 56(4), 1043–1078.
- Phillips, P. C. B. ve Shi, S. (2020). [Real Time Monitoring of Asset Markets: Bubbles and Crises](https://ideas.repec.org/p/cwl/cwldpp/2152.html).
  *Handbook of Statistics*, 42.
- Harvey, D. I., Leybourne, S. J., Sollis, R. ve Taylor, A. M. R. (2016).
  [Tests for explosive financial bubbles in the presence of non-stationary volatility](https://econpapers.repec.org/RePEc:eee:empfin:v:38:y:2016:i:pb:p:548-574).
  *Journal of Empirical Finance*, 38(B), 548–574.
- Pedersen, T. Q. ve Schütte, E. C. M. (2020).
  [Testing for explosive bubbles in the presence of autocorrelated innovations](https://pure.au.dk/ws/files/229979614/TQP_ECMS_Testing_2020_AM.pdf).
  *Journal of Empirical Finance*, 58, 207–225.
- Ben-David, I., Franzoni, F., Landier, A. ve Moussawi, R. (2013).
  [Do Hedge Funds Manipulate Stock Prices?](https://econpapers.repec.org/RePEc:bla:jfinan:v:68:y:2013:i:6:p:2383-2434) *The Journal of Finance*, 68(6), 2383–2434.
- Filimonov, V. ve Sornette, D. (2013). A stable and robust calibration scheme of the log-periodic power law model. *Physica A*, 392(17), 3698–3707.
- Giacomini, R., Politis, D. N. ve White, H. (2013). A warp-speed method for conducting Monte Carlo experiments involving bootstrap estimators.
  *Econometric Theory*, 29(3), 567–589.
- Günlük fiyat ve hacim: İş Yatırım. Açılış fiyatı: yerel tick arşivi. Fon payları: Modül 3.
