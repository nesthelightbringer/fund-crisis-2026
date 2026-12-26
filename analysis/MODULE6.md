# Modül 6: DSTKF tersine değerleme

> Tasarım (bölüm 4–5) 25.12.2026'da, tersine çözüm çalıştırılmadan kilitlendi. Kilit yereldir;
> dışarıdan doğrulanabilir bir zaman damgası yoktur.
> Betimleyici ölçümdür; yatırım tavsiyesi, fiyat hedefi veya usulsüzlük tespiti değildir.

Soru: Halka arz raporunun parametreleri ve standart artık getiri mekaniğiyle, 4 Eylül 2026'daki 2.320 TL'yi
(333.333.333 pay, ≈773,3 mlr TL) karşılamak için şirket ne kadar kâr üretmeliydi ve bu, Türkiye faktoring
sektörünün kârının kaç katı?

## 1. Yeniden üretim kapısı

```bash
python analysis/src/module6_reproduce_ipo_valuation.py
```

| Adım | Model | Rapor | Fark |
|---|---:|---:|---:|
| Artık getiri özkaynak değeri (bin TL) | 14.704.241 | 14.704.187 | +54 (%0,0004) |
| Ara satırlar 2024–2028 ve uç değer (21 satır) | | | en çok 84 bin TL |
| Yurt içi F/K, PD/DD medyanı | 4,692 / 1,353 | 4,693 / 1,353 | yuvarlama |
| Yurt içi büyümeye göre F/K | 13,68 | 13,76 | girdiler tek ondalık |
| **Yurt dışı F/K, PD/DD medyanı** | **14,25 / 2,10** | **13,97 / 1,93** | **basılı tablodan üretilemiyor** |
| Pazar yaklaşımı, ağırlıklandırma, %20 iskonto | | | < 1 TL |
| Halka arz fiyatı | 46,98 | 46,98 | 0 |

- Yurt dışı medyanlar raporun tek ondalıklı ve üstü çizili satırlı tablosundan çıkmıyor. Zincirin kalanı raporun
  kendi ağırlıklı satırlarıyla kuruldu. Tersine çözüm bu medyanları kullanmaz.
