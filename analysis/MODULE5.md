# Modül 5: Olay çalışması ve fark-içinde-fark

> Tasarım (bölüm 1–8, D1–D13 ve kilit ekleri) 25.12.2026'da, olay sonrası fiyat okunmadan kilitlendi.
> Bölüm 9'dan sonrası kilitten sonra yazıldı. Betimleyici ölçümdür; nedensellik kanıtı veya usulsüzlük tespiti değildir.

**Kısa sonuç.** Görünen fon payı yüksek hisseler daha çok düştü; kilitli kurala göre sonuç sağlam. "Görünen fon payı" bütün fonları değil, SPK'nın Eylül 2026 listesindeki
kurucuların raporu okunan 48 fonunu kapsar. Farkın yaklaşık %85'i 17 Eylül'deki fon kapatmalarından sonra oluştu. Bu hisseler krizden önce de hızlı yükselmişti; düşüşün ne
kadarının fon satışı, ne kadarının yükselişin geri verilmesi olduğu ayrılamıyor. Büyüklük, geçmiş yükselişin nasıl kontrol edildiğine ve iki kurucunun (Tera, Bulls) hisselerine duyarlı.

Soru: krizin borsa etkisi fonların görünür biçimde yoğun tuttuğu hisselerde mi toplandı, bankalar ayrıştı mı?

**Tasarım kör değildir.** Krizin genel sonucu biliniyordu: sunumda Eylül endeks düşüşleri ve 17 Eylül banka getirisi, Modül 2'de dört hissenin tabana
kilitlendiği ve `DSTKF`'nin düşüşü yazar. Tarih doğrulanırken 31 Ağustos ve 16 Eylül'ün endeks kapanışları, 31 Ağustos'un en çok yükselen beş hissesi ve
14–18 Eylül haftasının endeks değişimleri haberlerde görüldü. Tedavi grubunun toplu getirisi görülmedi. Kilit yereldir, dış zaman damgası yoktur.

## 1. Yeniden üretim

```bash
python analysis/src/module5_design.py  --panel <panel.parquet>
python analysis/src/module5_results.py --panel <panel.parquet> --tefas-dir <tefas>
```

Tasarım betiği fiyatı yalnız 28.08.2026'ya kadar okur (≈1 dk, tek çekirdek). Çıktılar: `module5_design.json`, `module5_sample.csv`, `module5_placebo.csv`.
Sonuç betiği önce tasarım çıktılarını ister (≈3 dk). Çıktılar: `module5_results.json`, `module5_returns.csv` (hisse başına evre getirileri ve kilit günleri), `module5_garch.svg`.

## 2. Olay listesi

"İlk seans", haberi fiyatlayabilen ilk işlem günüdür. Saatler Türkiye saatidir.

