# Modül 3: Bulaşma ağı

> Simülasyondur; usulsüzlük tespiti, nedensellik kanıtı veya hipotez testi değildir.
> Tasarım (bölüm 1–10) ve kilit ekleri 25.12.2026'da, simülasyon kodu çalışmadan önce kilitlendi.

Soru: ortak hisse ve teminat bağları, bir fondaki çıkışı diğer kuruculara ne kadar taşıyabilirdi?

## 1. Kapsam kapısı

Ölçü: raporu okunan fonların TEFAS `portfoyBuyukluk` toplamı / SPK 2026/61 listesindeki tüm fonlar, aynı gün. Eşik %90, önceden sabit.

| | 31.07.2026 | 31.08.2026 |
|---|---|---|
| Toplam büyüklük | 1.103,9 mlr TL | 1.264,9 mlr TL |
| Okunan ve mutabık | 48 fon, **%60,3** | 47 fon, **%66,5** |
| Yayımlandı, okunamadı (PKD, sütunlar üst üste basılı) | 0 | 1 fon, %0,002 |
| Eksiz bildirim, muafiyet metni okundu | 1 fon (PCS), %7,4 | 1 fon (T3B), %1,1 |
| Eksiz bildirim, metni açılmadı | 55 fon, %17,9 | 48 fon, %7,6 |
| Bildirim bulunamadı (ör. HDH, HMV, PHB, ABG) | 25 fon, %14,3 | 32 fon, %24,9 |
| TEFAS'ta yok (HPP, HIN) | 2 fon | 2 fon |
| **Yayımlanan raporların tavanı** | **%60,3** | **%66,5** |
| **Karar** | **alt sınır** | **alt sınır** |

- **Tavan hesabı:** KAP'ta PDF ekli bütün raporlar bulunsa bile kapsam %60,3 (Temmuz) ve %66,5'tir (Ağustos). Bu yüzden %90'a ulaşılamaz.
- Muafiyet: açılan iki bildirim (PCS Temmuz, T3B Ağustos) "II-14.2 md. 19/2 uyarınca yalnız nitelikli yatırımcıya satılan fon muaftır" diyor. Metni açılmayan fonlara genellenmez.
- **Büyüklük ölçüsü iyimserdir.** TEFAS varlık dağılımına göre hisse portföyünün yalnız **%28,2'si** (Temmuz; 197 / 699 mlr TL) ve %39,3'ü (Ağustos) okunabiliyor.
  Pusula'nın 232 mlr TL'lik hisse portföyünün hiçbiri görünmüyor. Okunmayan fonların hissesi 502 mlr TL, repo ve para piyasası borcu 84 mlr TL.
- Raporu olmayan fonun pozisyonu sıfır sayılmaz: ana sonuçta "gözlenmedi" yazılır, belirsizlik 6. bölümdeki senaryolarla ölçülür.

## 2. Veri

- **Ana: 31.07.2026.** 48 raporun hepsi 3–10 Ağustos'ta yayımlandı; piyasa verisi 31.07'ye kadar.
- **Duyarlılık: 31.08.2026, "post-hoc yayım" etiketli.** 47 raporun hepsi 1 Eylül'den sonra (2–8 Eylül) yayımlandı. 11 rapor tasarım kilidinden sonra, KAP'tan 25.12.2026'da tek denemeyle indirildi (28 istek, 20 sn arayla, engel yok); Temmuz verisi değişmedi.
- **Mutabakat: 98 raporun 97'si** (SPK listesinde olmayan TMV'nin iki raporu dahil) dört kademede tutuyor; tutmayan PKD Ağustos okunmamış sayıldı (bağıl fark < 1e-6): adet × fiyat = değer; satırlar = bölüm toplamı; bölümler = fon portföy değeri; bilanço = fon toplam değeri.
  Rapordaki hisse fiyatlarının hepsi bağımsız borsa kapanışına eşit; panelde bulunmayan kodlar `CITAS` (1,5 mlr TL) ve `BKRGY`, ikisi de Ağustos.
- Okunan her raporun toplam değeri, bağımsız TEFAS verisinin bir sonraki iş günü değerine tam eşittir (TLY 31.07 raporu 222,1 mlr = TEFAS 03.08).
  Kapsam aynı günün TEFAS değeriyle ölçüldü; sonraki iş günüyle %59,8 ve %67,7 olur, karar değişmez. Simülasyonda eksik fonların büyüklüğü 03.08'den alınır (rapor tarihiyle hizalı).
- **Örneklem krizden sonra seçildi:** evren SPK'nın Eylül 2026 listesidir. Veri ex-ante, evren değildir.

### Görünen bağlar

**Ortak hisse.** Kurucular arası örtüşme görünen veride çok ince: Temmuz'da `DSTKF`'de Tera 27,3 mlr, Pardus (KHA) 0,16 mlr TL. Bu, bağ yok demek değildir; diğer kurucuların büyük hisse fonları açıklanmıyor.

**Ortak teminat (ters repo, mlr TL).**

| Teminat | Fon | Kurucu | 31.07 | 31.08 |
|---|---|---|---|---|
| `DSTKF` | TP2 | Tera | 44,79 | 50,98 |
| `DSTKF` | PRY | Pusula | 11,19 | 18,25 |
| `DSTKF` | PNU | Pusula | 6,78 | 0,56 |
| `DSTKF` | HKJ | Hedef | 1,01 | 0,86 |
| `DSTKF` | KSA | Hedef | 0,59 | 0,56 |
| **`DSTKF` toplam** | | 3 kurucu | **64,37** | **71,20** |
| `PASEU` | PRY, PNU, HKJ | Pusula, Hedef | 8,10 (yalnız PRY) | 38,45 |
| `IEYHO` | PSE | Atlas | 2,01 | 2,01 |

Teminat değeri / borç TP2, PRY ve PNU'da 0,96 (Temmuz) ve 1,01–1,02 (Ağustos): kesinti görünmüyor.
HKJ ve KSA'da Temmuz oranı 4,4 ve 5,0; bunun nedeni birer satırda basılı toplu teminattır (satır medyanı 0,97).