- İskonto ancak değerleme günü 27.11.2024 alınırsa tutuyor (31.12.2024'e 34 gün). Rapor bu tarihi çarpanlar için
  verir; tahvil getirisinin tarihi 28.11.2024'tür.
- Uç değer, artık getiri değerinin %45,2'sidir.

**Raporun mekaniği ders kitabından ayrılıyor** (artık getiri değerine etkisi):

| Sapma | Düzeltilirse |
|---|---:|
| Özkaynak maliyeti açılış yerine kapanış özkaynağına uygulanıyor | +%35,7 |
| Her yıl kümülatif faktör yerine yalnız kendi yılının oranıyla iskonto ediliyor | −%9,8 |
| Tam ders kitabı: ikisi birden, 30.09.2024 özkaynağından başlayıp 27.11.2024'e taşıyarak | +%14,4 |

Raporda 2024'ün ilk dokuz ayı hem 30.09.2024 özkaynağında hem 2024 artık getirisindedir; son satır bunu da düzeltir.
Son çeyrek kârı özkaynak artışından türetildiği için yaklaşıktır. Bu satır temettü iskonto modeliyle birebir eşittir.

## 2. Bilgi zamanı

| Bilgi | Kamuya açıldığı tarih | Rol |
|---|---|---|
| Değerleme zinciri: 1 No'lu rapor (14.03.2025), 7 No'lu rapor (29.07.2026) | 4 Eylül öncesi | Ana |
| 8 No'lu rapor (23.11.2026) | Sonra | Yalnız çapraz kontrol: zincirdeki bütün sayılar üç raporda aynı |
| 30.06.2026 bilançosu | 24.07.2026 | Ana |
| BDDK Haziran 2026 sektör verisi | 12.08.2026 (haber tarihi) | Ana; sonradan değişmemiş (aşağıda) |
| BDDK Haziran 2026 bankacılık verisi (geniş payda) | 30.07.2026 (haber tarihi) | Ana, ikincil payda |
| TCMB Ağustos 2026 anketi | 14.08.2026 | Ana |
| 10 yıllık getiri, 3 Eylül kapanışı | 04.09.2026 sabahı | Ana ("piyasa" patikası) |
| BDDK Temmuz 2026 sektör verisi | 11.09.2026 (haber tarihi) | Girmez |
| 30.09.2026 bilançosu, Eylül sektör verisi, 9 Kasım fiyatı | 09.11.2026 ve sonrası | Post-hoc |

Bilgi kesimi 4 Eylül 2026'dır.
2.320 TL açıklanan büyüklüktür, model girdisi değildir.

BDDK verisi 25 Aralık'ta çekildi. Faktoringin Haziran değerleri (109.711 ve 18.076 mn TL) ve üç sektörün toplamı,
12 Ağustos'ta [haberleştirilen](https://ekonomi.haber7.com/ekonomi/haber/3650792-bddk-acikladi-uc-finans-sektorunde-44-milyar-tllik-kar)
sayılarla aynıdır. Haziran ve Aralık 2025 satırlarının yayım tarihi ve o günkü sürümü belgelenemedi; dönemleri kesimden
en az sekiz ay önce bitmiştir.

## 3. Girdiler

**Şirket** (konsolide, mn TL): son 12 ay net kâr 4.886 (= 3.766 − 1.505 + 2.625); özkaynak 14.817.
Post-hoc: dokuz aylık net kâr 1.468, yani üçüncü çeyrek −1.157; özkaynak 13.674.

**Sektör** (BDDK, konsolide olmayan, mn TL):

| | 2025 | 2026/06 | Son 12 ay, 2026/06 | Post-hoc 2026/09 | Son 12 ay, 2026/09 |
|---|---:|---:|---:|---:|---:|
| Net kâr | 31.228 | 18.076 | **34.908** | 25.964 | 34.377 |
| Özkaynak | 93.121 | 109.711 | | 118.099 | |

Kalkınma ve yatırım bankaları (BDDK, ikincil payda): son 12 ay net kâr 150.517, özkaynak 538.830 mn TL.

Şirket ve sektör tabloları nominaldir: BDDK kararıyla TMS 29 uygulanmadı (30.06.2026 raporu, dipnot 2.2.2). 2026'da
temettü ödenmedi; 2025 kârının tamamı yedeklere ve geçmiş yıl kârlarına aktarıldı.

Taban farkı: şirket tablosu yatırım bankasını içerir. İlk yarı kârının 1.534 mn TL'si (%58), özkaynağın 9.664 mn
TL'si faktoring bölümünündür; sektörün %8,5'i ve %8,8'i eder. Konsolide kâr sektörle kıyaslanırken bu fark yazılır.

## 4. Tasarım (kilitli)

**K1. Mekanik.** Ana: raporun parametreleri + ders kitabı mekaniği (açılış özkaynağı, kümülatif iskonto). Raporun
kendi mekaniği yalnız ektir ve karar kuralına girmez.

**K2. Başlangıç.** Özkaynak 14.817 mn TL (30.06.2026). Değer 30.06.2026'da hesaplanır, (1 + ke₂₀₂₆)^(66/365) ile
4 Eylül'e taşınır. Hedef 2.320 × 333.333.333 TL. %20 halka arz iskontosu ve pazar yaklaşımı girmez.
2026 ikinci yarı ücreti ((1 + ke₂₀₂₆)^(184/365) − 1) × açılış özkaynağıdır.

**K3. Serbest değişken.** Her çözümde yalnız biri serbesttir:

| Çözüm | Serbest | Tanım |
|---|---|---|
| **S2 (ana)** | ROE (r) | 30.06.2026'dan itibaren sabit; kâr = r × açılış özkaynağı, yarıyıl (1 + r)^(184/365) − 1 |
| **S3 (ana, uzun ufuk)** | Yıllık kâr büyümesi | Son 12 ay kârından (4.886) 10 yıl, 30.06.2036'ya kadar |
| S1 (ikincil) | Kâr çarpanı k | Rapor patikası × k; 2026 ikinci yarı bazı, 2026 tahmininin yarısı |
| S4 (ikincil) | Uç büyüme g | Rapor kârlarıyla; g > %11,14 gerekiyorsa "anlamlı çözüm yok" |

S1 ana değildir: patikası dışarıdan verildiği için ara yılda biriken özkaynak sonraki kârı büyütmez, yalnız ücreti
artırır. Bu yüzden k ne alt ne üst sınır diye sunulur.

**K4. Uç değer.** Son yılın ROE'si korunur: (ROE − ke_uç) × son özkaynak ÷ (ke_uç − g). Uç dağıtım oranı 1 − g/ROE
olur. Artık getirinin sonsuza dek sürmesi fiyat lehinedir; tek duyarlılık olarak beş yılda doğrusal sıfıra iner.

**K5. Sabitler ve ızgara** (tersine çözüm çalıştırılmadan sabitlenir). Ana hücre: rapor patikası, g %2, temettü %35
(ertesi yıl ödenir; 2027'de matrah 2.625 + ikinci yarı kârı, S3'te bir önceki yılın kârı), nominal TL.
- Özkaynak maliyeti: *rapor* (%29,53 / 25,56 / 22,27, sonrası 22,27); *düşük* (rapor − 4 puan);
  *piyasa* (her yıl ve uçta %34,22 + 5,5 = %39,72).
- g: %2, %5, %8, %11. Üst sınır beş yıllık enflasyon beklentisidir (%11,14); üç patikanın da uç risksiz faizinin altındadır.
- Tek tek, ana hücrede: temettü %0 ve %70; sönümlenen uç; 31 Ağustos kapanışı (2.081 TL, 62 gün); 27.07.2026 kapanışı
  (bilançonun yayımından sonraki ilk işlem günü, 27 gün).

**K6. Sektör kıyası.** Gereken 2028 kârı (S3'te Haziran 2036'ya biten yıl), sektörün aynı dönem kârına bölünür. Sektör
son 12 ay kârı (34.908): (a) sabit, (b) **ana:** hücrenin kendi risksiz faiz patikasıyla, (c) 2025'te gerçekleşen
%47,3 ile büyür. (c) yalnız 2028'e uygulanır; on yıl sürdürülemez. İkincil payda: faktoring + kalkınma ve yatırım bankaları
(185.425). Gereken özkaynak da sektör özkaynağıyla kıyaslanır.

**K7. Uç değer payı** her çözümde ayrı yazılır: başlangıç özkaynağı, açık dönem artık getirisi, uç değer.

**K8. Çarpan okuması** (çapraz kontrol): 773,3 mlr TL ÷ 4,7 (F/K) ve ÷ 1,4 (PD/DD); Kasım 2024 yurt içi emsalleri.

**K9. Karar kuralı.** S2 ve S3 için ayrı ayrı, 12 hücrede (b) oranı: hepsinde ≥ 1 ise "ızgaranın tamamında sektörün
toplam kârını aşıyor"; bir kısmındaysa "varsayıma bağlı"; hiçbirinde değilse "aşmıyor". Etiketin yanında ana hücre,
medyan, tam aralık ve ikincil paydalar verilir. Hücre veya parametre sonradan eklenmez. Bu kör bir ön kayıt değildir:
piyasa değerinin sektör kârının ≈22 katı olduğu tasarım yazılırken biliniyordu.

**K10. Post-hoc.** 30.09.2026 özkaynağı ve ≈72 TL (9 Kasım) yalnız ayrı bölümde. ≈72 TL'nin kapanış kaynağı Aşama 2'de
doğrulanacak.

### Kilit ekleri (kod çalışmadan önce yazıldı)

- **E1. Sunum sırası.** %2 nominal g, %17 civarındaki risksiz faizin yanında çok düşüktür ve gereken kârı yükseltir. Her
  yerde önce 12 hücrenin aralığı ve medyanı, sonra ana hücre yazılır; ana hücre tek başına başlık olmaz.
- **E2. K9 iki payda için ayrı verilir:** yalnız faktoring; faktoring + kalkınma ve yatırım bankaları. İkincil payda da
  (b) kuralıyla büyür. Konsolide kâr / yalnız faktoring kapsam farkı her tabloda not düşülür.
- **E3. K4'ün etkisi.** Son yılın ROE'si korunduğunda dağıtılmayan kâr aynı ROE ile çalışır; ilk uç yılda kâr g'den hızlı
  büyür (S3'te ve S2'de). Bu, değeri artırır ve gereken kârı düşürür: fiyat lehinedir. İlk uç yıl kâr büyümesi raporlanır.
- **E4. Çözümsüz hücre atılmaz.** "Çözüm yok" yazılır, "aşıyor" veya "aşmıyor" sayılmaz; varsa "tamamında" etiketi verilemez.
- **E5.** S3 yanında, (b) büyümesinin sektörü on yılda kaç katına çıkardığı yazılır.
- **E6. Uygulama formülleri.** 2028'e büyütme: (1 + rf₂₆)^½ (1 + rf₂₇)(1 + rf₂₈). S3 yılları Temmuz–Haziran'dır; yılın
  özkaynak maliyeti ve sektör büyümesi iki takvim yılının yarımşar bileşiğidir. S3'te ilk yıl temettü matrahı son 12 ay kârıdır.
  Sönümlenen uç: ilk uç yıl artık getirisi 1; 0,8; 0,6; 0,4; 0,2 ağırlıklarıyla ve g ile büyüyerek beş yılda biter.
  S1 on iki hücrede, S4 ve raporun kendi mekaniği (S1 üzerinden; kapanış özkaynağı, kendi yılının oranı, 4 Eylül'den
  118/365 + n yıl, uç = son artık getiri × (1 + g) ÷ (ke − g)) yalnız ana hücrede çözülür.

**Kilitten sonra açıklanan uygulama tercihleri** (denetçi bulgusu; sonuç bunlar bilinerek değiştirilmedi)
- Arama aralığı tasarımda yoktu: S2 için ROE %0 – %2.000, S3 için büyüme −%50 – %500. S3'ün 12 hücresini etkilemez.
  S3 / temettü %0 hücresi, alt sınır %0 olsaydı çözülürdü. S2'nin alt sınırı −%50 olsaydı dört hücre (rapor ve düşük
  patikaların %8 ve %11'i) çözümsüz yazılırdı; etiket yine "varsayıma bağlı" olurdu.
- Özkaynak maliyeti kümülatif faktörlerden türetilir (29,525 / 25,561 / 22,267); K5'teki yuvarlanmış hâliyle (b) oranı en
  çok on binde dört değişir.
- Gereken özkaynak, (b) hızıyla büyütülmüş sektör özkaynağına bölünür; sabit paydalı karşılığı da verilir.

## 5. Kabul denetimleri

1. Yeniden üretim kapısı geçer.
2. Artık getiri değeri, aynı girdilerle ve K4'ün uç dağıtım oranıyla temettü iskonto modeline eşittir.
3. Çözülen değişken ileri modele konunca hedef 1 TL içinde geri gelir.
4. Değer serbest değişkende tek yönlüdür ve kök tektir; değilse hücre "çözüm yok" yazılır.
5. Ana sonuç girdilerinde yayım tarihi 4 Eylül 2026'dan sonra olan satır yoktur.

## 6. Şerhler

- "Gereken kâr", bu modelin ve bu parametrelerin içinde anlamlıdır; piyasanın beklentisini ölçmez.
- Kâr patikası nominaldir; bugünkü sektör kârıyla doğrudan bölmek oranı şişirir. Bu yüzden K6 vardır.
- Kalkınma ve yatırım bankası paydasında büyük kamu kurumları vardır; DSTKF'nin dengi değil, geniş bir üst ölçektir.
- Projeksiyonlar şirket yönetiminin beklentileri ve Tera Yatırım'ın tahminleriyle hazırlanmıştır (7 No'lu rapor, 2.3.1).