| Olay | Yayım anı | İlk seans | Kaynak |
|---|---|---|---|
| MSCI sınıflandırma incelemesi | 23.06 (saat bulunamadı) | 24.06 | İkincil: [Türkiye Today](https://www.turkiyetoday.com/business/msci-sets-november-test-for-istanbul-stock-exchange-reforms-3222569) |
| **Fon Rehberi** (52/1589) | **29.08 Cumartesi 00:32** | **31.08** | [SPK 2026/54](https://spk.gov.tr/data/6a91fe798f95db1fb01ff364/2026-54.pdf)¹ |
| Kurumsal para piyasası fonu stopajı, %0 → %10 (11734) | 05.09 Cumartesi | 07.09 | [Resmî Gazete 33361](https://www.resmigazete.gov.tr/eskiler/2026/09/20260905.htm); oran: TCMB FİR 2026-II, s. 78 |
| Fiili dolaşım tanımı (11.09'da yürürlükte) | 08.09 19:42 | 09.09 | [SPK 2026/57](https://spk.gov.tr/data/6aa03af78f95db162c4bf407/2026-57.pdf)¹ |
| Tera–Pusula devir görüşmesi | 09.09 16:30 | 09.09 (son 1,5 saat) | [KAP 1661010](https://www.kap.org.tr/tr/Bildirim/1661010) |
| Pusula Portföy temerrüdü | 15.09 15:23 | 15.09 | [KAP 1662926](https://www.kap.org.tr/tr/Bildirim/1662926); PRY: [1662993](https://www.kap.org.tr/tr/Bildirim/1662993), 16:52 |
| Endekse bağlı devre kesici | 16.09 ≈16:04 | 16.09 | İkincil: [Diken](https://www.diken.com.tr/borsa-devre-kesti-16-eylul-2026/) |
| Tera Portföy temerrüdü (TP2, THF) | 16.09 20:28 ve 20:35 | 17.09 | [KAP 1664343](https://www.kap.org.tr/tr/Bildirim/1664343), [1664344](https://www.kap.org.tr/tr/Bildirim/1664344) |
| Yedi kurucunun fonları kapatıldı, tasfiye | 17.09 09:53 | 17.09 | [SPK 2026/60](https://spk.gov.tr/data/6aab8e7b8f95db07100fd7b4/2026-60.pdf)¹ |
| MSCI Türkiye endekslerini dondurdu | 15.10 | 16.10 (panel dışında) | [MSCI](https://www.msci.com/downloads/documents/press-releases/media-room/Turkey_PR_Oct_26.pdf); bu oturumda açılamadı, tarih repodaki araştırma notundan |

¹ Bülten saat yazmaz. Saat, SPK'nın dosya adresindeki kimliğin zaman damgasından çıkarıldı. 2026/54'te ilk haberle (00:59) uyumludur; yayım anı değil, yükleme anıdır.

**Plan A'daki tarihlerden farklar.** 28 Ağustos ve 5 Eylül olayları işlem günü kapandıktan sonra yayımlandı; 28 Ağustos bir olay günü değil, temiz tabandır.
"16–17 Eylül temerrüt" iki ayrı güne yayılır: Pusula 15 Eylül seans içi, Tera 16 Eylül kapanış sonrası.

**Aynı günlerdeki karıştırıcılar**

| Tarih | Olay | Etkilediği taraf |
|---|---|---|
| 30.08 | Pusula Finans Holding'in 10 mlr TL'ye kadar `KTLEV` alım kararı ([KAP 1655993](https://www.kap.org.tr/tr/Bildirim/1655993)) | İlişkili hisse |
| 31.08 18:26 | Büyük ortakların borsada pay satışına yeni eşik ([SPK 2026/55](https://spk.gov.tr/data/6a959d0c8f95db2178a69d38/2026-55.pdf)) | Bütün hisseler, düşük dolaşım |
| 01.09 18:34 | `DSTKF`, `PEKGY`: 02.09–01.10 açığa satış ve kredili işlem yasağı ([KAP 1656936](https://www.kap.org.tr/tr/Bildirim/1656936)) | Merkez hisseler |
| 10.09 | TCMB faizi %37'de tuttu ([2026-38](https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB+TR/PPK/PPK+Toplanti+Kararlari/DUY2026-38)) | Bankalar |
| **16.09 21:00** | **Fed 25 bp artırdı** ([Fed](https://www.federalreserve.gov/newsevents/pressreleases/monetary20260916a.htm)); Tera temerrüdüyle aynı ilk seans | Bütün piyasa |
| 17.09 | Finansal İstikrar Komitesi, TCMB'nin 300 mlr TL'lik repo ihalesi; `KTLEV` suç duyurusu (SPK 2026/59, 00:47) | Bankalar; ilişkili hisse |
| 18.09 | Japonya Merkez Bankası faiz artırdı (haber) | Bütün piyasa |
| 21–22.09 | BIST 100'den 27 hisse çıkarıldı, `DSTKF` BIST 30'dan da; 01.10'da yürürlükte (haber) | Yüksek fon paylı hisseler |

Piyasa geneline açığa satış yasağı bulunamadı: 2026 ilkbaharındaki yasak 12.06'ya kadar uzatılmıştı; 31 Ağustos'ta yukarı adım kuralı işliyordu, yani açığa
satış açıktı (haber). Hisse bazında yasaklar vardır.

## 3. Veri denetimi

- **Panelin son günü eksik:** 15.10.2026'da 630 koddan 574'ü var (`ADEL`–`GLYHO` arası 56 kod yok, `DSTKF` dahil). Son tam gün **14.10.2026**.
- `TRHOL` 02.09.2025'e kadar `trhol` kodundadır; büyük harfe çevrilip birleştirildi (Modül 4'ün bulgusu, doğrulandı). Getiri düzeltilmiş kapanıştan hesaplanır.
- Dolaşım değeri üç günde bütün hisselerde boştur (04.09.2024, 17.10.2025, 17.12.2025); bu günler plasebo tarihi olamaz.
- **Taban olay öncesinde de tedavi grubunda daha sık** (son 120 seans, hisse-gün): tedavi %3,1, kontrol %1,0; tek fiyattan kilit %0,9 ve %0,3.
- Açılış fiyatı ve sektör endeksi yok. `XBANK`/`XTUMY` kullanılmaz; banka sepeti sabit koddur.

**Görünmeyen sahiplik.** Modül 3'ün tabanıyla listelenen fonların 699 mlr TL'lik hissesinin 197'si okunuyor, 502'si okunmuyor. Piyasanın fiili dolaşımı
6.088 mlr TL'dir: okunmayan hisse dolaşıma oransal dağılsaydı her hisseye ortalama **%8,2** ek fon payı düşerdi. Tedavi grubunun görünen ortalaması %18,2.

| Okunmayan hisse nerede? | Görünen pay katsayısına etkisi |
|---|---|
| Bütün hisselere oransal | Katsayı değişmez; kontrol grubu da etkilenmiştir, toplam etki eksik ölçülür |
| Her hissede görünen payla orantılı | Pay başına etki ≈3,5 kat **büyük** görünür (699 / 197) |
| Tedavi hisselerinde bundan da yoğun | Şişme 3,5 katı aşar; üst sınır yok |
| Kontrol hisselerinde yoğun | Katsayı sıfıra yaklaşır, uçta **işaret değiştirir** |

Yön belirsizdir. Bu yüzden katsayı "fon sahipliğinin etkisi" değil, **"görünen payla ilişki"** diye yazılır. Sahiplik dosyasındaki 207 mlr TL'nin (listede olmayan
`TMV` hariç; yukarıdaki 197 ile farkın nedeni doğrulanmadı) 164'ü merkez hisselerde, yalnız 36'sı tedavi grubundadır.

## 4. Tasarım (kilitli)

**D1. Ana pencere:** 28.08 kapanışından 14.10 kapanışına, **33 seans**, tek pencere. Olaylar iç içe olduğu için ayrı ayrı test edilmez.
Başlangıç, ilk olayın öncesindeki temiz kapanıştır. Bitiş ekonomik değil, veri sınırıdır (panelin son tam günü); taban kilidinin çözülmesine en çok zamanı tanır.
Bedeli, karıştırıcıların da pencereye girmesidir; bunu D11'in 5. ve 6. koşusu sınar.

**D2. Evreler (yalnız betimleyici, test yok):** 31.08–08.09 düzenleme · 09.09–14.09 devir görüşmesi · 15.09–16.09 temerrüt · 17.09–14.10 tasfiye. Toplamları ana penceredir.

**D3. Tedavi:** X = 31.07.2026 görünen fon payı / fiili dolaşım, sürekli, **0,50'de kesilir**. Kesme yalnız `OZATD`'yi, yani yalnız merkez hisselerin girdiği koşuları
etkiler; ana örneklemin en yükseği 0,43'tür (`IEYHO`). Görünmeyen hissede X = 0, anlamı "görünen payı yok"tur. Raporlar 3–10 Ağustos'ta yayımlandı.

**D4. Merkez hisseler ana örneklemin dışında, ayrı tabloda (16):**
- Kurucularla aynı grupta: `TERA`, `TEHOL`, `TRHOL`, `PEKGY`, `MANAS`, `PRZMA`; `KTLEV`; `HEDEF`, `HDFGS`, `INFO`; `A1CAP`, `GLRYH`, `PRDGS`; `BULGS`.
- TLY'nin 31.07'deki ilk beş hissesi: `OZATD`, `DSTKF`, `TEHOL`, `PEKGY`, `TERA`.

Bu hisseler krizin kendisidir; ana sonuç, etkinin bunların **dışına** yayılıp yayılmadığını sorar. Payı %1'in altında ama dolaşımının en az %1'i görünen teminatta olan
`PASEU`, `EREGL`, `THYAO` da hem regresyondan hem eşleştirmeden çıkar.

**D5. Ana model.** Hisse kesiti, eşit ağırlık, HC3:

R_i = a + β·X_i + δ·Banka_i + γ'Z_i + e_i

- R: 33 seanslık toplam log getiri. Piyasa hareketini sabit ve beta alır; `xu100` çıkarılmaz (`DSTKF` endeksin içindeydi).
- Z (28.08'de bilinen, standartlaştırılmış): log dolaşım değeri, dolaşım oranı, log medyan hacim (60), getiri (son 20; önceki 100 seans), log oynaklık (60), Dimson betası (120).
- Örneklem: son 60 seansta hacimsiz gün ≤ %5, Z tam: 582 hisse, X ≥ %5 olan 16. Yeni halka arz olduğu için Z'si eksik `SVGYO` (%30) ve `METEN` (%23) dışarıdadır.
- Sonuç 10 puanlık fon payı farkı için yazılır.

**D6. Çıkarım: iki yöntem birlikte.** Her ikisi de 02.01.2024'ten sonra başlayan, 28.08.2026'yı aşmayan sahte olay pencereleriyle kıyaslanır.
- **(a) Kesit:** D5'in HC3 t'si, 627 plasebo penceresi.
- **(b) Eşleşen portföy:** tedavi (X ≥ %5) eksi en yakın 5 kontrolün günlük getiri farkı, eşit ağırlık; t = toplam fark / (Newey–West (5) günlük ss × √33). Oynaklık
  **pencerenin kendisinden** ölçülür, böylece kriz oynaklığı ve tedavi hisselerinin ortak hareketi paydaya girer. 211 plasebo penceresi, eşleşme her pencerenin başında.
- p = (1 + plasebo sayısı{t_s − ort(t_s) ≤ t_olay}) / (1 + pencere). Plasebo ortalaması pozitif olduğu için çıkarmak H1'i **zorlaştırır**.
- Pencereler çakışır, bağımsız blok yalnız ≈19'dur. p yalnız "%5'in altında / üstünde" diye okunur, daha küçük değer kanıt sayılmaz.
- X 31.07.2026'da ölçülüp geçmişe uygulanır. Geçmiş ayların portföy raporları elde olmadığı için gerçek zamanlı plasebo kurulamaz; dağılım yıllara göre ayrı da verilir.

**D7. Tek birincil hipotez, H1: β < 0.** (a) ve (b) ikisi birden %5'in altındaysa "görünen fon payı yüksek hisseler daha çok düştü"; yalnız biri altındaysa
"yönteme bağlı"; hiçbiri değilse "ayrışma gösterilemedi". Çoklu test düzeltmesi gerekmez: başka test yok.

**D8. Bankalar (betimleyici, test değil).** Medyan günlük hacmi ≥ 100 mn TL olan dokuz banka: `AKBNK`, `ALBRK`, `GARAN`, `HALKB`, `ISCTR`, `SKBNK`, `TSKB`, `VAKBN`, `YKBNK`.
Ham getiri, δ ve merkezlenmemiş plasebo dağılımındaki yeri verilir; evreler ayrı gösterilir. Büyüklük eğimi de betimleyicidir.

**D9. Dil.** Paralel eğilim **tutmuyor** (bölüm 5). DiD sonucu nedensel dille yazılmaz. Olay öncesi yükselişin geri verilmesi rakip açıklama olarak her sonuçta yazılır.

**D10. Taban kilidi.** Kilit: gün içi en düşük = en yüksek ve getiri ≤ −%9,45. Her grup için taban günü, kilit günü ve **14.10'da hâlâ kilitli** hisse sayısı verilir.
Eksik ölçüm yalnız 14.10'da kilitli hissede vardır; pencere içinde çözülen kilit toplam getiriyi bozmaz. β'ya "alt sınır" ancak 14.10'da kilitli kontrol hissesi yoksa denir.

**D11. Sağlamlık (on bir koşu, ekleme yok).** Belirtilmeyen her şey D5 ile aynıdır; her koşuda tedavi sayısı yazılır.

| # | Koşu | Tanım |
|---|---|---|
| 1 | Merkez dahil | Yalnız teminat hisseleri dışarıda |
| 2 | Sermaye paydası | X = görünen pay / sermaye, kesme yok |
| 3 | İkili tedavi | X yerine 1{X ≥ %5}; %1–%5 arası çıkar |
| 4 | Bir kurucu dışarıda | Tera, Bulls, Atlas, Pardus: en büyük tutanı o kurucu olan ve payı ≥ %1 olan hisseler çıkar; dört koşu, aralık. Atlas koşusu `IEYHO`'yu da çıkarır |
| 5 | Kısa pencere | 28.08–16.09, 13 seans |
| 6 | Çekirdek pencere | 14.09–30.09, 12 seans: temerrüt ve tasfiye, endeks değişikliğinin yürürlüğünden önce; Z 28.08'de kalır |
| 7 | 31.08 portföyü | "post-hoc yayım" etiketli |
| 8 | Teminat eklenmiş X | min(pay + teminat payı, 0,50); çift sayabilir, üst uç; teminat hisseleri geri girer |
| 9 | Medyan regresyon | Kendi plasebo dağılımıyla |
| 10 | Geri dönüş sınaması | Z'ye m20², m120² ve önceki 130 seansın getirisi (250–120) eklenir; ayrıca (b), m20 ve m120 farkı ≤ 0,5 ss olan komşularla tekrarlanır, komşusu kalmayan hisse düşer |
| 11 | Kilit, en kötü durum | 14.10'da kilitli kontrollerin getirisi örneklemin en düşüğüne eşitlenir |

"Sağlam": 1–11'in hepsinde işaret negatif **ve** 2, 3, 6 ve 10'da istatistik kendi merkezlenmiş plasebo dağılımının alt %10'unda. Aksi halde "tanıma bağlı" yazılır ve bozan koşu adıyla verilir.

**D12. Fon akımı (ikincil, betimleyici).** Listede olmayan 135 para piyasası fonu (44 kurucu, Eylül başında 3,05 trn TL).
ln(pay₁₄.₁₀ / pay₂₈.₀₈) = a + b₁·yıllık getiri + b₂·özel kredi payı + b₃·ters repo ve benzeri payı + b₄·log yatırımcı başına büyüklük + b₅·log büyüklük + e.
Açıklayıcılar `module1_ppf_scores.csv`'den (1 Eylül kesimli; `R_fon`, `ozel_kredi`, `karsi_taraf`, `kisi_basi`, `aum_kesim`), standartlaştırılmış; bağımlı değişken 1. ve 99.
yüzdelikte kesilir; hatalar kurucu kümeli. Aynı regresyon 28.08'de biten önceki 33 seansta kıyas olarak koşulur.
- Yatırımcı başına büyüklük kurumsal payın vekilidir: 5 Eylül stopajı kurumları çıkmaya iter, güven kaybından ayrılamaz.
- Para piyasası fonunun fiyatı neredeyse hiç düşmez. Chen–Goldstein–Jiang'ın kötü performansa duyarlılık testi bu yüzden kurulamaz; yalnız özellik duyarlılığı ölçülür.

**D13. GARCH(1,1)** yalnız ekte, `xu100` için tek grafik; sonuca girmez.

### Kilit ekleri (olay sonrası fiyat okunmadan önce yazıldı)

- **E1. Güç dili.** H1 kabul edilmezse sonuç "ayrışma gösterilemedi" diye, nokta tahmin ve yakalanabilen en küçük etkiyle (kesit 8–10, eşleşen portföy ≈20 log puan)
  birlikte yazılır. "Etki yok" veya "yayılmadı" yazılmaz.
- **E2. Sonuç sırası.** Önce D7 etiketi ve iki yöntemin sayıları, sonra "sağlam / tanıma bağlı" ve bozan koşular, sonra merkez hisseler, bankalar, evreler, fon akımı.
  Merkez hisselerin düşüşü ana sonucun yerine geçmez.
- **E3. Tek hisse tanısı.** 16 tedavi hissesi tek tek çıkarılınca β aralığı verilir (`IEYHO` ayrıca). "Sağlam" kuralına girmez.
- **E4. Uygulama ayrıntıları.**
  - Her koşu kendi tanımıyla kurulan plasebo dağılımıyla kıyaslanır; istatistik HC3 t'sidir. Medyan regresyonda (9) standart hata yoktur, istatistik β'nın kendisidir.
  - 6. koşu: Z ile pencere arasında 11 seans vardır; plasebo pencereleri de aynı boşlukla kurulur.
  - 7. koşu: teminat kuralı Ağustos dosyasıyla yeniden uygulanır, merkez listesi değişmez. 8. koşuda yalnız merkez dışarıdadır.
  - 10. koşu iki istatistik verir (kesit ve dar komşulu portföy); "sağlam" için ikisi de alt %10'da olmalıdır. 250 seansı olmayan hisse düşer.
  - 11. koşu: kural plasebo pencerelerine de uygulanır.
  - 14.10'da fiyatı olmayan hisse örneklemden düşer ve adıyla yazılır; pencere içi hacimsiz gün son fiyatla taşınır.
  - Portföy plasebosu üç seansta bir, kesit plasebosu her seansta kurulur. Medyan regresyon ve (4) süre nedeniyle üç seansta bir.

## 5. Olay öncesi bulgular

**Paralel eğilim tutmuyor.** Görünen payı yüksek hisseler krizden önce kontrollerden hızlı yükseldi (Z aynı biçimde kontrol edilmiş):

| | β | 10 puanlık pay farkı | HC3 t |
|---|---:|---:|---:|
| Son 33 seans (28.08'e kadar) | +0,81 | +8,1 log puan | 2,6 |
| 627 plasebo penceresinin ortalaması | +0,33 | +3,3 | 0,8 |

- Plasebo ortalaması yıldan yıla artıyor: 2024 +0,09, 2025 +0,36, 2026 +0,70. Nedenlerden biri mekaniktir: X 31.07.2026'da ölçülür ve o güne kadar yükselen veya biriktirilen hisseleri seçer.
- Son 60 seansın birikimli katsayısı −1. günde +1,38'e çıkıyor; 26–31 seans kala plasebo bandının üstünde, sonunda üst sınırına yakın (1,42). Bandın kendisi de aynı seçim yüzünden yukarı kaymıştır.
- 28 Ağustos'tan önceki son beş seansta gerileme yok (1,08 → 1,38): olay öncesi sızıntıya işaret eden bir düşüş görünmüyor.

**Genel düşüş tek başına negatif β üretmedi.** `xu100`'ün %5'ten fazla düştüğü 109 plasebo penceresinde ortalama β +0,36, en düşük t −0,97; %10'dan fazla düştüğü 35 pencerede hiçbir t
negatif değil. Bu pencereler birkaç döneme kümelidir (2024 yazı, Mart 2025, Şubat 2026).

**Sıradan t-testi kullanılamaz.** Olay olmayan pencerelerde |t| > 1,96 oranı %5 olmalıyken fon payında **%14**, bankalarda **%43**. Banka testi bu yüzden birincil değildir.

**Eşleşme dengesi** (standartlaştırılmış ortalama fark, hedef < 0,25; 543 kontrol, 67'si eşleşti)

| | Dolaşım değeri | Dolaşım oranı | Hacim | Getiri 20 | Getiri 120 | Oynaklık | Beta |
|---|---:|---:|---:|---:|---:|---:|---:|
| Önce | 0,49 | −0,46 | 0,66 | 0,37 | 0,68 | 0,54 | −0,38 |
| Sonra | 0,14 | 0,07 | 0,18 | 0,13 | **0,32** | 0,21 | −0,21 |

Geçmiş getiri hedefi tutmuyor; fark en çok `BIGEN` (+2,55 log) ve `ANELE`'den (+2,15) gelir. Komşu sayısı veya kovaryat dengeyi tutturmak için değiştirilmedi; D11'in 10. koşusu bunu sınar.

**Tedavi grubu az sayıda kurucuya bağlı** (16 hissede en büyük tutan): Bulls 7, Atlas 4, Tera 4, Pardus 1. Etkin gözlem sayısı 16'dan azdır.

**Güç** (plasebo dağılımından, %80 güç, tek yön %5)

| | Plasebo ss | Yakalanabilen en küçük etki |
|---|---:|---|
| (a) Kesit, 33 seans | β 0,40 | 10 puanlık pay farkı için **−8 ile −10 log puan** |
| (b) Eşleşen portföy, 33 seans | 0,081 | grup farkı **≈ −20 log puan** |
| Kesit, çekirdek pencere (12 seans) | β 0,19 | 10 puanlık fark için −4 ile −5 log puan |
| Bankalar, 33 seans (betimleyici) | 0,10 | +20 ile +25 log puan |

H1 ancak büyük bir etkiyi yakalar; iki yöntem birden istendiği için birleşik güç daha düşüktür. Bankalarda fark görünmezse "bankalar ayrışmadı" yazılamaz.

## 6. Kabul denetimleri (Aşama 2)

1. `module5_design.json` aynı kodla yeniden üretilir; olay sonrası fiyatlar rastgele bozulunca X, Z, eşleşme ve plasebo değişmez.
2. Evre getirilerinin toplamı ana pencereye eşittir (1e-9).
3. Olay penceresinde sermaye işlemi olan hisselerde düzeltilmiş getiri limit içindedir; |günlük getiri| > %10,2 olan satırlar listelenir.
4. Katsayı ve HC3 t'si bağımsız ikinci bir uygulamayla aynıdır (olay öncesi pencerede denendi: 0,8186 ve 2,626, aynı; teminat kuralından önceki örneklem, son örneklemde 0,8149 ve 2,595).
5. Bilinen etki eklenen sentetik veride β geri gelir; etkisiz veride ret oranı %5 civarındadır.

## 7. Şerhler

- Hacim ve fiyat fonların kendi işlemlerini içerir; Z tamamen dışsal değildir.
- Ölçülen şey tasfiye, soruşturma, endeksten çıkarılma, işlem yasağı ve güven kaybının toplamıdır; satış baskısı ayrıştırılmaz.
- Örneklem kurucuları krizden sonra belirlenen SPK listesinden gelir; pay verisi öncedendir, evren değildir.
- Sektör bilgisi yok. Tedavi hisseleri aynı sektörlerde toplanıyorsa sektör şoku β'ya karışır.
- Atlas'ın ortaklık yapısı doğrulanamadı; `IEYHO`'nun aynı gruptan olduğu gösterilemediği için tedavi grubunda kaldı ve ana örneklemin en yüksek paylı hissesidir.
- Fiili dolaşım paydası `OZATD`'de fon payını dışlıyor görünüyor. Aynı sorunun diğer hisselerde olup olmadığı bağımsız veriyle denetlenmedi; 2. koşu bu paydayı kullanmaz.

## 8. Tasarım itirazları (Neon High, 25.12.2026)

| # | İtiraz | Karar |
|---|---|---|
| 1 | Plasebo, 2026 payını geçmişe uyguluyor; 2024'te tedavinin 10'u var | **Kısmen.** Geçmiş portföy raporları elde yok. Tek başına karar verdirmiyor: ikinci yöntem şart koşuldu, yıllık dağılım eklendi |
| 2 | 19 blokla %2,5 kuyruğu çözülemez; ortalama çıkarmak H2'yi gevşetiyor; kriz oynaklığı | **Kabul.** H2 testten çıktı, Holm kalktı; (b) pencerenin kendi oynaklığıyla ölçeklenir |
| 3 | Geri dönüş doğrusal değil; "bandın içinde" notu yanıltıcı | **Kabul.** 10. koşu eklendi, not düzeltildi |
| 4 | Bitiş veri sınırı; tek pencereye çok olay yığılıyor | **Kısmen.** Çekirdek pencere (14–30 Eylül) eklendi ve "sağlam" kuralına girdi. Ana pencere değişmedi: temiz başlangıç ve kilit için uzunluk gerekiyor |
| 5 | "En çok 3,4 kat" yanlış, örnekler ana örneklemde değil, işaret dönebilir | **Kabul.** Tablo düzeltildi |
| 6 | Newey–West paydası; eşleşme ve oynaklık aynı 120 günde | **Kabul.** Payda düzeltildi, dağılım örneklem dışı ölçüldü (MDE 19 → 20) |
| 7 | "Alt sınır" yalnız son günde kilitli hisse için geçerli | **Kabul.** D10 yeniden yazıldı, en kötü durum koşusu eklendi. Tobit reddedildi: normal dağılım varsayımı ister |
| 8 | Merkez dışlanınca tutarın %79'u gidiyor; 0,50 kesmesi boşta; payda hatası | **Kısmen.** Merkez dahil koşu ve sermaye paydası var, ikincisi "sağlam" kuralına girdi. Ana soru yayılma olduğu için merkez dışarıda kaldı |
| 9 | Banka testi zayıf, sığ bankalar eşit ağırlıkta | **Kabul.** Betimleyiciye alındı; hacim eşiği `ICBCT`, `KLNMA`, `QNBTR`'yi çıkardı |
| 10 | Koşuların tanımı eksik | **Kabul.** D6, D7, D11, D12 formül ve çelişki kuralıyla yazıldı |
| 11 | Ölçekleme dışlananları içeriyor; normal MDE; çakışan bant | **Kabul.** Üçü de düzeltildi. Regresyonda X katsayısı ölçeklemeden etkilenmez, yalnız eşleştirme etkilendi |
| 12 | Durgun hissede −∞; `EREGL`, `THYAO` iki modelde farklı | **Kabul.** İkisi de düzeltildi |

## 9. Sonuçlar

Getiriler toplam log getiridir: −1,00 log, fiyatta %63 düşüş demektir. Bütün pencereler 28.08.2026 kapanışından başlar (6. koşu hariç).

### 9.1 Ana sonuç (D7)

**Görünen fon payı yüksek hisseler daha çok düştü.** İki yöntem de %5'in altındadır.

| | Tahmin | t | p | Plasebo ortalaması / ss |
|---|---:|---:|---|---:|
| (a) Kesit: 10 puanlık fon payı farkı | **−45,9 log puan** (β −4,59) | −6,8 | < %5 | +3,3 / 4,0 |
| (b) Tedavi eksi eşleşen kontrol | **−101,7 log puan** | −4,5 | < %5 | +5,4 / 8,1 |

- Örneklem 582 hisse, 16'sı tedavi. Hiçbir plasebo penceresi bu kadar düşük t vermedi; pencereler çakıştığı için p bundan daha küçük diye okunmaz.
- Tedavi hisseleri ortalama −1,37 log (medyan hisse −%74), eşleşen kontroller −0,36, bütün kontroller −0,35 (medyan hisse −%25), BIST 100 −0,19.
- Tahmin, yakalanabilen en küçük etkinin (kesit 8–10, portföy ≈20 log puan) çok üstündedir.
- **Büyüklük sayısı üst taraftan şüphelidir.** X, SPK listesindeki fonların hissesinin yalnız %28'ini görür; liste dışı fonların payı X'e girmez.
  Okunmayan kısım görünenle orantılıysa pay başına etki ≈3,5 kat büyük görünür, tedavi
  hisselerinde daha yoğunsa bunun da üstünde; kontrollerde yoğunsa işaret bile değişebilir (bölüm 3). −45,9 "fon payının etkisi" değildir.
- **Rakip açıklama:** bu hisseler krizden önce kontrollerden hızlı yükselmişti (bölüm 5). Sonuç fon satışıyla da, yükselişin geri verilmesiyle de uyumludur.
  10. koşu geçmiş yükselişi daha sıkı kontrol edince kesit katsayısı −45,9'dan −38,9'a iner. Dar komşulu portföyde fark −93,9'dur; aynı 12 hissede ana eşleştirme −91,8 verir,
  yani sıkı eşleştirme farkı küçültmüyor. En hızlı yükselen `BIGEN` ve `ANELE` bu koşuda komşu bulamayıp düşer.
  **Doğrusal olmayan kontrol tahmini daha çok küçültüyor** (kilit sonrası, kural dışı): 20, 120 ve 250 seanslık getirilerin karesi ve küpü eklenince β −3,04 (p %3). Denetçinin en
  yüklü modelinde −2,7'ye iner ve p %9 olur. İşaret hep negatif; geri verme farkın bir bölümünü açıklayabilir.
- **Zamanlama: farkın çoğu 17 Eylül sonrası, ama öncesi boş değil.** Birikimli β 16 Eylül'de −0,29, 18 Eylül'de −0,84 (toplamın %18'i), 30 Eylül'de −2,53. Eşleşen portföyde fark
  16 Eylül'de −15,6 log puandır (toplamın %15'i). β'nın %82'si, 21–22 Eylül'deki endeksten çıkarma haberini de içeren günlerde birikmiştir. Günlük taban sınırı düşüşü günlere yaydığı
  için bu yol haberlerin fiyatlanma hızını göstermez.
- **Etki tek tip değil, tedaviye özgü de değil.** 16 hissenin 12'si değerinin yarısından fazlasını kaybetti (543 kontrolün 55'i); örneklemin en çok düşen 20 hissesinin 8'i tedavi grubunda. 16 hissenin hepsi kontrol medyanının altında; en yakınları `YUNSA` (−0,33) ve `KONKA` (−0,38). Kalan 12 hissede görünen fon payı yok veya %5'in altında; `ODINE` ve `GUNDG` hepsinden çok düştü (%95'ten fazla).

### 9.2 Sağlamlık (D11): sağlam

Bütün koşularda işaret negatif; 2, 3, 6 ve 10 kendi plasebo dağılımının alt %10'unda. Bozan koşu yok.
Etiket kilitli kuralın çıktısıdır: ilişkinin tanım değişikliklerine dayandığını söyler. Nedensel olduğunu veya görünmeyen sahiplikten etkilenmediğini söylemez.

| Koşu | β / fark | İstatistik | p | Tedavi | N |
|---|---:|---:|---:|---:|---:|
| 1 merkez dahil | −4,17 | −7,3 | < %5 | 23 | 598 |
| **2 sermaye paydası** | −12,49 | −5,7 | < %5 | 5 | 582 |
| **3 ikili tedavi** | −0,88 | −4,8 | < %5 | 16 | 559 |
| 4 Tera dışarıda | −3,92 | −4,6 | < %5 | 12 | 572 |
| 4 Bulls dışarıda | −4,23 | −6,0 | < %5 | 9 | 569 |
| 4 Atlas dışarıda | −5,79 | −7,9 | < %5 | 12 | 576 |
| 4 Pardus dışarıda | −4,69 | −6,6 | < %5 | 15 | 578 |
| 5 kısa pencere | −0,29 | −0,8 | %19 | 16 | 582 |
| **6 çekirdek pencere** | −2,46 | −7,0 | < %5 | 16 | 582 |
| 7 31.08 portföyü (post-hoc yayım) | −4,12 | −7,9 | < %5 | 23 | 583 |
| 8 teminat eklenmiş | −4,45 | −6,6 | < %5 | 17 | 585 |
| 9 medyan regresyon | −5,37 | = β | < %5 | 16 | 582 |
| **10a geri dönüş, kesit** | −3,89 | −4,5 | < %5 | 15 | 566 |
| **10b geri dönüş, dar komşu** | −0,94 | −4,9 | < %5 | 12 | 530 |
| 11 kilit en kötü durum | −4,53 | −6,7 | < %5 | 16 | 582 |

Kalın satırlar "sağlam" kuralının plasebo şartına girer. 3. ve 10b satırlarında birim grup farkıdır, diğerlerinde β'dır. N, 10b'de yalnız kontrol havuzudur.

- **5. koşu ayrı okunmalı:** 16 Eylül'e kadar kesit katsayısı plasebodan ayrışmıyor (p %19). Eşleşen portföy aynı pencerede ayrışıyor: −15,6 log puan, t −3,7, p %3 (kilit sonrası tanı).
  Yani ilk 13 seansın sonucu **yönteme bağlıdır**. Kesit yüksek paylı hisselere ağırlık verir; ilk 13 seansta düşenler çoğunlukla payı daha düşük hisselerdi.
- **Sonuç iki kurucunun hisselerinde yoğun** (kural dışı): eşleşen fark Tera −1,78 (4 hisse), Bulls −0,91 (7), Atlas −0,69 (4), Pardus −0,06 (1). 4. koşu kurucuları tek tek çıkarır.
  Tera ve Bulls birlikte çıkınca β −3,00, t −1,5, p %14; 5 tedavi hissesi kalır. Bu örneklemde ayrışma gösterilemedi, ama 5 hisseyle güç de düşüktür.
- 2. koşuda payda sermaye olduğu için β'nın ölçeği farklıdır; %5'i geçen hisse yalnız 5'tir.
- **Tek hisse tanısı (kural dışı):** 16 tedavi hissesi tek tek çıkarılınca β −5,04 (`ISKPL` çıkınca) ile −4,39 (`ALKLC` çıkınca) arasında kalıyor. `IEYHO` çıkınca −4,77.
- **Bozuk seri tanısı (kilitten sonra, kural dışı):** Modül 4 panelde üç düzeltilmemiş gün buldu: `POLHO` 16.09.2025 (+%319), `QNBFK` 02.12.2024 (−%50), `QNBTR` 03.09.2025
  (−%26). Üçü de kontrol hissesidir; ana pencereye değil, bazı plasebo pencerelerine ve 10a'nın 250 seanslık getirisine girerler. Çıkarılınca β −4,59, portföy farkı −1,02,
  10a −3,89; üçü de %5'in altında kalıyor. Kilitli örneklem değiştirilmedi.
- **İtirazlardan doğan tanılar (kural dışı):**
  - Portföyde ham fark da (ölçeklenmemiş) %5'in altında; en düşük plasebo farkı −0,11. Newey–West gecikmesi 10 veya 15 olunca t −4,2 ve −4,4.
  - Yalnız en az 15 tedavi hissesi olan plasebo pencereleriyle (172 kesit penceresi) iki yöntem de %5'in altında.
  - 14.10'da kilitli `BINBN` (payı %1,2, bu yüzden 11. koşunun kontrol tanımına girmiyor) da en kötü getiriye eşitlenince β −4,54.

### 9.3 Merkez hisseler (ana sonuca girmez)

| Hisse | Görünen pay | 31.08–08.09 | 09–14.09 | 15–16.09 | 17.09–14.10 | Toplam | Taban günü | Kilit günü | 14.10 kilitli |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `PEKGY` | %39,6 | −0,50 | +0,09 | −0,11 | −2,08 | −2,58 | 25 | 21 |  |
| `KTLEV` | %0,0 | −0,69 | −0,02 | −0,21 | −1,35 | −2,27 | 24 | 13 |  |
| `OZATD` | %207,1 | −0,06 | +0,06 | −0,07 | −2,10 | −2,17 | 21 | 20 | evet |
| `MANAS` | %8,3 | +0,17 | −0,14 | −0,13 | −2,02 | −2,12 | 20 | 18 |  |
| `PRZMA` | %0,0 | −0,05 | −0,19 | −0,12 | −1,65 | −2,01 | 18 | 15 |  |
| `TEHOL` | %38,1 | +0,26 | +0,04 | −0,12 | −2,10 | −1,92 | 21 | 20 | evet |
| `TERA` | %21,8 | +0,05 | +0,10 | −0,07 | −2,00 | −1,91 | 20 | 20 | evet |
| `DSTKF` | %18,7 | +0,22 | +0,06 | −0,06 | −2,10 | −1,88 | 21 | 20 | evet |
| `TRHOL` | %38,9 | +0,19 | +0,15 | −0,07 | −2,10 | −1,83 | 21 | 20 | evet |
| `HEDEF` | %1,3 | −0,74 | −0,42 | −0,21 | −0,27 | −1,64 | 23 | 18 |  |
| `BULGS` | %0,0 | −0,04 | −0,02 | −0,15 | −0,82 | −1,04 | 9 | 3 |  |
| `INFO` | %0,2 | −0,35 | −0,04 | −0,01 | −0,57 | −0,98 | 9 | 6 |  |
| `A1CAP` | %0,2 | −0,14 | −0,06 | −0,08 | −0,48 | −0,77 | 3 | 1 |  |
| `PRDGS` | %0,0 | −0,16 | −0,05 | −0,14 | −0,37 | −0,71 | 4 | 2 |  |
| `GLRYH` | %0,5 | −0,14 | −0,01 | −0,13 | −0,36 | −0,63 | 3 | 0 |  |
| `HDFGS` | %0,0 | −0,05 | −0,16 | −0,09 | −0,14 | −0,44 | 7 | 5 |  |

`OZATD`'nin payı %100'ü aşıyor, çünkü fiili dolaşım paydası fon payını dışlıyor görünüyor (bölüm 7). Son gün kilitli hisselerin gerçek kaybı ölçülenden büyük olabilir.

### 9.4 Bankalar (betimleyici, test değil)

- Dokuz bankanın ortalaması **−0,07 log**, medyanı −0,03; kontrollerde ortalama −0,35. Kovaryatlar tutulunca fark δ = **+0,24 log**.
- Bu fark plasebo dağılımında katsayıya göre %97'lik, t'ye göre %93'lük dilimdedir: yüksek ama olağan pencerelerde de görülen bir değer. Fark, güç tablosundaki +20 ile +25 log puanlık sınırdadır.
- Aralık geniş: `VAKBN` +0,02, `ISCTR` +0,02, `SKBNK` −0,27. Temerrüt günlerinde bankalar da ortalama −0,10 düştü; ayrışma 17 Eylül'den sonra (+0,02'ye karşı −0,22) oluştu.
- Büyüklük eğimi ayrışmıyor: 1 ss büyük dolaşım değeri için +0,02 (t 0,6).

### 9.5 Evreler (betimleyici, ortalama log getiri)

| Grup (hisse) | 31.08–08.09 | 09–14.09 | 15–16.09 | 17.09–14.10 | Toplam |
|---|---:|---:|---:|---:|---:|
| Tedavi (16) | −0,13 | −0,04 | −0,13 | −1,07 | −1,37 |
| Eşleşen kontrol (80 eşleşme, 67 hisse) | −0,05 | −0,04 | −0,06 | −0,21 | −0,36 |
| Ara, %1–5 pay (23) | −0,14 | −0,03 | −0,10 | −0,35 | −0,62 |
| Bütün kontroller (543) | −0,03 | −0,02 | −0,08 | −0,22 | −0,35 |
| Merkez (16) | −0,13 | −0,04 | −0,11 | −1,28 | −1,56 |
| Bankalar (9) | +0,04 | −0,04 | −0,10 | +0,02 | −0,07 |
| BIST 100 | −0,02 | −0,01 | −0,08 | −0,08 | −0,19 |
| β | −0,05 | −0,02 | −0,23 | −4,31 | −4,59 |

β'nın −4,59'unun −4,31'i tasfiye evresinden gelir. Ayrışmanın tarihi 17 Eylül'deki kapatmalarla örtüşüyor; aynı günlerde Fed kararı, endeks değişikliği ve işlem yasakları da var.

### 9.6 Taban kilidi (D10)

| Grup | Taban (hisse-gün) | Kilit (hisse-gün) | 14.10 tabanda | 14.10 kilitli |
|---|---:|---:|---:|---:|
| Tedavi | %37,3 | %25,6 | 6 | 3: `ALKLC`, `BIGEN`, `IEYHO` |
| Eşleşen kontrol | %6,2 | %2,6 | 1 | 0 |
| Ara, %1–5 pay | %14,5 | %6,3 | 3 | 1: `BINBN` |
| Bütün kontroller | %4,7 | %1,8 | 16 | 2: `GRTHO`, `RALYH` |
| Merkez | %47,2 | %38,3 | 8 | 5: `DSTKF`, `OZATD`, `TEHOL`, `TERA`, `TRHOL` |
| Bankalar | %0,0 | %0,0 | 0 | 0 |

Son gün iki kontrol hissesi de (`GRTHO`, `RALYH`) kilitli olduğu için β'ya **"alt sınır" denmez**. En kötü durum koşusu (11) sonucu değiştirmiyor.
`ALVES` (kontrol) son gün tek fiyattan −%9,2 ile kapandı. Fiyat adımı yuvarlaması yüzünden −%9,45 eşiğine takılmaz ve tabloda kilitli sayılmaz; aynı nedenle kilit günü
`ALVES`, `USAK` ve `INFO`'da dörder, `HDFGS`'de bir gün eksik sayılır. Eşik kilitli olduğu için değiştirilmedi; denetçinin hesabında `ALVES` de en kötü getiriye eşitlenince β −4,59.

### 9.7 Fon akımı (D12, betimleyici)

- 135 fondan 28.08–14.10 arasında net **688 mlr TL (%22) çıktı**; 121 fonda net çıkış var, medyan fonun pay sayısı %26 azaldı. Önceki 33 seansta net giriş +246 mlr TL (+%9) idi.
  Başlangıç 28.08'de 3,15 trn TL'dir; D12'deki 3,05 trn TL 1 Eylül değeridir. SPK listesindeki 13 fon örneklemde yoktur.

| 1 ss artışla ilişkili ln(pay) değişimi | Kriz | t | Önceki 33 seans | t |
|---|---:|---:|---:|---:|
| Yatırımcı başına büyüklük (log) | **−0,27** | −4,1 | −0,03 | −0,5 |
| Ters repo ve benzeri payı | −0,13 | −1,8 | +0,02 | 0,3 |
| Yıllık getiri | +0,12 | 2,2 | −0,04 | −2,4 |
| Büyüklük (log) | +0,10 | 1,7 | +0,07 | 1,2 |
| Özel kredi payı | +0,01 | 0,1 | +0,02 | 0,6 |

- Çıkış, yatırımcı başına tutarı büyük fonlarda yoğun. Kurumsal çıkışla uyumlu; 5 Eylül stopajı ile güven kaybı ayrılamıyor.
- Özel kredi payı yüksek fonlardan daha çok çıkıldığı gösterilemedi. R² 0,20; beş katsayı için çoklu test düzeltmesi yapılmadı.
- Açıklayıcılar iki pencerede de 1 Eylül kesimlidir; önceki pencere için bu ileri bakıştır. O sütun yalnız kabaca kıyas içindir, özellikle getiri katsayısının işaret değiştirmesi yorumlanmaz.

### 9.8 Sunumla çapraz kontrol (12. slayt)

| | Slayt | Panel |
|---|---:|---:|
| BIST 100, 16 Eylül | −%5,54; 13.123 | −%5,54; 13.122,58 |
| BIST 100, 17 Eylül | +%2,95 | +%2,95 |
| BIST 100, Eylül | −%16,65 | −%16,65 |
| Bankacılık endeksi, 17 Eylül | +%8,88 | dokuz bankalık sepet: +%9,0 |
| BIST 30, Eylül | −%9,8 | ilk 30 hisse sepeti: −%18,7; merkez hisseler çıkınca −%11,7 |
| BIST Tüm-100, Eylül | ≈ −%35 | dolaşımda ilk 100 dışı sepet: −%30,6 |

BIST 100 satırları birebir tutuyor. Son üç satırda panelde endeks yok; sepetler 28.08 dolaşım değeriyle ağırlıklıdır, endeks üyeliği ve ağırlık tavanı bilinmez. BIST 30 ile Tüm-100
bu yüzden **doğrulanmış sayılmaz**, çelişki de gösterilmiş değildir.

### Ek: BIST 100 oynaklığı (D13)

![BIST 100 GARCH(1,1) oynaklığı](data/processed/module5_garch.svg)

GARCH(1,1), varyans hedefli, parametreler 28.08'e kadarki veriden (α 0,13; β 0,78). Yıllık koşullu oynaklık 28 Ağustos'ta %20, 17 Eylül'de %41, 14 Ekim'de %24. Sonuca girmez.

## 10. Kabul denetimi sonuçları

| Denetim | Sonuç | Ayrıntı |
|---|---|---|
| 1. Yeniden üretim ve bozma | geçti | X, Z, eşleşme ve plasebo tasarım dosyalarıyla aynı; olay sonrası fiyat bozulunca değişmiyor |
| 2. Evre toplamı | geçti | en büyük fark 2e-16 |
| 3. Sermaye işlemi ve limit | geçti | 34 işlem, hiçbiri tedavi hissesinde değil; günlük getirisi %10,2'yi aşan satır 0 |
| 4. Bağımsız regresyon | geçti | β ve t aynı (1e-9) |
| 5. Sentetik etki | geçti | eklenen −1,0 geri geldi; çakışmayan pencerelerde etkisiz ret oranı kesitte %6,2, portföyde %5,2 |

**5. denetim iki kez değişti; ikisi de sonuç görüldükten sonradır ve hiçbir sonuç sayısını değiştirmedi.** İlk sürüm D6 kuralının kendi ret oranını ölçtü (%0,5). İkincisi her veride %5 veren
bir totolojiydi (itiraz 6). Şimdiki sürüm her plasebo penceresini kendisiyle çakışmayan pencerelerin dağılımına ve ortalamasına göre sınar.
Kilitli metin "%5 civarı" bekliyordu; D6 kuralının kendisi bunu **tutmaz, daha tutucudur**: ret oranı olağan pencerelerde %0,5, X olay penceresinde hisseler arasında rastgele dağıtılınca
%0,05 (2.000 dağıtımın en düşük t'si −2,9; denetçinin başka tohumlarında oran %0,05–%0,6, en düşük t −2,7 ile −3,9; gerçek t −6,8). Tutuculuk H1'i bulmayı zorlaştırır, yanlış alarmı artırmaz.

## 11. Sonuç itirazları (Neon High, 25.12.2026)

Her sayısal iddia dosyadan yeniden hesaplandı.

| # | İtiraz | Karar |
|---|---|---|
| 1 | Fon hissesinin %72'si okunmuyor; büyüklük şişebilir, işaret dönebilir | **Kabul.** Şerh 9.1'e taşındı. Temmuz–Ağustos farkını modele eklemek reddedildi: Ağustos raporları olaydan sonra yayımlandı, bunu 7. koşu ayrı sınıyor |
| 2 | Balonun çözülmesi, kredili satış ve endeksten çıkarma elenemiyor; fonla ilgisiz görünen hisseler de çöktü | **Kısmen.** Günlük β yolu ve en çok düşen 20 hissenin dökümü eklendi. 250 seanslık getiri, kurala girmeyen tanı olarak eklendi (bölüm 12). Endeks kuklası eklenmedi: üyelik listesi veride yok. Açık risk |
| 3 | Plasebo yıllara göre kayıyor; HC3 kurucu içi ortak şoku görmüyor | **Kısmen.** ≥15 tedavili pencerelerle sonuç aynı. Ortak şok (b)'nin paydasına giriyor. Dört kurucuyla küme çıkarımı güvenilir değil |
| 4 | Taban kilidi Newey–West paydasını küçültebilir | **Sınandı.** Ham farkın plasebosu ve gecikme 10/15 eklendi; sonuç değişmiyor |
| 5 | 5. koşu %19 iken "sağlam" denmesi | **Kısmen.** Kural sonuçtan önce kilitlendi, etiket değişmez. Neyi söylemediği etiketin yanına yazıldı; kısa pencerenin sonucu 9.2'de "yönteme bağlı" diye verildi |
| 6 | 5. denetim totolojik | **Kabul.** Ölçü her veride %5 veriyordu. Çakışmayan pencerelerden kurulan dağılımla değiştirildi (bölüm 10) |
| 7 | 10b'de 250 seans kuralı uygulanmamış; düşen hisseler yazılmamış | **Kabul.** Kural uygulandı: `ARFYE` düştü, fark −0,87 → −0,94, p yine %5'in altında. Aynı hisselerde kıyas eklendi |
| 8 | "Eşleşen kontrol (67)" satırı 80 eşleşmenin ortalaması | **Kabul.** Etiket düzeltildi |
| 9 | Fon akımında ileri bakış; gri fonlar gizlice dışarıda; 3,05 / 3,15 trn | **Kısmen.** İleri bakış şerhi ve tarih farkı yazıldı. Gri iddiası **yanlış**: dosyada `gri` = 1 satır yok, anılan dört fon (`KHP`, `SPP`, `MT2`, `BIP`) örneklemde |
| 10 | 23 "ara" hisse tablolarda yok, kilitli `BINBN` yazılmamış | **Kabul.** Satır ve tanı eklendi |
| 11 | Regresyonda ölçek, fiyat taşıma, medyan çözücünün yakınsaması | **Kısmen.** Medyan kesin çözücüyle değişti (β −5,374, aynı). Örneklemde 2024'ten beri iç fiyat boşluğu yok, taşıma etkisiz. Ölçek X katsayısını değiştirmez |
| 12 | Yuvarlama; `EKSUN` cümlesi; +0,82 / +0,81 | **Kabul.** Dördü de düzeltildi; +0,82 teminat kuralından önceki örneklemden kalmıştı |

## 12. Bağımsız denetim (Opus High, temiz bağlam, 25.12.2026)

Denetçi konuşma geçmişini görmedi; yalnız bu belge, betikler ve veriyle, kendi koduyla çalıştı. **Kritik bulgu yok:** D7 etiketi ve "sağlam" değişmedi.

| Kalem | Belge | Denetçi |
|---|---:|---:|
| Örneklem / tedavi / tekil komşu | 582 / 16 / 67 | aynı |
| Kesit β, HC3 t, p | −4,594; −6,777; 0,002 | −4,5940; −6,7772; 0,0016 |
| Eşleşen portföy farkı, t, p | −1,017; −4,522; 0,005 | −1,0173; −4,5219; 0,0047 |
| Koşu 1–11 ve tek hisse aralığı | 9.2 | aynı |
| Fon akımı katsayıları, R² | 9.7 | aynı |

| Bulgu | Karar |
|---|---|
| "İlk 13 seansta fark yok" yalnız kesitte doğru; portföy ayrışıyor | **Kabul.** Kendi kodumuzda da −0,156, p %3. Özet, 9.1 ve 9.2 düzeltildi |
| "Görünen fon payı" yalnız SPK listesindeki fonları kapsıyor, ana sonuçta yazmıyor | **Kabul.** Özet ve 9.1'e yazıldı |
| Geri verme açıklaması zayıf gösterilmiş | **Kabul.** Küplü model eklendi (β −3,04, p %3) |
| Sonuç Tera ve Bulls hisselerinde yoğun | **Kabul.** Kurucu bazında fark ve ikisi birlikte dışarıda tanısı eklendi |
| `ALVES` kilit eşiğini fiyat adımı yüzünden kaçırıyor | **Kabul, dipnot.** Eşik kilitli |
| Rastgele dağıtım sayısı tohuma bağlı | **Kabul.** Bölüm 10'a aralık yazıldı |
| 18 Eylül'e kadarki pay oransız yazılmış | **Kabul.** Oran eklendi |
| Log medyan hacim yalnız hacimli günlerden | **Kabul.** D5'in uygulama ayrıntısı: hacimsiz günler medyana girmez; etkisi önemsiz |

**Denetimden önce ve sonra.** Kilitli sayıların, D7'nin ve sağlamlık etiketinin hiçbiri değişmedi; yorum değişti:

| Konu | Önce | Sonra |
|---|---|---|
| İlk 13 seans | ayrışma yok | yönteme bağlı: kesit p %19, portföy p %3 |
| Tedavinin tanımı | fonların görünen payı | SPK listesindeki kurucuların okunan 48 fonunun payı |
| Geri verme | β en az −3,89'a iner | doğrusal olmayan kontrolle −3,04'e, denetçinin en yüklü modelinde −2,7'ye iner |
| Kurucu bağımlılığı | tek kurucu çıkınca değişmiyor | Tera ve Bulls birlikte çıkınca p %14 |

Denetçinin diğer çürütme denemeleri (sonradan seçilmiş): tedaviye benzeyen kontrollerden kurulan 2.000 sözde grubun en düşüğü −0,60, gerçek fark −1,02; yalnız yükseliş ve oynaklıkla
eşleştirmede fark −1,01. Endeksten çıkarma, işlem yasağı, kredili satış ve sektör etkisi veri olmadığı için sınanamadı.

**Yeniden denetim.** Aynı denetçi yalnız düzeltilen kısma ve yeni koda baktı: sayılar ve kod doğru, kilitli sonuçlar aynı. Metinde istediği düzeltmeler yapıldı: bölüm 3'te 207 mlr TL'nin
`TMV`'yi içermediği (önce "dahil" yazıyordu), bölüm 11'de eskiyen iki cevap, 9.6'daki kilit günleri ve bölüm 10'daki t aralığı. `TMV`'nin payı X'e eklenince denetçinin hesabında β −4,23, p yine %5'in altında.
Bu son metin düzeltmeleri ayrıca denetlenmedi.