**`TRYTALP00036` teminatlı borsa dışı işlem (mlr TL).** Kâğıt: Tera Portföy Konut Alfa Katılım GYF; raporda Temmuz'da `UKA`, Ağustos'ta `TPKGY`.

| Fon | Raporda | 31.07 | Fon payı | 31.08 | Fon payı |
|---|---|---|---|---|---|
| TLY | ters repo (borsa dışı) | 32,21 | %14,5 | 38,95 | %14,5 |
| TP2 | ters repo (borsa dışı) | 26,02 | %14,5 | 19,82 | %9,7 |
| TMV | ters repo (borsa dışı) | 11,74 | %45,2 | 9,01 | %21,3 |
| TLV | türev bölümünde sözleşme | 0,34 | %8,9 | 0,40 | %10,0 |
| **Toplam** | | **70,32** | | **68,18** | |

- TLV Temmuz raporunda ISIN `TRYTALP0036` (bir sıfır eksik) ve ad `UKA` basılı; aynı kâğıt sayılması bizim eşlememizdir. TLV hariç toplam 69,98 ve 67,78.
- **Karşı taraf raporda yazmıyor.** Kilitten sonra okunan bildirimler 12. bölümde. Teminatın ihraççısı karşı taraf demek değildir.

**Fon payı bağı.** TLY, Hedef'in raporu bulunamayan HMV fonundan 794.386.429 pay tutuyor.
- Değer 12.479.052.160,55 TL: raporun "toplam değer" sütunu, birim değer 15,709045 (31.07). 14,598409 birim **alış** fiyatıdır, değerlemede kullanılmaz.
- Payda: HMV'nin 31.07 TEFAS verisi, 887.234.531 pay ve 13,94 mlr TL. TLY'nin payı **%89,5** (31.08'de de %89,5; 11,73 mlr TL).
- HMV'nin portföyü görülmediği için bağ ağda tek yönlüdür (TLY → HMV itfa talebi, HMV → TLY değer kaybı) ve etkisi alt sınırdır.
- DFI, raporu olmayan ABG'den 7,61 mlr TL ve PSE'den 1,75 mlr TL pay tutuyor (ikisi de Atlas).

## 3. Model

Greenwood–Landier–Thesmar (2015) yangın satışı modelinin teminat ve fon payı kanalı eklenmiş biçimi. Düğüm fondur; **sonuç kurucu düzeyinde** raporlanır.
Bir tur bir itfa dalgasıdır, takvim günü değildir.

0. **Netleştirme:** aynı kurucunun okunan fonları arasındaki paylar şoktan **önce** netleştirilir; şok yalnız dış yatırımcının payına uygulanır.
1. **Şok:** kaynak kurucunun okunan her fonunda NAV'ın x'i kadar itfa. Her kurucu sırayla kaynak olur (7 × 7 yayılma matrisi).
2. **Ödeme sırası:** önce nakit benzeri (hazır değer, net alacak, mevduat, para piyasası, ters repo; teminatlı olanlar 5. bölüme göre); yetmezse hisse ve fon payı değerleriyle orantılı satılır.
   Özel sektör borçlanma aracı ve kira sertifikası satılmaz.
3. **Fiyat:** etki, bütün fonların kümülatif satışı `Q_k` üzerinden hesaplanır. Satılacak adet tur başı fiyatıyla belirlenir; gelir, tur başı ve tur sonu fiyatının ortalamasıyla yazılır.
   Eksik kalan nakit sonraki tura devreder. Vadeli pozisyonun kârı/zararı NAV'a girer, kendi fiyat etkisi yoktur.
4. **Kaldıraç:** repo ve para piyasası borcu olan fonda borç/özkaynak oranı korunur: geri ödeme = D × (itfa + zarar) / E.
5. **Fon payı:** itfa edilen pay hedef fona yeni itfa talebi olur; hedef fonun zararı tutan fona geçer. Hedefin portföyü görünmüyorsa (HMV, ABG, BAC, T3B)
   U0'da pay son değerinden ödenir ve ikincil satış üretmez; U1–U3'te hedef, varsayılan portföyünü satar.
6. **Teminat:** 5. bölümdeki senaryoya göre.
7. **Yatırımcı tepkisi:** sonraki turda itfa = β × NAV kaybı.
8. **Sınır:** NAV ≥ 0. Karşılanamayan itfa ve borç ayrı kalemde birikir, zarar olarak gizlenmez.

**Durma:** ek sistem zararı < sistem NAV'ının 1e-6'sı veya 50 tur. 50 turda durmayan koşu "yakınsamadı" yazılır. Tur 1, tur 2 ve son değer birlikte verilir.

## 4. Sabitlenen parametreler

| Parametre | Ana | Duyarlılık |
|---|---|---|
| İtfa x | %10 | %25 |
| Fiyat etkisi (A) | 1 − exp(−Y·σ·√(Q/V)), Y = 1 | Y = 0,5; 1,5; 2 (2 = hacmin dörtte biri: fonların kendi hacmi) |
| Fiyat etkisi (B, GLT doğrusal) | – | 1 − exp(−Y·σ·Q/V); A ile Q/V = 1'de aynı nokta |
| Kapasite (C, fiyat yerine ödenemeyen itfa) | – | günlük satış ≤ %20 (ve %10) × ADV; ufuk 3 ve 20 iş günü |
| σ, V | 60 gün, 20 gün ortalama | 20 gün medyan hacim |
| Yatırımcı tepkisi β | 0 (yalnız mekanik) | 0,5 ve 1 |
| Kaldıraç | oran korunur | borç yenilenmez, tamamı kapanır |
| Satış sırası | önce nakit benzeri | baştan orantılı (özgün GLT) |

- **Doğrusal model büyük Q/V'de geçersizdir** (Modül 2 dersi). B yalnız kıyastır. A da Q/V ≲ 1 için ölçülmüştür; zararın Q/V > 1 bölgesinden gelen payı her sonuçta yazılır.
- Bir bulguya ancak A (bütün Y değerleri) ve B'de kurucu sıralaması aynıysa "sağlam" denir. Aksi halde "modele bağlı" yazılır.
- C sıralamaya girmez: fiyat üretmediği için bulaşma ölçemez, yalnız ödenemeyen itfayı gösterir.
- Parametreler krizin gerçekleşen fiyatına göre ayarlanmaz; sonuç beklenenden küçük çıkarsa değiştirilmez.

## 5. Teminat senaryoları (karşı taraf bilinmiyor; hepsi koşulludur)

Rapordaki hisse ve `TRYTALP00036` teminatlı ters repolar gecelik, özel sektör kâğıdı teminatlılar en çok 10 günlüktür (Temmuz; Atlas raporları vade basmıyor).

| | Hisse teminatlı ters repo | Piyasası olmayan teminat (`TRYTALP00036`, özel sektör kâğıdı) |
|---|---|---|
| **T0 Öder** | ilk turdan itibaren nakit | ilk turdan itibaren nakit |
| **T1 Eşikli** (içsel) | teminat değeri / borç, fiyat düşüşüyle 0,90'ın altına inerse alacaklı teminatı satar; duyarlılık 0,80 | T0 gibi |
| **T2 Ödemez** (dışsal) | baştan teminat satılır, `Q`'ya eklenir; zarar = max(0, borç − satış geliri) | ufukta nakit = 0; zarar 0 ve %100 uçları birlikte, nokta tahmin yok |

- **T0 ve T1** kaynak kurucunun şokuna bağlanabilir, 7 × 7 matrise girer. **T2 ortak şoktur**: matrise ve "1 TL itfa başına" ölçüsüne girmez, kendi tablosunda verilir.
- T2 üç koldur: yalnız `TRYTALP00036`, yalnız hisse teminatlılar, hepsi. Olasılık atanmaz.
- T0, borçlunun parayı satış yapmadan bulduğunu varsayar; bu iyimserdir.
- **Çift sayma:** teminattaki pay, bir fonun raporundaki payla aynı olabilir. `Q_k` için üst uç toplam, alt uç max(fon satışı, teminat satışı); ikisi de şirketin pay sayısını aşamaz.
- HKJ ve KSA'da ana değer raporlanan adet, duyarlılık satır medyanıdır.

## 6. Eksik fon senaryoları

Hisse oranı, borç ve büyüklük her eksik fon için TEFAS'tan bilinir (31.07); **yalnız hangi hisse olduğu bilinmez.**

| Senaryo | Eksik fonların hissesi |
|---|---|
| **U0 (ana, alt sınır)** | ağda yok, "gözlenmedi" |
| U1 kurucu benzeri | kurucunun okunan hisse ağırlıkları; Pusula'nın okunan hissesi olmadığı için dışarıda |
| U2 yoğun örtüşme | okunan bütün fonların toplam hisse ağırlıkları |
| U3 dağınık | borsanın fiili dolaşım değeri ağırlıkları |

U1–U3'te eksik fonların TEFAS'taki repo ve para piyasası borcu da (84 mlr TL) modele girer. Bir hissede toplam pozisyon sermayeyi aşamaz; fazlası diğer hisselere orantılı dağıtılır. U2–U3 aralığı bir güven aralığı veya kesin üst sınır değildir. Manşette U0 ile birlikte U2–U3 de yazılır.

- **"Alt sınır" yalnız şunu söyler:** aynı görünen kaynak şoku ve β = 0 altında, eksik fonların eklenmesi diğer kuruculardaki TL zararı azaltmaz. Kurucu **sıralaması**, oranlar ve U1–U3 karşılaştırmaları alt sınır değildir.
- Eksik fonların, görünen fonlarda hiç bulunmayan hisselerde kendi aralarında örtüşmesi bu veriyle ölçülemez; U1–U3 bunu kaçırır.

## 7. Karşı-olgusal

Kaynak: SPK Kurul Kararı 52/1589 (28.08.2026), sunum slayt 9'daki özet. Aynı model, değiştirilmiş başlangıç portföyüyle koşulur (geçişin kendi satışı ayrıca ölçülmez).
Fazla pozisyon **ana kolda** fonun hisse oranı korunarak fiili dolaşım ağırlıklı diğer hisselere dağıtılır (hiçbiri %5'i ve sınırı aşmadan); **duyarlılıkta** nakit benzerine çevrilir. Nakit kolu, tampon etkisi yüzünden kuralı olduğundan güçlü gösterir.

- **K1:** %5'i aşan pozisyonların toplamı ≤ %20. Kırpma: %5'i aşanlar küçükten büyüğe sırayla %5'e indirilir; tek pozisyon kalırsa %20'ye indirilir.
- **K2:** tek hissede fiili dolaşımın en fazla %8'i. Halka açıklığı yüksek şirketlerdeki %6/%4/%2 basamaklarının eşikleri doğrulanmadığı için her hissede %8 kullanılır: gerçek kuraldan gevşektir, etkisi alt sınırdır. %2 duyarlılıktır.
- **K3:** K1 + K2. **K4:** para piyasası fonunda hisse ve ilişkili fon payı teminatı yok (kural değil, senaryo).
- K1–K3 fon başına ve kurucu toplamında ayrı koşulur. Yalnız raporu okunan fonlara uygulanır.

## 8. Çıktılar

**Manşet tablo önceden sabittir:** satırlar 7 kaynak kurucu; sütunlar U0-T0, U0-T1, U2-T0, U3-T0; model A, Y = 1, x = %10, β = 0, 31.07.

- **Birincil:** görünen kaynak fonlardaki 1 TL itfa başına **diğer kurucularda** oluşan NAV zararı (TL). Payda her senaryoda aynı görünen itfadır. Toplam TL zararı yanında verilir.
- 7 × 7 yayılma matrisi (hedefin okunan NAV'ına oran), kırılganlık ve sistemik önem sıralaması, ödenemeyen itfa; T2 ayrı tabloda.
- Kanal payı: hisse, fon payı ve teminat tek tek kapatılarak ve tek başına açılarak.
- **Kümeleme:** gözlem birimi 7 kurucudur. p-değeri ve güven aralığı verilmez; bir-kurucu-dışarıda aralığı verilir.
- **Post-hoc, yalnız betimleyici:** Tera kaynaklı U0-T1 koşusunda hisse başına model düşüşü ile 16.09 → 14.10.2026 gerçekleşen getiri arasında tek Spearman katsayısı. Taban kilidi fiyatı kestiği için büyüklük karşılaştırılmaz.
- **Veri dondurma:** Temmuz verisi kapandı. Ağustos'un 11 raporu yalnız Aşama 2 başındaki tek denemede gelirse eklenir; gelmezse 37 raporla koşulur.
- `CITAS`: panelde fiyat ve hacmi olmadığı için rapor değerinden sabit tutulur, satılmaz (yalnız Ağustos).

## 9. Kabul denetimleri

- Şok yoksa zarar 0; bütün kanallar kapalıyken diğer kurucuların zararı 0; zarar x, Y ve β ile azalmaz; fon sırası sonucu değiştirmez.
- Her turda varlık − borç = NAV ≥ 0; nakit girişi = çıkışı + devreden; satılan ≤ tutulan; `Q_k` ≤ şirketin pay sayısı; kaldıraç oranı korunur.
- Elle çözülmüş küçük ağlar: tek fon–tek hisse, kaldıraçlı fon, birbirinin payını tutan iki fon, teminat eşiği.
- K1–K4 portföyleri sınırlara uyar ve NAV'ı korur.
- 31.07 sonrası piyasa verisi bozulunca sonuç aynı; 87/87 mutabakat; şok yalnız dış yatırımcı NAV'ına uygulanır.

## 10. Şerhler

- Tek kriz, 7 kurucu; genelleme iddiası yoktur.
- Portföy ay sonu fotoğrafıdır. Gecelik repolar ertesi gün değişir; Pusula'nın PNU fonunda `DSTKF` teminatı bir ayda 6,78'den 0,56 mlr TL'ye indi.
- Hisse teminatının sahibi ve repo karşı tarafı görünmez.
- Fiili dolaşım verinin kendi tanımıdır; fon payı %100'ü aşabilir.
- Hacim fonların kendi işlemlerini içerir; `Q/V` büyük olasılıkla olduğundan küçük görünür.

## Kilit ekleri (kod çalışmadan önce)

1. **Eşit büyüklükte şok.** Karekök etki içbükeydir; "1 TL itfa başına zarar" görünen NAV'ı küçük kaynağı mekanik olarak tehlikeli gösterir.
   İkinci sıralama: her kaynaktan aynı **1 mlr TL** dış itfa, görünen fonlarına NAV oranında. İki sıralama ayrışırsa kurucu sıralaması "modele bağlı" sayılır.
2. **"Alt sınır" ispatlanmış sayılmaz, sınanır:** her kaynak ve hedefte U1–U3 zararı ≥ U0 zararı. Tutmazsa ifade kaldırılır ve nerede tutmadığı yazılır.
3. **T1 ters stres.** `DSTKF` teminat oranı 0,96'dan başladığı için 0,90 eşiği ≈ %6,7 fiyat düşüşünde aşılır. Her kaynak için T1'i tetikleyen en küçük x yazılır (yoksa "tetiklenmiyor").
   T1 sonucu eşiğin varlığından gelir; T0 ile yan yana verilir, tek başına manşet olmaz.
4. Manşet tablonun başlığında hisse kapsamı (%28,2) büyüklük kapsamıyla (%60,3) birlikte yer alır; Pusula satırında "hisse portföyü görünmüyor" notu olur.
5. TP2'nin `TRYTALP00036` işlemi 31.07'de fonun %14,5'i, faiz %43. Sunumdaki 8 Temmuz bildirimi de "≈%14, %43, Tera Yatırım" der. Benzerlik not edilir; 31.07 karşı tarafı, bildirim okunana kadar **bilinmiyor** kalır.

### Uygulama notları (kod çalışmadan önce)

Kilitli kuralların açık bıraktığı ayrıntılar; parametre veya senaryo eklemez.

- Nakit benzerine katılma hesabı ve taahhütlü işlem de girer. Net alacak negatifse nakit değil, sabit yükümlülüktür. Borçlanma araçları (kamu dahil), kira sertifikası ve vadeli teminatı satılmaz.
- Nakit sırası: önce hisse teminatlı olmayan kalemler, sonra hisse teminatlı ters repolar. T1 yalnız kullanılmayan repo bakiyesine uygulanır.
- Teminat satışında alacaklı, kalan borcu karşılayacak kadar (en çok teminatın tamamını) satar.
- Atlas raporları teminat adedi basmıyor (IEYHO, 2,0 mlr TL dahil): teminat değeri borca eşit sayılır. Başlangıç oranı eşiğin altında olan repo T1'de tetiklenmez ve listelenir.
- Kurucu içi görünen paylar satılmaz; değer kaybı tutan fona geçer, kurucu toplamından bir kez düşülür. Listede olmayan fonların payı değer kaybetmez, itfa edilebilir.
- Pay senedi vadelisi dayanak hisseyle bire bir hareket eder; endeks, döviz ve maden vadelileri dışarıdadır.
- Kanal kapatma: *hisse* = kaynak dışındaki kurucuların kendi hisse ve vadeli zararı; *fon payı* = kurucular arası itfa ve değer geçişi; *teminat* = T1 tetiği.
- "Borç yenilenmez" yalnız kaynak kurucunun fonlarına uygulanır. T2, itfa olmadan (x = 0) koşulur; "hepsi" kolu özel sektör kâğıdı teminatını da içerir.
- 1 mlr TL'lik şok, görünen dış NAV'ı bundan küçük olan kaynakta (A1 Capital, 0,75 mlr TL) **uygulanamaz**; ikinci sıralama diğer altı kurucuyla yapılır.
- U1–U3'te hedef, eksik fonları da kapsar; kaynakta yalnız görünen fonlar şoklanır.

## 11. Yeniden üretim

```bash
python analysis/src/module3_extract_network.py --pdf-dir <pdf-klasörü>
python analysis/src/module3_coverage.py --tefas-dir <tefas> --kap-index <kap-dizini.csv> --panel <panel.parquet>
python analysis/src/module3_run.py --tefas-dir <tefas> --panel <panel.parquet>                  # 13 sn, tek çekirdek
python analysis/src/module3_run.py --tefas-dir <tefas> --panel <panel.parquet> --gun 2026-08-31  # duyarlılık
```

Simülasyon çıktıları: `module3_results.json`, `module3_headline.csv`, `module3_spillover_matrix.csv`, `module3_stock_exposure.csv` (Ağustos: `_agu` ekli).

Çıktılar: `module3_{equity,fund_units,funding,futures,balance,collateral,coverage}.csv`, `module3_data_audit.json`. PDF'ler depoda değildir.

## 12. Sonuçlar (31.07.2026)

Simülasyondur; gerçekleşmiş zarar ölçümü veya tespit değildir. Ayrıntı: `module3_results.json`. Bütün kabul denetimleri geçti (`tumu_gecti: true`).

### Manşet: kaynağın görünen fonlarından %10 itfa, diğer kuruculara zarar

**Hisse kapsamı %28,2, büyüklük kapsamı %60,3.** Model A, Y = 1, β = 0. Hücre: 1 TL itfa başına diğer kurucuların NAV zararı (TL); parantezde toplam, mn TL.

| Kaynak | U0-T0 (yalnız görünen) | U0-T1 | U2-T0 (yoğun örtüşme) | U3-T0 (yaygın) |
|---|---:|---:|---:|---:|
| TERA | 0,0007 (30) | 0,0007 (30) | 0,27 (10.982) | 0,018 (752) |
| PUSULA ¹ | 0 (0) | 0 (0) | 0,00 (0) | 0,00 (0) |
| HEDEF | 0,0013 (6) | 0,0013 (6) | 2,68 (12.755) | 0,18 (860) |
| ATLAS | 0,0000 (0,3) | 0,0000 (0,3) | 2,48 (15.136) | 0,13 (821) |
| PARDUS | 1,57 (685) | 1,57 (685) | 32,8 (14.275) | 3,41 (1.486) |
| BULLS | 0,0008 (0,3) | 0,0008 (0,3) | 39,0 (15.801) | 2,87 (1.164) |
| A1 CAPITAL | 0,0016 (0,1) | 0,0016 (0,1) | 0,007 (0,5) ³ | 10,9 (814) |
| **Altı kaynağın medyanı ²** | (3) | (3) | (13.515) | (841) |

¹ Pusula'nın **hisse portföyü görünmüyor** (görünen hisse 0). Sıfır, "bulaştırmaz" demek değildir. ² Pusula hariç, mn TL. Koşular toplanmaz: her biri aynı sistemin ayrı bir senaryosudur.
³ Kilitli durma kuralı (ek zarar < NAV'ın 1e-6'sı) koşuyu ilk turda bitiriyor. Satış da bitene kadar sürdürülürse 15.601 mn TL (1 TL başına 208).

**U2 ve U3 sütunları kaynağa özgü bulaşma ölçüsü değildir** (okuma 3). Kaynaklar arasında yalnız U0 sütunları karşılaştırılabilir.

Zararın `Q/V > 1` bölgesinden gelen payı BULLS'ta U0 %82, U3 %26, U2 %3; PARDUS'ta U2 %1; diğerlerinde 0. Tur 1, tur 2 ve son değer: `tur_izi`.

**Okuma**

1. **Görünen bağlar %10'luk itfada zararı az taşıyor.** Çıkış önce nakit ve repo alacağından karşılanıyor; Tera kaynağında 40,7 mlr TL itfaya karşı satılan hisse 0,15 mlr TL. Nakit sırası sonucu belirliyor:
   satış baştan orantılı yapılırsa yedi koşunun toplam dış zararı 0,72'den 2,5 mlr TL'ye çıkıyor.
2. **U0 zararının %95'i tek çiftten geliyor (PARDUS → Tera).** Pardus küçük satıyor (0,22 mlr TL), Tera aynı hisselerde çok büyük:

   | Hisse | Tera, mlr TL | Pardus, mlr TL | Model düşüşü | Tera zararı, mn TL |
   |---|---:|---:|---:|---:|
   | `OZATD` | 76,2 | 0,16 | %0,47 | 357 |
   | `DSTKF` | 26,7 | 0,16 | %0,36 | 97 |
   | `PEKGY` | 19,5 | 0,14 | %0,29 | 57 |
   | `TEHOL` | 20,6 | 0,08 | %0,17 | 35 |
   | `TRHOL` | 9,0 | 0,05 | %0,37 | 33 |

   Doğrusal B modelinde PARDUS'un toplamı 685 yerine 61 mn TL. Sonuç büyük ölçüde karekök etkinin küçük satışı ağır cezalandırmasıdır.
3. **U2-A ve U3-A şoku değil, modelin sabit noktasını ölçüyor.** Zarar kaynağın büyüklüğünden neredeyse bağımsız: U2'de 11–16 mlr, U3'te 0,8–1,5 mlr TL. Karekök etkide borçlu fonların zorunlu satışı, tetikten bağımsız bir noktaya gider.
   Tetik eşiği durma kuralına bağlı: A1 Capital'in 75 mn TL'lik itfası kilitli kuralla 0,5 mn TL, sıkı kuralla 15,6 mlr TL üretir. Denetçi üç tur zorlayınca Pusula da 0 yerine 10,8 mlr TL çıkıyor.
   B modelinde A1'in zararı 0,01 mn TL. Büyük kaynağın "dış zararı" ayrıca kendi payı düşüldüğü için küçük görünür. Okunuşu: *borçlu ve yoğun örtüşen bir sistem, karekök etki altında küçük bir satışla bile bu büyüklükte zarar üretebilir.*
4. **Aralığı açan şey eksik hisse tek başına değil, eksik borçla birlikte karekök etkidir.** Tanı koşusu (kilitten sonra, manşete girmez), yedi koşunun toplamı, mn TL:

   | | U0 | U2 | U2, eksik fon borçsuz | U3 | U3, eksik fon borçsuz |
   |---|---:|---:|---:|---:|---:|
   | Model A | 722 | 68.950 | 4.131 | 5.897 | 1.690 |
   | Model B | 61 | 4.128 | 1.340 | 689 | 647 |

### Sıralama: bütün senaryolarda "modele bağlı"

| Senaryo | Oransal şok (%10) | Eşit şok (1 mlr TL, A1 Capital uygulanamaz) | Hüküm |
|---|---|---|---|
| U0-T0, U0-T1 | PARDUS, A1, HEDEF, BULLS, TERA, ATLAS, PUSULA | PARDUS, HEDEF, BULLS, TERA, ATLAS, PUSULA | iki şokta aynı; Y = 1,5, Y = 2 ve B'de değişiyor |
| U2-T0 | BULLS, PARDUS, HEDEF, ATLAS, TERA, A1, PUSULA | BULLS, ATLAS, PARDUS, HEDEF, TERA, PUSULA | iki şokta farklı |
| U3-T0 | A1, PARDUS, BULLS, HEDEF, ATLAS, TERA, PUSULA | PARDUS, BULLS, ATLAS, HEDEF, TERA, PUSULA | iki şokta farklı |

Kurucu sıralaması bulgu olarak kullanılamaz. U0'da PARDUS'un ilk sırada olması A (bütün Y) ve B'de korunuyor, ama Tera hedeflerden çıkarılınca çarpanı 1,57'den 0,0009'a iniyor: sonuç tek bir çifte dayanıyor.

### Alt sınır sınaması

U1–U3 zararı ≥ U0 zararı: 42 kaynak-hedef çifti × 3 senaryo × 2 zarar ölçüsü (kurucunun bütün fonları; yalnız görünen fonları) = 252 karşılaştırma, **0 ihlal**. T1 aynı sonucu verdiği için ayrıca sayılmadı; Pusula kaynaklı satırlar 0 ≥ 0'dır.
"Alt sınır" ifadesi kalır, ama yalnız bu üç senaryo ve x = %10, β = 0, Y = 1 noktası için sınanmıştır; genel ispat değildir.

### T1 ve T2: teminat

- **T1 %10 itfada hiçbir kaynakta tetiklenmiyor** (U0–U3), bu yüzden T0 ile aynı. Ters stres: 0,90 eşiğinde yalnız TERA, **x = %25,6 (104 mlr TL)**; diğer altısı %100 itfada bile tetiklenmiyor. 0,80 eşiğinde hiçbiri tetiklenmiyor.
  Koşul: U0, β = 0, Y = 1. Tanı (%5'lik adımla ilk tetik): TERA U2'de %25, U3'te %30, HKJ/KSA satır medyanıyla %25; diğerleri yine yok. **Pusula için geçersizdir**, çünkü hissesi görünmüyor.
- **T2 (borçlu ödemez; itfa yok, ortak şok)**, görünen fonların zararı:

| Kol | Kayıp %0 | Kayıp %100 | Tera payı (%100) |
|---|---:|---:|---:|
| Yalnız `TRYTALP00036` | 0 | 63,5 (doğrudan 58,6) | 63,5 |
| Yalnız özel sektör kâğıdı teminatlı, kurucu içi hariç (ara satır) | 0 | 13,1 | 10,7 |
| Yalnız hisse teminatlı | 14,3 | 14,3 | 11,3 |
| **Hepsi, kurucu içi repo hariç** | **14,3** | **90,7** | **85,3 (görünen NAV'ının %21,0'ı)** |
| Hepsi, kurucu içi repo dahil | 14,3 | 114,1 | 108,6 |

mlr TL. "Kayıp", hisse dışı teminatın değer kaybıdır. %100 ucunda kaldıraç kuralı (3. bölüm, 4) da çalışır; doğrudan kaybın üstüne zorunlu satış zararı biner.

- **Kurucu içi repo:** TLY'nin repo borcunun tamamı (23,35 mlr TL) TP2'nin ters reposuyla teminat, vade, sözleşme no, adet, faiz ve tutarda birebir eşleşiyor (236 satır): TP2, TLY'yi fonluyor. Aynı kurucunun içindeki alacak kurucu zararı sayılmaz. Eşleşme çıkarımdır, raporlar karşı tarafı yazmaz.
- **Hisse kolu:** `DSTKF` %20,0 düşer; zarar Tera 11,3, Pusula 2,7, Atlas 0,24 mlr TL. U3'te 19,9, U2'de 51,5 mlr TL (eksik fonlar dahil).
  Zararın **%99,9'u `Q/V > 1` bölgesinden** geliyor (64 mlr TL `DSTKF`, günlük hacmin yaklaşık 18 katı): karekök yasasının sınandığı aralığın dışında, büyüklük mertebesi olarak okunmalı.
- `TRYTALP00036` kolu TLY, TP2 ve TLV'dir. TMV SPK listesinde olmadığı için ağda yok; doğrudan tutar onunla 70,3 mlr TL olur.
- %0–%100 aralığı, gayrimenkul fonu ve özel sektör kâğıdı teminatının bilinmeyen değerinin iki ucudur, tahmin değildir.

### Karşı taraf (kilitten sonra okunan bildirimler; modeli değiştirmez)

| Fon | Bildirim | Tarih | İşlem | Karşı taraf |
|---|---|---|---|---|
| TLY | [1641186](https://www.kap.org.tr/tr/Bildirim/1641186) | 31.07.2026 | ters repo, 31.07–03.08, %43 | Tera Yatırım Menkul Değerler A.Ş. |
| TMV | [1641185](https://www.kap.org.tr/tr/Bildirim/1641185) | 31.07.2026 | aynı | aynı |
| TP2 | [1641187](https://www.kap.org.tr/tr/Bildirim/1641187) | 31.07.2026 | aynı | aynı |
| TLV | [1641188](https://www.kap.org.tr/tr/Bildirim/1641188) | 31.07.2026 | vaad sözleşmesi, 31.07–03.08, %43 | aynı |
| HKJ | [1641545](https://www.kap.org.tr/tr/Bildirim/1641545) | 31.07.2026 | ters repo, 31.07–03.08, %42,50 | İnfo Yatırım Menkul Değerler A.Ş. |
| PRY | [1585026](https://www.kap.org.tr/tr/Bildirim/1585026) | 06.04.2026 | ters repo, 06.04–13.04, %53,5 | Tera Yatırım Menkul Değerler A.Ş. |

Bildirimler **tutarı ve teminatı yazmıyor**. TLY ve TMV raporunda tek ters repo satırı `TRYTALP00036`'dır ve tarih ile oran bildirimle aynıdır; eşleşme güçlü bir çıkarımdır. TP2 ve TLV'de de borsa dışı satırın tarihi ve oranı tutuyor.
TP2'nin %59,5 **faizli** `DSTKF` teminatlı repolarının (44,8 mlr TL, fonun %25'i) karşı tarafı **bilinmiyor**. PRY bildirimi nisan tarihlidir, 31.07 için kanıt değildir. T2'deki "aynı borçlu" varsayımı `TRYTALP00036` kolunda bu bildirimlerle uyumludur; borçlunun ödemediği anlamına gelmez.

### Kanal payları

U0'da zararın tamamı **ortak hisse** kanalından geçiyor. Fon payı kanalı kurucular arasında U0'da 0, U2'de 1,2 mlr TL (%1,8), U3'te 0,1 mlr TL (%1,7). Teminat kanalı %10'da 0, çünkü T1 tetiklenmiyor.
U2 ve U3'teki tek büyük kurucular arası pay bağı **TLY (Tera) → HMV (Hedef)**, 12,5 mlr TL. Değer kaybı hem HMV'nin kurucusunda hem tutan Tera'da yazılır; ek ekonomik kayıp değil, aynı kaybın geçişidir. U0'da sıfır görünmesi, HMV'nin portföyü okunamadığı için değerinin sabit tutulmasındandır; bağ yok demek değildir.

### Karşı-olgusal (U0-T0, yedi koşunun toplam dış zararı, taban 722 mn TL)

| Kural | Fon düzeyi, hisseye dağıt | Fon düzeyi, nakde çevir | Kurucu düzeyi, hisseye dağıt | Kurucu düzeyi, nakde çevir |
|---|---:|---:|---:|---:|
| K1 (%5/%20) | +%51 | −%56 | +%31 | −%7 |
| K2 (dolaşımın %8'i) | −%3 | −%82 | +%8 | −%83 |
| K3 = K1 + K2 | +%23 | −%88 | +%4 | −%83 |
| K2, dolaşımın %2'si (duyarlılık) | −%25 | −%94 | −%25 | −%95 |
| K3, dolaşımın %2'si (duyarlılık) | −%16 | −%96 | −%25 | −%95 |

**Bu dar ağda (%28 hisse kapsamı, zararın %95'i tek çift) ve %10 itfada, kırpılan tutarı hisseye dağıtan kol %5/%20 ve %8 sınırlarında bulaşmayı çoğu hücrede artırıyor; sınır %2'ye inince azaltıyor.** Kırpılan tutar başka hisselere dağılınca kurucuların ortak hissesi çoğalıyor; aynı kural kaynağın kendi zararını düşürüyor (K3 fon düzeyi −%71).
%8 sınırında belirgin azalma yalnız parayı hisse dışında tutan nakit kolunda.
**Kuyrukta yön ters:** T2 hisse kolunda (taban 14,3 mlr TL) K1–K3 zararı hisseye dağıtımda %9–21, nakitte %9–23 azaltıyor. Genel "sınır işe yaramaz" sonucu çıkarılamaz.
`OZATD`'nin dolaşım ölçüsü yerine sermayesi alınırsa fon düzeyi K1 +%79, K2 +%12, K3 +%46: K1 ve K3'te artış sürüyor, K2'nin işareti (ana ölçüde −%3) değişiyor.

**K4** (para piyasası fonunda hisse ve ilişkili fon teminatı yok): %10 itfada etkisiz, çünkü teminat zaten tetiklenmiyor. T2'de etkisi büyük: hisse teminatlı kol 14,3'ten **0,58 mlr TL'ye** iniyor (−%96). Kalan, para piyasası fonu sınıfında olmayan KSA'nın 0,59 mlr TL'lik reposundan gelir; zararı KSA değil, teminat satışının düşürdüğü `DSTKF`'yi tutan Tera yazar. U2'de 51,5 → 17,5, U3'te 19,9 → 1,8 mlr TL,
`TRYTALP00036` kolunun doğrudan tutarı 58,6'dan 32,2 mlr TL'ye (kalan TLY'dir; serbest fon olduğu için kapsam dışı).

### Kapasite (ayrı ölçü, sıralamaya girmez)

%10 itfada bütün kaynaklar 3 günde ödeyebiliyor (nakit, repo ve günlük hacmin %20'si kadar satış birlikte yeterli). %25 itfada, günlük hacmin %20'siyle 3 günde ödenemeyen pay: BULLS %21, TERA %4. `TRYTALP00036` ve özel sektör kâğıdı teminatlı alacak 3 günde nakde dönmezse TERA'da %36. Hacmin %10'uyla satılırsa aynı durumda %10 itfa bile TERA'da %13 eksik kalıyor. 20 günde hacmin %20'siyle hepsi ödeniyor.

### Post-hoc karşılaştırma

Tera kaynaklı U0-T1 (x = %10; T1 tetiklenmedi, yani T0 ile aynı) hisse düşüşü ile 16.09→14.10.2026 gerçekleşen düşüşün sıra korelasyonu 0,26 (39 hisse): zayıf, model doğrulaması sayılmaz. Gerçekleşen düşüşte 39 hissenin 2'si eşit sıralı; taban kilidinin sıralamayı ne kadar bozduğu ölçülmedi.

### Koşu sonrası düzeltmeler

Bağımsız denetçi modeli yalnız bu belgeden kendi koduyla kurdu: U0 sütunları tuttu; U2 ve U3'te %1–2 fark ile aşağıdaki ilk dört hata çıktı.

| Düzeltme | Önce | Sonra |
|---|---|---|
| **Durma ölçütü** kilitli kuraldan sıkıydı (satış da bitsin istiyordu) | U2-T0 A1 Capital 15.795 mn TL, U2 sıralamasında 1. | 0,5 mn TL, 6. |
| **Kurucu içi zarar** eksik hedefli paylarda (DFI → ABG, BAC) iki kez sayılıyordu | U2 HEDEF 12.951, U3 HEDEF 874 mn TL | 12.755 ve 860; U0 değişmedi |
| **T2 %100 ucu** kurucu içi repoyu zarar sayıyor, kaldıraç kuralını atlıyordu | hepsi 109,3 mlr TL (Tera 103,9) | 90,7 mlr TL (Tera 85,3) |
| **Üç denetim** hiçbir şey sınamıyordu (31.07 kesimi, mutabakat) veya dardı (tekdüzelik) | | bozuk panel kesilmeden veriliyor; dışlanan raporlar sınanıyor; dış zarar U0–U3'te sınanıyor. Hepsi geçti |
| **Durma ölçütü, TERA U0** | 30,2 mn TL | 29,8 mn TL |

**Medyan hacim.** Medyanı 0 olan hissede (`ISKUR`, yalnız U3) sıfıra bölme vardı; ortalama hacim kullanılıyor. Temmuz sayıları değişmedi.

**K4 işareti.** Para piyasası fonu listesi yanlış sütundan okunduğu için K4 hiçbir fona uygulanmıyordu. Önce: T2 hisse kolu 14,3 mlr TL (değişim yok); sonra: 0,58 mlr TL. Başka hiçbir sayı değişmedi; denetime `k4_ppf_teminati_kalkti` eklendi.


**β.** `β > 0` iken fiyat düşüşünden kazanan kısa vadeli pozisyon (HDA) eksi itfa üretiyordu; muhasebe denetimi bunu yakaladı (1,2e-7, sınır 1e-9). Kazanç artık itfa doğurmuyor. Manşet değişmedi; yalnız β satırları en çok milyonda 3 oynadı
(U0-T0 β = 1 HEDEF 0,02820237 → 0,02820238; U3-T0 β = 1 PARDUS 10,288146 → 10,288147). Düzeltme sonrası azami hata 2,8e-16.

### Duyarlılık: 31.08.2026 (post-hoc yayım)

47 fon; büyüklük kapsamı %66,5, hisse kapsamı %39,3. Bütün denetimler geçti. Hücre: 1 TL itfa başına dış zarar (toplam, mn TL).

| Kaynak | U0-T0 = U0-T1 | U2-T0 | U3-T0 |
|---|---:|---:|---:|
| TERA | 0,0012 (68) | 0,16 (9.218) | 0,038 (2.146) |
| PUSULA (hissesi görünmüyor) | 0 | 0 | 0 |
| HEDEF | 0,0048 (21) | 1,29 (5.642) | 0,17 (735) |
| ATLAS | 0,0001 (0,9) | 0,97 (5.878) | 0,10 (586) |
| PARDUS | 0,58 (625) | 5,68 (6.126) | 1,23 (1.332) |
| BULLS | 0,0009 (0,3) | 17,5 (6.232) | 2,26 (808) |
| A1 CAPITAL | 0,0020 (0,1) | 0,007 (0,5) | 8,82 (585) |

Aynı tablo: U0'da PARDUS → Tera çifti baskın, sıralama yine "modele bağlı", alt sınır ihlali 0. T1 yalnız TERA'da, x = %35 (200 mlr TL). T2 hisse kolu 26,0 mlr TL (Tera 18,8, Pusula 6,5); hepsi 26,0–96,6 mlr TL (kurucu içi 19,0 mlr TL hariç); K4 ile hisse kolu 1,4 mlr TL.
HEH'in net açığa satışı (117 mn TL) kısa vadeli gibi ele alındı: fiyat düşünce kazanır, satılmaz. Temmuz ağında açığa satış yok.

### Ek şerhler

- **K1–K3 resmi kuralın aynısı değildir (26.12.2026 notu).** Rehber'in resmi metni sonradan okundu ([Modül 7](MODULE7.md), bölüm 1): dolaşım kademeleri %8/%6/%4/%2'dir ve
  serbest fonlarda BIST 30 payları bu sınırlara girmez (4.3/2-b). `DSTKF` temmuzda BIST 30'daydı (ikincil kaynak). Kilitli kollar her hissede %8 kullanır ve muafiyet tanımaz; bu yüzden tablo
  "bu sınır biçimi" için okunur, Rehber'in etkisi diye okunmaz. Yeniden koşulmadı.
- İş Yatırım'ın halka açık değeriyle `OZATD`'de görünen fon payı fiili dolaşımın 2,07 katı (sermayenin %27,6'sı): dolaşım ölçüsü bu hissede fonun payını içermiyor olabilir. K2 sınırı ve U3 ağırlığı bu ölçüye dayanır.
- Oynaklık, bölünme ve temettüye göre **düzeltilmiş** kapanışın log getirisinden hesaplanır (Modül 2 ile aynı).
- Rapordaki `KARCL` ve `MASFN` (64,4 mn TL) 30–31 Temmuz'da işlem görmeye başladığı, oynaklığı hesaplanamadığı için sabit tutuldu.

## Kaynaklar

- KAP portföy dağılım raporları (bildirim numaraları `module3_coverage.csv` içinde) ve Fintables kopyaları; TEFAS bilgi ve varlık dağılımı; İş Yatırım günlük veri.
- [SPK Bülteni 2026/61](https://spk.gov.tr/data/6aac56ff8f95db07100fd82d/2026-61.pdf)
- Greenwood, R., Landier, A. ve Thesmar, D. (2015). Vulnerable banks. *Journal of Financial Economics*, 115(3), 471–485.
- Coval, J. ve Stafford, E. (2007). Asset fire sales (and purchases) in equity markets. *Journal of Financial Economics*, 86(2), 479–512.