## 7. Sonuçlar

```bash
python analysis/src/module6_reverse_valuation.py
```

Sayıların kaynağı `data/processed/module6_results.json`. Kabul denetimlerinin tamamı geçti (`tumu_gecti`). En büyük fiyat
sapması 1 TL'nin çok altında, temettü iskonto modeliyle göreli fark 10⁻¹⁴'ten küçük. 46 koşunun (36 ızgara, 10 duyarlılık) biri denetim 4
gereği çözümsüz yazıldı. "Geniş payda" = faktoring + kalkınma ve yatırım bankaları. (a), (b), (c): K6.

**S2: sabit ROE, 2028 kârı** (12 hücre)

| | Aralık | Medyan | Ana hücre |
|---|---:|---:|---:|
| Gereken ROE | %114 – %236 | %157 | %171 |
| Gereken 2028 kârı, mlr TL | 49 – 203 | 90 | 106 |
| Son 12 ay kârının katı | 10 – 42 | 18 | 22 |
| **÷ faktoring, (b) ana kıyas** | **0,98 – 2,79** | **1,72** | **1,94** |
| ÷ faktoring, (a) sektör sabit | 1,41 – 5,82 | 2,57 | 3,02 |
| ÷ faktoring, (c) sektör yılda %47,3 büyür | 0,53 – 2,21 | 0,98 | 1,15 |
| ÷ geniş payda, (b) | 0,18 – 0,52 | 0,32 | 0,36 |
| Gereken özkaynak ÷ (b) ile büyütülmüş sektör özkaynağı: faktoring / geniş | 0,53 – 1,16 / 0,09 – 0,20 | 0,82 / 0,14 | 0,89 / 0,15 |
| Gereken özkaynak ÷ Haziran 2026 sektör özkaynağı: faktoring / geniş | 0,76 – 2,43 / 0,13 – 0,41 | 1,22 / 0,21 | 1,39 / 0,24 |
| Değer payı: başlangıç özkaynağı | %2 | %2 | %2 |
| Değer payı: açık dönem | %6 – %16 | %10 | %11 |
| **Değer payı: uç değer** | **%82 – %92** | **%88** | **%87** |
| İlk uç yıl (2029) kâr büyümesi | %94 – %210 | %134 | %147 |

Not: kâr konsolide (ilk yarıda %58 faktoring, %42 yatırım bankası), "faktoring" paydası yalnız faktoring sektörüdür.

**S3: on yıllık sabit kâr büyümesi, Haziran 2036'ya biten yıl** (12 hücre)

| | Aralık | Medyan | Ana hücre |
|---|---:|---:|---:|
| Gereken yıllık kâr büyümesi | %47 – %94 | %61 | %64 |
| Gereken 2036 kârı, mlr TL (nominal) | 238 – 3.643 | 571 | 673 |
| **÷ faktoring, (b) ana kıyas** | **1,93 – 5,50** | **3,42** | **3,86** |
| (b)'nin sektörü on yılda büyüttüğü kat (E5) | 3,5 – 19,0 | 5,0 | 5,0 |
| ÷ faktoring, (a) sektör sabit | 6,8 – 104 | 16,4 | 19,3 |
| ÷ geniş payda, (b) | 0,36 – 1,04 | 0,64 | 0,73 |
| Gereken özkaynak ÷ (b) ile büyütülmüş sektör özkaynağı: faktoring / geniş | 1,46 – 2,97 / 0,25 – 0,50 | 2,30 / 0,39 | 2,49 / 0,42 |
| Gereken özkaynak ÷ Haziran 2026 sektör özkaynağı: faktoring / geniş | 5,2 – 56 / 0,87 – 9,5 | 10,8 / 1,8 | 12,4 / 2,1 |
| Değer payı: başlangıç özkaynağı | %2 | %2 | %2 |
| Değer payı: açık dönem | %18 – %39 | %28 | %31 |
| **Değer payı: uç değer** | **%59 – %81** | **%70** | **%67** |
| İlk uç yıl (2037) kâr büyümesi | %47 – %94 | %61 | %63 |

Not: kâr konsolide (ilk yarıda %58 faktoring, %42 yatırım bankası), "faktoring" paydası yalnız faktoring sektörüdür.

**Karar kuralı (K9)**

| | Yalnız faktoring | Geniş payda |
|---|---|---|
| S2 | Varsayıma bağlı (11/12 hücrede aşıyor) | Aşmıyor |
| S3 | Izgaranın tamamında aşıyor | Varsayıma bağlı (1/12 hücrede aşıyor) |

Not: kâr konsolide (ilk yarıda %58 faktoring, %42 yatırım bankası), "faktoring" paydası yalnız faktoring sektörüdür.

**Etiketlerin kırılganlığı.** İki etiket tek hücreye bağlıdır:
- S2 / faktoring: eşik altındaki tek hücre 0,982 (düşük patika, g %11). Fiyat yaklaşık 2.378 TL veya g %10,8 olsaydı
  12/12 olurdu.
- S3 / geniş payda: eşik üstündeki tek hücre 1,036 (piyasa patikası, g %2). Fiyat yaklaşık 2.236 TL olsaydı "aşmıyor" olurdu.
- Sonuç görüldükten sonra bütün ızgara sönümlenen uçla da koşuldu: S2 / faktoring 3,16–3,90, S3 / faktoring 5,97–7,34,
  S3 / geniş payda 1,12–1,38 (üçünde 12/12); S2 / geniş payda 0,60–0,73 (0/12). Kilitli etiketleri değiştirmez.

**Okuma.** Bu model ve parametrelerle 2.320 TL, ya şirketin konsolide kârının 2028'e kadar son 12 ayın
10–42 katına çıkmasını ve %114–%236 ROE'nin sonsuza dek sürmesini, ya da kârın on yıl boyunca yılda %47–%94 büyümesini
gerektirir. Ana kıyasta bu, faktoring sektörünün toplam kârı
ölçeğindedir: S2'de medyan 1,7 kat, S3'te 3,4 kat. Sonuç sektörün büyüme hızına duyarlıdır: sektör 2025'teki %47,3 hızını
2028'e kadar sürdürürse S2 medyanı 0,98'e iner ve 12 hücrenin 6'sı eşiğin altında kalır. Geniş paydada S2'nin bütün
hücreleri, S3'ün 12 hücresinden 11'i toplamın altındadır.

**K4 varsayımı ilk uç yılda ek kâr ister.** S2'de sabit ROE birikmiş özkaynağa uygulandığı için 2029 kârı bir kez daha
%94–%210 artar; S3'te ise on yıllık büyüme bir yıl daha sürer. İlk uç yıl kârı aynı yılın faktoring sektörünün S2'de
1,7–6,4 (medyan 3,5), S3'te 2,5–7,9 (medyan 4,7) katıdır. Bu iki oran sonuç görüldükten sonra eklendi, K9'a girmez.

**Tek tek duyarlılıklar** (ana hücrede, (b) kıyası: faktoring / geniş payda)

| | S2 | S3 |
|---|---:|---:|
| Ana hücre | 1,94 / 0,36 | 3,86 / 0,73 |
| Temettü %0 | 1,86 / 0,35 | çözüm yok* |
| Temettü %70 | 2,04 / 0,38 | 3,53 / 0,66 |
| Beş yılda sönümlenen artık getiri | 3,46 / 0,65 | 6,50 / 1,22 |
| 31 Ağustos kapanışı, 2.081 TL | 1,79 / 0,34 | 3,49 / 0,66 |
| 27 Temmuz kapanışı, 1.992 TL | 1,76 / 0,33 | 3,43 / 0,65 |

\* Ekonomik imkânsızlık değildir. Kâr yılda yaklaşık %38'den hızlı küçülürken değer tek yönlü olmadığından denetim 4'e
takılır. Büyümenin sıfırdan büyük olduğu bölgede tek kök vardır: yılda %65, faktoringin 4,23 katı. Not: kâr konsolide (ilk yarıda %58 faktoring, %42 yatırım bankası), "faktoring" paydası yalnız faktoring sektörüdür.

**İkincil okumalar** (faktoring / geniş payda kıyasları JSON'dadır; aynı kapsam notu geçerlidir)
- S1: rapor kâr patikasının 8–46 katı gerekir (medyan 17, ana hücre 20). Uç değer payı %59–%89 (medyan %80, ana %76),
  açık dönem %9–%39, başlangıç %2. Raporun kendi mekaniğiyle ana hücre 37 kattır.
- S4: rapor kârları ve g = %2 ile model değeri pay başına 82 TL'dir (başlangıç %57, açık dönem %7, uç %36). 2.320 TL için
  g = %22,0 gerekir. Bu, K3'ün %11,14 sınırını ve %16,77'lik uç risksiz faizi aşar: anlamlı çözüm yok.
- K8: F/K 4,7 için 165 mlr TL kâr (sektör son 12 ayının 4,7 katı), PD/DD 1,4 için 552 mlr TL özkaynak (sektörün 5,0 katı).
- 4 Eylül'de bilinen Haziran 2026 bilançosuyla PD/DD 52,2; F/K 158,3 (son 12 ay) veya 147,3 (ilk yarı × 2).

**Post-hoc** (ana sonuca girmez)
- 9 Kasım 2026 kapanışı 72,10 TL (İş Yatırım): piyasa değeri 24,0 mlr TL, 4 Eylül'e göre −%96,9. Eylül özkaynağıyla
  PD/DD 1,76. Son 12 ay kârı 2.651 mn TL (= 3.766 − 2.584 + 1.468), F/K 9,1.
- Eylül bilançosu 9 Kasım'da kapanıştan sonra (23:02) yayımlandı. İlk sonraki kapanış 10 Kasım, 70,20 TL: PD/DD 1,71, F/K 8,8.
- 4 Eylül fiyatı bu sonradan açıklanan Eylül bilançosuna bölünürse PD/DD 56,6, F/K 395,0 (dokuz ay × 4/3) çıkar. Projenin
  sunumu 25.12.2026'da (`59dc070`) bu sayılardan Haziran karşılıklarına (52 ve 158) çevrildi.

## 8. Tasarım itirazları (Neon High, 25.12.2026)

| # | İtiraz | Karar |
|---|---|---|
| 1 | S1'de ara yıl kârı değeri düşürür (−g/(ke − g)); "k alt sınırdır" yanlış | **Kabul.** Cebir doğrulandı; ana çözüm S2, uç değer ROE üzerinden |
| 2 | %15 g uç faizle çelişir; "piyasa" patikası uçta 2024 faizine dönüyor | **Kabul.** g ≤ %11, piyasa patikası uçta da %39,72 |
| 3 | Konsolide şirket / yalnız faktoring kıyası; sektör büyümesi bayat faizle | **Kısmen.** İkincil payda ve hücre bazlı büyüme eklendi. Banka değerini çarpanla ayırmak reddedildi: yeni ve keyfî bir varsayım getirir |
| 4 | Karar kuralı yalnız S1'e ve sapmalı mekaniğe dayanıyor; kör değil | **Kabul.** S2 ve S3, yalnız ana mekanik; bilinen oran açıkça yazıldı |
| 5 | Soru "raporun kendi modeli" diyor, ana mekanik değil | **Kabul.** Soru yeniden yazıldı |
| 6 | Kısa ufuk değeri uca hapsediyor | **Kabul.** S3 ana sonuçlara alındı, sönümlenen uç eklendi. Sermaye yeterliliği kısıtı eklenmedi: patika verisi yok |
| 7 | 30.09.2024 özkaynağı 58 gün taşınmamış; üretilemeyen 14,0 çarpanı kullanılıyor | **Kabul.** Betik düzeltildi, 14,0 çıkarıldı |
| 8 | 2026 ikinci yarı bazı iki kapsamı çıkarıyor; temettü ve ücret formülü eksik | **Kabul.** Baz 2026 tahmininin yarısı; formüller K2, K5'te. Temettü ödenmediği doğrulandı |
| 9 | BDDK sürümü, faiz tarihi, konsolidasyon kapsamı, zirve günü | **Kısmen.** Sürüm doğrulandı; 2025 ilk yarı dipnotunda banka bölümleri var, kapsam aynı. 31 Ağustos koşusu yalnız rapor patikasını kullanır. 27 Temmuz fiyatı eklendi |
| 10 | TMS 29 taban farkı | **Kontrol edildi, sorun yok.** İki tarafta da uygulanmıyor |

## 9. Sonuç itirazları (Neon High, 25.12.2026)

| # | İtiraz | Karar |
|---|---|---|
| 1 | K6 (a), (c) ve özkaynak kıyasları yazılmamış; (c)'de S2 medyanı 1'in altında | **Kabul.** Tablolara ve okumaya eklendi |
| 2 | Eylül bilançosu ana çarpan tablosuna sızmış | **Kabul.** Post-hoc bölümüne taşındı |
| 3 | S3, temettü %0 çözümsüzlüğü arama aralığından geliyor | **Kısmen.** Hücre kurala göre çözümsüz kalır; nedeni ve pozitif bölgedeki kök yazıldı |
| 4 | Okuma paragrafı K9 tablosuyla çelişiyor | **Kabul.** Düzeltildi |
| 5 | Kapsam notu her tabloda yok | **Kabul.** Eklendi. "%58 pay korunursa" hesabı eklenmedi: payın korunacağı varsayımı kilitli tasarımda yok |
| 6 | Üçlü değer payı eksik | **Kabul.** Eklendi |
| 7 | İlk uç yıl büyümesi S3 için yok, başlık bulanık | **Kabul.** Düzeltildi |
| 8 | Denetim sonucu metinde yok; S4 gerekçesi yanlış | **Kabul.** Düzeltildi |

## 10. Bağımsız denetim (Opus High, temiz bağlam, 25.12.2026)

Denetçi 36 ızgara hücresini, duyarlılıkları, S4'ü ve 46,98 TL zincirini kendi koduyla yeniden hesapladı; (b) oranlarında en
büyük göreli fark 2×10⁻¹⁵. Şirket, BDDK, faiz ve fiyat girdilerini kaynakla karşılaştırdı. Kritik bulgu yok, sonuç
çürütülemedi. Altı orta ve yedi küçük bulgunun tamamı işlendi; hiçbir ızgara değeri veya K9 etiketi değişmedi.

| Bulgu | Önce | Sonra |
|---|---|---|
| Tek yönlülüğün bozulduğu eşik | %20 | %38 |
| Denetim 4 | Etiketin varlığına bakıyordu | Tek yön ve tek kök yeniden taranıyor |
| Denetim 5 | Tarihsiz satırı atlıyordu | Tarihsiz satır listeleniyor; geniş payda dâhil |
| Denetim 2 | Sönümlenen ucu atlıyordu | Bütün koşuları kapsıyor |
| Arama aralığı, yuvarlama, özkaynak paydası | Açıklanmamıştı | Bölüm 4 sonunda |
| Etiketlerin kırılganlığı | Yazmıyordu | K9 altında |
| Sunum çarpanları, haber bağlantısı, ROE koşulu, aracı kurum cümlesi, kilit notu | Bayat veya eksik | Düzeltildi |

**Sonucu çevirebilecek en güçlü argüman** (denetçinin sınaması): S2 tek bir makul değişiklikle döner; örneğin sektör %47,3
büyürse 6/12 kalır. S3 / faktoring için iki değişiklik birlikte gerekir: sektörün 2028'e kadar %47,3 büyümesi ve g'nin uç
risksiz faize (K5 sınırının üstüne) çıkması. O durumda bile üç patikanın yalnız ikisinde oran 1'in altına iner (0,86 ve 0,94).

Denetlenemeyenler: tasarımın çözümden önce kilitlendiği; Haziran ve Aralık 2025 BDDK satırlarının 4 Eylül'deki sürümü; TCMB
anketinin birincil kaynağı.

## Kaynaklar

- KAP: [1 No'lu](https://kap.org.tr/en/api/file/download/4028328c950ba8c8019594a4d73063bc) ve
  [7 No'lu](https://kap.org.tr/tr/api/file/download/4028328d9f52dddd019fad0f5e86542e) gerçekleşme raporu;
  [30.06.2026](https://www.kap.org.tr/tr/Bildirim/1636636) ve [30.09.2026](https://www.kap.org.tr/tr/Bildirim/1696102)
  finansal raporu. 8 No'lu rapor: KAP, 23.11.2026.
- [BDDK Aylık BDMK Bülteni, Faktoring](https://www.bddk.org.tr/BultenAylikBdmk/tr/Gosterim/Faktoring): Bilanço, XIV ve 14.6.2;
  [BDDK Aylık Bülten](https://www.bddk.org.tr/BultenAylik), Kalkınma ve Yatırım.
  Yayım tarihleri: [Haziran](https://www.yatirimx.com.tr/piyasa/banka-disi-finans-devlerinden-ilk-yarida-443-milyar-tl-kr/23384),
  [Temmuz](https://www.yatirimx.com.tr/ekonomi/faktoring-sektoru-temmuzda-219-milyar-tl-kr-elde-etti/24974).
- 10 yıllık getiri: [Ak Yatırım, 4 Eylül 2026](https://yatirim.akbank.com/_layouts/15/AkbankYatirimciPortali/Rapor/Download.aspx?ID=11286).
  Fiyatlar: İş Yatırım, HisseTekil. Beş yıllık enflasyon beklentisi: TCMB
  Ağustos 2026 anketi, [ikincil kaynaktan](https://gazeteoksijen.com/ekonomi/merkez-bankasi-duyurdu-piyasanin-enflasyon-ve-faiz-beklentisi-yukseldi-285966).
  TCMB sayfasında yalnız Aralık 2026 raporu vardı; Ağustos değeri birincil kaynaktan doğrulanamadı.
