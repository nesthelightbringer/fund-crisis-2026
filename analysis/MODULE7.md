# Modül 7: Politika karşı-olgusalı (FSB 2023 itfa araçları)

> **Deneme.** Varsayıma bağlı bir karşı-olgusal simülasyondur. "Şu kadar zarar önlenirdi" hükmü, usulsüzlük tespiti veya nedensellik kanıtı değildir.
> **Durum: tasarım 25.12.2026'da kilitlendi, simülasyon koşuldu, Neon High itirazları ve bağımsız Opus High son denetimi işlendi.** Bölüm 1–10 ve 12 kilitli metindir, sonuçtan sonra değiştirilmedi. Sonuç bölüm 13'te, koşu sonrası her karar ve denetim bölüm 14–17'dedir.

Soru: FSB (2023) araçları krizden önce devrede olsaydı `TLY` (yoğun hisse fonu) ve `TP2` (teminata bağlı para piyasası fonu) üzerinde **ilk çıkan avantajı** ve **zorunlu satış kaybı** ne kadar değişirdi, araçlar nerede çalışmaz hale gelirdi?

## Sonuç özeti

Ana nokta: 31.07.2026 portföyü, `Y = 1`, `α = %20`. "Kilit yok / 5 gün kilit" ayrımı varsayımdır, ölçüm değildir.

1. **Kilit yokken fiyat araçları avantajı azaltır (ayarlısı siler), zararı silmez.** %10'luk itfada ilk çıkan avantajı 3,9 puandır; 20 günlük ihbar bunu sıfırlar, %2 swing 1,6'ya indirir. Ama zorunlu satış kaybı 7,7 mlr TL'den yalnız 7,6'ya iner (İ20 7,55; ST2 7,61; 7,54 yalnız S\* ve SD'nindir). Zarar azalmaz, yalnız kimin ödediği değişir. Bu sonuç etkinin kalıcı olduğu varsayımına bağlıdır: üçte biri geçiciyse ihbar da çıkana fazla ödetir (−1,2 puan).
2. **Herkes aynı gün çıkarsa, 5 günlük taban kilidinde gerçekçi swing yetmez.** Avantaj 45,7 puana çıkar. Onu silen indirim %29'dur; resmi fiyata bakan yönetici %3,3 hesaplar. %2'lik swing avantajı yalnız 3,1 puan düşürür. Sorun indirimin tavanından önce, bayat fiyattır. Aynı itfa 10 güne yayılırsa avantaj 11,2 puana düşer ve %10 swing onu siler.
3. **Kilitte işe yarayan, fiyatı ertelemektir.** Kilitten uzun ihbar avantajı kırar (koşul gereği: `ihbar ≥ kilit`): 5 günde 1,6, 20 günde 0 puan. Bedeli bekleme süresidir: ödeme 10. ve 23. günde biter; İ5'te vadede %18 yine ödenemez. Kilit 10 güne çıkarsa 5 günlük ihbar da yetmez (37,9 puan). Uzun valör ise fiyatı erkenden sabitlediği için (tanım gereği, aynı satışla) avantajı ve kaybı değiştirmez, yalnız vade açığını azaltır.
4. **Kilit yokken toplam kaybı azaltan tek grup, baştan konan yoğunlaşma sınırıdır.** Rehber sınırı kaybı 7,7'den 1,7 mlr TL'ye indirir. (Kilitte ihbar da kaybı %22 azaltır, çünkü çıkan bayat fiyat üzerinden fazla para talep etmez; %25'lik itfada bu %17'dir.) Sınırın kilitteki yararı ise **hangi hisselerin kilitlendiği varsayımına** bağlıdır: yalnız eski 12 hisse kilitlenirse avantaj 45,7'den 8,0 puana iner; bütün hisseler kilitlenirse 43,2'de kalır.
5. **`TP2`'de (modelde tahakkuk varsayıldığı için) sorun itfa maliyeti değil, görünmeyen alacak kaybıdır.** Repo karşılıkları ödenmezse gereken indirim %4–27 arasındadır (`T3`, 0 ve 5 gün kilit) ve NAV bunu göstermez. Fon bu durumda en çok %40'lık itfayı ödeyebilir (bütün tahvil ve kira sertifikalarını %5 iskontoyla satarsa %59). `TLY` de ödemezse bu %27'ye iner.

**En zayıf nokta:** %10'luk itfa sonucu tampon varsayımına çok bağlıdır. Net tampon (%1,9) yerine brüt tampon (%14,6) veya 31.08 portföyü (%12,3 tampon) alınırsa, kilit yokken satış hiç gerekmez ve avantaj sıfırdır; `L = 5` kilidinde de zorunlu satış kaybı (`Z + M`) sıfır olduğundan ihbarın kaybı %22 azaltması bu kollarda ölçülemez. %25'lik itfada yön korunur.

**Tasarım kör değildir.** Krizin sonucu, Modül 2'nin taban kilidi sayıları ve Modül 3'ün bulguları biliniyordu. Bu yüzden parametreler gerçekleşen fiyata göre ayarlanmaz, etiket kuralları (bölüm 8) sonuçtan önce sabitlenir.

## 1. Kurallar: metin ne diyor?

### FSB (2023)

[Revize öneriler](https://www.fsb.org/uploads/P201223-1.pdf), 20.12.2023:

- **Öneri 3, fon sınıfları:** varlığın %50'sinden fazlası likitse günlük itfa uygundur; %50'sinden fazlası "az likit" ise günlük itfa ancak seyrelme önleyici araçla sürebilir; %30'undan fazlası "likit olmayan" ise itfa seyrekleşir ve/veya uzun ihbar ya da valör süresi istenir. Oranlar yol göstericidir.
- "Likit olmayan": olağan piyasada bile satışı **günler değil haftalar veya aylar** süren varlık.
- **Öneri 5:** araç, piyasa etkisi dahil açık ve örtük maliyeti çıkana yükler. Tasarım ayrıntısı IOSCO rehberindedir (site 403 verdi, **okunamadı**).
- **İhbar ve valör farklıdır** (dipnot 19): ihbarda çıkan, sürenin **sonundaki** fiyatı alır; valörde fiyat baştan sabittir, yalnız ödeme gecikir.
- FSB, sektör geneline asgari likit varlık oranı **koymadı**; böyle bir eşiğin erken çıkışı teşvik edebileceğini yazdı. "Likidite kovası" bu yüzden burada FSB kuralı değil, %30 göstergesinden türettiğimiz senaryodur.
- Yalnız kapı ve askıya alma gibi miktar araçlarına dayanmak, kısıt beklentisiyle itfayı artırabilir (Öneri 4).

### SPK Rehberi (28.08.2026, 52/1589)

[Resmi metin](https://spk.gov.tr/data/6a91fe7d8f95db1fb01ff366/Yat%C4%B1r%C4%B1m%20Fonlar%C4%B1na%20%C4%B0li%C5%9Fkin%20Rehber.pdf), madde 4.3 (serbest fonlar) ve 4.9 (para piyasası fonları):

| Kural | Metin | Modelde |
|---|---|---|
| 4.3/1-a | Portföyün %5'ini aşan araçların toplamı ≤ %20 ("ilk beş hisse" sınırı değildir) | Evet |
| 4.3/1-c | Tek fon, ihraççının fiili dolaşımının en fazla %8'i (dolaşım oranı < %25), %6'sı (%25–50), %4'ü (%50–75), %2'si (> %75). Aynı yöneticinin fonları toplamı: %16, %12, %8, %4 | Tek fon sınırı ana; yönetici toplamı duyarlılık |
| **4.3/2-b** | **BIST 30 payları bu sınırların dışındadır** | Evet, ana kol |
| 4.3/1-b, f | İlişkili ihraççı ve aynı grup ≤ %20 | Hayır: grup eşlemesi doğrulanmadı, model kuraldan gevşektir |
| 4.3/7 | Serbest fon, likidite riski için birim pay hesaplama sıklığını ve iade esaslarını KAP ilanıyla, olağan bekleme süresi olmadan değiştirebilir | İhbar süresi kolunun hukuki karşılığı olabilir |
| 4.3/8 | Aşan pozisyonlar 31.12.2026'ya kadar kademeli azaltılır (sonradan uzatıldı, haber) | Geçiş modellenmez, sınıra uyulmuş portföyden başlanır |
| 4.9/b | Para piyasası fonunda pay senedi ters reposu ≤ %25; işleme konu varlığa **ek** teminat ≥ işlemin 2/3'ü, bunun ≥ 1/3'ü kamu kâğıdı | Vaka B, teminat kolu |

- Rehber metninde swing pricing, seyrelme önleyici ücret veya itfa kapısı geçmiyor; çıkış komisyonu yalnız açıklama yükümlülüğünde anılıyor. Bu, mevzuatın tamamı için bir iddia değildir; Fon Tebliği ayrıca taranmadı.
- **`DSTKF` muaftı.** 01.10.2026'da BIST 30'dan çıkarıldı ([haber](https://www.borsatek.com/bist-dorduncu-ceyrek-endeks-degisiklikle/)); bu tek değişiklikti, yani üçüncü çeyrekte listedeydi. [Resmi dördüncü çeyrek listesinde](https://www.borsaistanbul.com/datum/hisse_endeks_ds.csv) `TLY`'nin hisselerinden yalnız `YKBNK` var.
  Demek ki `TLY`'de iki muaf hisse vardır. Haber 22 Eylül tarihlidir ama temmuzdaki bir durumu gösterir; çeyrek içi değişiklik dışlanamadı.
- Bu iki nokta **Modül 3'ün K1–K3 kollarında yoktur** (her hissede %8, muafiyet yok). E2 kolu o varsayımla kıyas içindir.

### Fonların itfa düzeni

`TLY` [bilgi formu](https://kap.org.tr/tr/api/file/download/4028328d9ec11d42019ecab064f3139e): günlük alım satım; 13:00'e kadar verilen satım talimatı **ilk hesaplanacak** fiyattan yapılır. Nakit T+2 ([BloombergHT](https://www.bloomberght.com/yatirim-fonlari/tera-portfoy-birinci-serbest-fon-tly), ikincil kaynak). Formda çıkış ücreti görülmedi.
`TP2`'nin valörü doğrulanmadı; Vaka B valöre bağlı değildir.

## 2. Veri

Yeni ham piyasa verisi yok. Ana tarih **31.07.2026** (rapor 03.08'de yayımlandı); duyarlılık 31.08.2026.

**`TLY`** (`module2_positions`, `module2_balance`, `module2_dtl_ana_31tem`), fon toplam değeri 222,1 mlr TL:

| Kalem | mlr TL | Pay |
|---|---:|---:|
| Hisse (22 kod) | 181,8 | %81,8 |
| Net tampon: ters repo + mevduat + hazır değer + alacak − repo borcu (23,35) − diğer borç | 4,2 | %1,9 |
| Diğer (HMV payı 12,5; borçlanma aracı 10,8; kira sertifikası 12,8; vadeli teminatı) | 36,1 | %16,3 |

- Diğer kalemler satılmaz, değeri ana kolda sabittir. `KARCL`'ın σ'sı yok (6 mn TL), 31.08'de `CITAS` panelde yok (1,7 mn TL): ikisi de sabit tutulur, satılmaz.
- **FSB sınıfı ölçüye bağlı.** Hacmin %20'siyle satışı 10 iş gününü aşan 12 hisse fonun %80,9'u; pozisyon ölçüsüyle fon üçüncü sınıftır (günlük itfa uygun değil).
  Bunların en büyük beşi (fonun %68,4'ü) Amihud ile evrenin en likit %8'inde görünüyordu (Modül 2). Hisse ölçüsüyle bakan bir yönetici fonu ilk iki sınıfa koyabilirdi. FSB pozisyon büyüklüğünü açıkça ayırmaz.

**`TP2`** (`module3_funding`, `module3_collateral`, `module3_balance`), fon toplam değeri 179,4 mlr TL:

| Sepet | mlr TL | Pay |
|---|---:|---:|
| R1: `DSTKF` teminatlı ters repo (teminat/borç 0,9645; 25,37 mn pay) | 44,8 | %25,0 |
| R2: `TRYTALP00036` teminatlı ters repo (piyasa fiyatı yok) | 26,0 | %14,5 |
| R3a: `TLY`'ye verilen repo (Modül 3 eşleşmesi, çıkarım) | 23,3 | %13,0 |
| R3b: diğer ters repo | 12,1 | %6,7 |
| N: BPP, mevduat, katılma hesabı, hazır değer | 35,9 | %20,0 |
| M: borçlanma aracı ve kira sertifikası | 37,5 | %20,9 |

Kalan −%0,1 borçtur.

## 3. Vaka A: `TLY` modeli

Gün adımlı, rastgelelik içermeyen, tek fonlu model. İki grup vardır: 1. gün itfa talebi veren `x` (NAV payı) ve kalan `1 − x`. Fonlar arası bulaşma yoktur (Modül 3'ün konusu).

**Gün sırası:** (1) dışsal fiyat, (2) önceden bilinen yükümlülük için satış, (3) kapanış ve NAV, (4) o günkü talebin fiyatlanması, (5) vadesi gelen ödeme.
Baz düzende talep 1. günün NAV'ından fiyatlanır, satış 2. günde başlar, ödeme 3. gündedir. **İlk çıkan avantajı bu sıradan doğar:** fiyat, satışın etkisinden önce sabitlenir (Capponi–Glasserman–Weber zaman çizelgesi).

**Satış.** Önce net tampon, sonra hisse. Her hisseden günlük en çok `α·V_k`; ihtiyaç kapasiteden azsa hepsi aynı oranda küçülür (Modül 2'nin "şelale"si). Yetmeyen tutar ertesi güne devreder.

**Fiyat.** `P_k,t = P_k,0 · e_t · exp(−Y·σ_k·√(Q_k,t/V_k))`. `Q`: kümülatif satış (başlangıç fiyatıyla TL), `V`: 20 günlük ortalama hacim, `σ`: 60 gün. Satış geliri gün başı ve sonu fiyatının ortalamasıyla yazılır.
Fonun son satışından sonra üs `φ` ile çarpılır (ana `φ = 1`, etki kalıcı). `e_t`: dışsal bileşen, olağan rejimde 1.
Günlük kapasite **adet** olarak sabittir (`α·V_k/P_k,0`); fiyat düşünce satılabilecek adet artmaz. Kendi satışı hisseyi bir günde %10'dan fazla düşürecekse o günkü adet sınıra kadar kısılır.
Son gün satılacak adet, ortalama fiyat adede bağlı olduğu için kök bulucuyla çözülür.

**Taban kilidi (L).** Modül 2'ye göre çöküşü satış etkisi değil, alıcının kaybolması açıklıyor; kendi satışı günlük %10 sınırına nadiren ulaşır. Bu yüzden kilit **dışsaldır**: 1. gün gizli değer `δ = 1 − 0,9^L` kadar düşer,
resmi fiyat 1.–L. günlerde her gün %10 iner ve bu günlerde satış sıfırdır. Resmi NAV, `L`. güne kadar gizli değerin üstündedir: **bayat fiyat**.
**Kapsam:** `TLY`'nin 31.07'de satışı 10 iş gününü aşan 12 hissesi. Liste sabittir (31.08 duyarlılığında aynı ölçütle o günün portföyünden kurulur); E1–E3'te pozisyon küçülse de aynı hisseler kilitlenir, sonradan eklenen hisseler kilitlenmez. Bu, çeşitlendirmenin yararını kısmen varsayımla verir; bu yüzden E1–E3 satırları "bütün hisseler kilitli" koluyla yan yana yazılır.

### Ölçüler

`V_ref`: aynı dışsal fiyatlarla `x = 0` koşusunun ölçüm günündeki pay değeri (tampon eksiyse borç için yapılan zorunlu satış referansta da vardır). Ölçüm günü: ödeme, satış ve kilit bittiğinde; en geç 250. iş günü.
250. günde ödenmemiş itfa fonun borcu olarak kalır: çıkanın alacağına ve kalanın değerinden düşülene aynı tutar yazılır. Varlık yetmezse kalan 0, çıkan eldeki varlığı orantılı alır; hücre "iflas" işaretlenir.

| Ölçü | Tanım |
|---|---|
| Çıkanın kazancı `G` | (çıkanın eline geçen − V_ref) / V_ref |
| Kalanın seyrelmesi `D` | (V_ref − kalanın pay değeri) / V_ref |
| **İlk çıkan avantajı `A`** | `G + D`, NAV puanı |
| **Zorunlu satış kaybı** | `Z` (satılanın, son dışsal fiyata göre değer kaybı) + `M` (elde kalanın fiyat etkisiyle değer kaybı); `x = 0` koşusuna göre fark, TL ve `V_ref` payı |
| Ödeme | vadede ödenemeyen pay, ödemenin bittiği gün, çıkanın bekleme günü |
| İkincil: son çıkanın değeri | kalan portföyün tamamı aynı kuralla satılırsa pay başına ele geçen |

**Muhasebe kimliği:** `(1 − x)·D = x·G + (Z + M)/V_ref` (`G`, birden çok dilimde ağırlıklı ortalama; `Z`, `M` ve `V_ref` başlangıç NAV'ı cinsinden). Anlamı: bir araç `Z + M`'yi küçültmüyorsa zararı azaltmaz, yalnız **kimin ödediğini** değiştirir. Her sonuçta "paylaşım" ve "toplam kayıp" ayrı yazılır.

### İki swing eşiği

- **Eşitleyen `s*`:** `A = 0` yapan indirim. Çıkan ile kalan aynı değeri alır, kalan yine zarar eder.
- **Tam telafi `s_c`:** `D = 0` yapan indirim. Kimlikten `s_c = 1 − V_ref/V_f + (Z + M)/(x·V_f)` (`V_f`: talebin fiyatlandığı resmi NAV); ilk terim bayat fiyatı, ikincisi satış kaybını geri alır. Elde kalan portföyün değer kaybını da çıkana yükler; teorik uçtur, politika önerisi değildir.
- İkisi de `Z` ve `M` indirime bağlı olduğu için `s ∈ [0, 1]` üzerinde simülasyon içinden kökle bulunur. `s_c`'nin kökü yoksa "%100'le bile telafi edilemiyor" yazılır; iflas hücrelerinde ikisi de tanımsızdır.

### Yatırımcı tepkisi

`x = min(1, x₀ + β·max(0, A(x)))`, `A` ondalık. `[x₀, 1]` üzerinde 0,1 puanlık taramayla **en küçük ve en büyük** sabit nokta bulunur. `x₀`: araçtan bağımsız nakit ihtiyacı. FSB'nin uyarısı da budur: araç "nakde kaçış" itfasını azaltmaz.
**İki koşu eşiği** (`β` 0–20 aralığında aranır, yoksa "yok"): `β_m`, en büyük sabit noktanın `2·x₀`'ı aştığı ilk `β` (koşu **mümkün**, herkes beklerse gerçekleşir); `β_c`, en küçüğünün aştığı ilk `β` (koşu **kaçınılmaz**).
β'nın Türkiye için ölçümü yoktur; bu yüzden sonuç bir tahmin değil, araçların bu eşikleri ne kadar yukarı ittiğidir.

## 4. Araçlar

| Kod | Araç | Ayrıntı |
|---|---|---|
| B0 | Baz | T+2 ödeme, önlem yok |
| ST | Tam swing, sabit | `s` = %1, 2, 3, 5, 10; eşik yok |
| SK | Kısmi swing | net çıkış > %1 ise %2; net çıkış > %3 ise %3 |
| SD | Dinamik swing | yönetici `s*`'ı fiyatlama günü **resmi fiyat, `L = 0`, `Ŷ = 1`, `φ̂ = 1`** varsayarak hesaplar, talebi (`x`) bilir; tavan %2, %10, tavansız |
| S\* | Kusursuz swing | gerçek `s*`; yalnız teorik kıyas |
| G | Kapı | günde en çok **başlangıç** paylarının %5'i, %10'u; fazlası orantılı ertelenir, yapıldığı günün fiyatını alır, iki gün sonra ödenir. Fon yalnız kabul edilen dilim için satar (ön satış duyarlılıkta) |
| İ | İhbar süresi | `n` = 5, 10, 20 iş günü. Talep 1. gün, satış **2. günden itibaren ihbar süresi içinde**, fiyat `1 + n`. günün NAV'ı, ödeme iki gün sonra |
| UV | Uzun valör | fiyat 1. günün NAV'ı, satış 2. günden, ödeme 21. gün; ihbarla farkı göstermek için |
| İ+S | Birleşik | İ10 + SD (tavan %10, fiyatlama gününde) |
| E1 | SPK Rehberi, metne göre | kademeli dolaşım sınırı, sonra %5/%20; BIST 30 muaf (yeniden yatırımda da) |
| E2 | Muafiyetsiz Rehber | E1, muafiyet yok (Modül 3 K3'e yakın) |
| E3 | FSB %30 göstergesi | 31.07'de satışı 10 iş gününü aşan 12 hissenin toplamı fonun ≤ %30'u; liste kırpmadan önce sabitlenir, kırpma sonrası oran ayrıca yazılır |

- **Swing aralığının dayanağı:** ABD kuralında tavan %2 (SEC 2016), İngiltere'de fonlar çoğu kez kendine %2 tavan koyuyor ([FCA 48](https://www.fca.org.uk/publication/occasional-papers/occasional-paper-48.pdf)); SEC'in 2022 önerisinde net çıkış eşiği %1. %10, gerçekçi aralığın üst ucudur.
- **E1–E3 kırpma:** aşan tutar iki kolda dağıtılır: *hisse* (fonda olmayan hisselere fiili dolaşım ağırlığıyla, sınırlar aşılmadan) ve *nakit*. Nakit kolu tampon etkisi yüzünden kuralı olduğundan güçlü gösterir; ikisi hep yan yana verilir.
  %5/%20 kırpması Modül 3 kuralıdır: %5'i aşanlar küçükten büyüğe %5'e iner, tek kalırsa %20'ye. HMV payı da araç sayılır. Tek tek borçlanma araçları %5'in altındadır. E3'te aşan hisseler orantılı küçülür. NAV korunur, fiyatlar değişmez.
  Yeni hissede üst sınır fonun %5'i ve kendi dolaşım kademesidir; kapasite dolarsa kalan nakde yazılır ve tutarı bildirilir.
- **`OZATD`:** verideki fiili dolaşım fon payını dışlıyor görünüyor (fon payı %206). Ana kol veriyi kullanır; duyarlılıkta payda sermayedir (Modül 3 ile aynı).
- `TLY`'nin alımları bu fiyatları kısmen oluşturmuş olabilir; sınır erken uygulansaydı başlangıç fiyatı da farklı olurdu. Model bunu ölçmez.

## 5. Vaka B: `TP2`, kırılganlık sınırı

NAV tahakkukla yazılır; repo alacağı ödenmeyene kadar değer kaybı görünmez. Alacakların gizli kaybı `Λ = Σ w_j·ℓ_j` ise, swing `s` altında:

`A = (Λ − s) / [(1 − x)(1 − Λ)]`, dolayısıyla `s* = Λ`; ödenebilen en büyük itfa `x_max = min(1, x̄ / (1 − s))` (`x̄`: vadede nakde dönen pay). Payda `1 − Λ`, Vaka A'daki `V_ref`'tir.

Bu iki satır cebirdir, sonuç değildir. Söylediği:

1. Gereken indirim **işlem maliyeti değil, değer düşüklüğüdür**. Satış olmadığı için işlem maliyetinden hesaplanan swing sıfır çıkar; araç sinyal üretmez.
2. `s*` yatırımcı sayısına değil, gözlenmeyen `Λ`'ya bağlıdır. `Λ` biliniyorsa doğru araç swing değil, değerlemenin düzeltilmesidir.
3. Swing nakit üretmez; `x_max`'ı ancak `1/(1 − s)` kadar büyütür.

**Izgara.** R1 kaybı: `ℓ₁ = max(0, 1 − c·(1 − δ)·(1 − Ī))`, `δ = 1 − 0,9^L`, `Ī`: teminat satışının **ortalama** karekök etkisi (0'dan `Q`'ya integral), nakde dönüş süresi `L + Q/(αV)`. En çok kalan borç kadar satılır. R2 kaybı `ℓ₂` ∈ {0, %50, %100}: fiyat yok, nokta tahmin verilmez.

| Senaryo | Ödemeyen |
|---|---|
| T0 | yok |
| T1 | yalnız R2 |
| T2 | yalnız R1 (teminat satılır) |
| T3 | R1 + R2 |
| T4 | R1 + R2 + R3a (`TLY` ödeyemiyor; kayıp %0 ve %100 uçları) |

R3b hep öder (iyimser). M satılmaz; duyarlılıkta %0 ve %5 iskontoyla satılır (kapalı formül o kolda geçmez, kayıp `Λ`'ya eklenir). Olasılık atanmaz.

**Araçlar:** swing %2, %10 ve `s*`; ihbar 5/10/20; **yan cep** (sorunlu sepet ayrılır, kalanı itfaya açık; FSB'nin miktar araçları listesinde); **teminat kuralı** (4.9/b: `DSTKF` payına ek 2/3 teminat, bunun 1/3'ü kamu kâğıdı, kalanı BIST 30 payı);
**K4** (hisse ve ilişkili fon teminatı yok, R1 ve R2 yerine kamu kâğıdı teminatlı repo). Teminat kuralında satış sırası: kamu kâğıdı (aynı gün, kayıpsız), BIST 30 payı, `DSTKF`. Ek payların bileşimi bilinmediği için iki uç verilir: kilitlenmez ve düşmez; `DSTKF` ile aynı `L` kadar kilitlenir ve düşer.

## 6. Parametreler

| Parametre | Ana | Duyarlılık | Dayanak |
|---|---|---|---|
| İlk itfa `x₀` | %10 | %5, %25, %50 | Modül 2–3 |
| Fiyat etkisi `Y` | 1 | 0,5; 1,5; 2 | Modül 2–3 (`Y = 2`: gerçek hacim ölçülenin dörtte biri) |
| Katılım `α` | %20 | %10 | Modül 2 |
| Kilit `L` (gün) | 0 ve 5, yan yana | 3, 10, 20 | `L = 20` gerçekleşene yakın, **post-hoc** işaretli |
| Tepki `β` | 0 | 0,5; 1; 2; 5 | ölçülmedi |
| Tampon | net (%1,9) | brüt (%14,6), repo borcu Modül 3'teki gibi orantılı geri ödenir; ters repo ödenmez (−%12,6) | Modül 2 |
| "Diğer" kalemin gizli değer kaybı | 0 | %20, resmi NAV'da görünmez | varsayım |
| Satış sırası | önce nakit, sonra şelale | orantılı dilim; tampon korunarak | Modül 2 |
| Kalıcı etki `φ` | 1 | 2/3 | varsayım |
| Talep yolu | tek gün | 10 iş gününe eşit yayılı | varsayım |
| Kilit sonrası hacim | %100 | %10 | varsayım; ana değer iyimser |
| Kilitte satış | 0 | hacmin %1'i | varsayım |
| Kilidin kapsamı | sabit 12 hisse | bütün hisseler | varsayım |
| Satış takası | gelir aynı gün kullanılır (köprü finansman) | T+2; en çok 2 günlük gecikme "takvim kayması" yazılır, K-nakit sayılmaz | ana değer iyimser |
| Kapıda ön kaçış | 0 | +5, +10 puan itfa | FSB uyarısı |
| Kapıda ön satış | yok | kuyruk için baştan satış | varsayım |
| Portföy | 31.07.2026 | 31.08.2026 | Modül 2 |

- **Tam çarpım yalnız** `x₀ × Y × α × L` (4 × 4 × 2 × 5 = 160 hücre) × araçlar. Diğerleri ana noktanın çevresinde tek tek değişir. Izgaraya sonradan nokta eklenmez; eklenirse "kilit sonrası" yazılır.
- Karekök etki `Q/V ≲ 1` için ölçülmüştür. Kaybın `Q/V > 1` bölgesinden gelen payı her satırda verilir.

## 7. Araç ne zaman kırılır? (önceden sabit)

| Kırılma | Ölçüt |
|---|---|
| **K-tavan** | `s*` > %10; %2 tavanı için ayrıca yazılır |
| **K-nakit** | `s*` uygulansa bile vadede ödenemeyen itfa > 0 |
| **K-fiyat** | yöneticinin tahmini `ŝ / s*` < 0,5: resmi fiyat gizli kaybı göstermiyor |
| **K-süre** | fiyatlama günü kilit bitmeden: `1 + n < L`, fiyat hâlâ bayat (girdiden bellidir, bulgu sayılmaz) |

Her ölçüt için kırılmanın başladığı en küçük `x₀` ve `L` verilir. Vaka B'de aynı ölçütler `Λ`, `x̄` ve `ℓ₂` üzerinden okunur.

## 8. Çıktılar ve etiket kuralı

**Manşet tablo sabittir.** `x₀` = %10 ve %25; `L` = 0 ve 5; `Y = 1`, `α = %20`, `β = 0`. Satırlar: B0, SK (%3/%3), ST2, ST10, SD tavansız, S\*, G5, İ5, İ20, UV20, İ10+SD10, E1 hisse, E1 nakit, E2 hisse, E3 hisse, E3 nakit.
Sütunlar: `A`, `D`, `Z + M` (mlr TL ve NAV payı), aracın kendi vadesinde ödenemeyen pay, 3. güne kadar ele geçen pay, ödemenin bittiği gün. Baz satır mutlak değer, diğerleri mutlak değer ve bazdan fark.

**Tanım gereği belli hücreler işaretlenir, bulgu sayılmaz:** S\* (`A = 0`); `L = 0`, `Y = 1`'de SD tavansız = S\*; UV20'nin `A`, `D`, `Z + M` değerleri (aynı satışla baz ile aynı); nakdi itfayı karşılayan E1/E3 nakit kolları; tek dalgada SK = aynı oranlı ST (eşiğin farkı yalnız yayılı talepte görünür); Vaka B'de K4 (`Λ = 0`).

**Etiket**, `A`'nın baza göre değişiminden; kurallar yukarıdan aşağıya uygulanır, ilk uyan geçerlidir:

| Etiket | Koşul |
|---|---|
| ölçülemez | bazda `A` < 0,1 puan |
| aşırı düzeltir | `A` < 0 ve mutlak değeri bazın %20'sinden büyük: çıkan, neden olduğu kayıptan fazlasını öder |
| kırar | mutlak değer bazın en çok %20'si |
| azaltır | %20'den çok azalır |
| kötüleştirir | %20'den çok artar |
| etkisiz | kalan durumlar |

Etiket dört `Y` ve iki `α` değerinin tamamında aynıysa **"(Y, α) içinde sağlam"**, değilse **"varsayıma bağlı"** denir. `L`, `φ`, takas, tampon ve kilit sonrası hacim duyarlılıklarından hangisinin etiketi değiştirdiği yanına yazılır. Aynı etiket `Z + M` için ayrıca verilir: bir araç avantajı kırıp toplam kaybı hiç azaltmayabilir.

Diğer çıktılar: `A(x)` eğrisi (x = %1–%60), `s*` ve `s_c`, `β_m` ve `β_c` tablosu, kırılma haritası (`x₀ × L`), E1–E3'te DTL ve FSB sınıfı, Vaka B tablosu.
Dosyalar: `module7_results.json`, `module7_grid.csv`, `module7_headline.csv`, `module7_tp2.csv`.

**Post-hoc, yalnız betimleyici:** 31.08–16.09 arasında `TLY`'nin pay sayısı %20,9 azaldı, en kötü gün −%8,2 (Modül 2). Grafikte referans çizgisidir; model buna göre ayarlanmaz ve doğrulanmış sayılmaz.

## 9. Kabul denetimleri

- `x = 0` ise `A = D = Z = M = 0`; muhasebe kimliği iflas, 250. gün kesimi ve eksi tampon dahil her koşuda 1e-9 içinde tutar.
- Elle çözülmüş örnekler: tek hisse, nakitsiz; tamponun yettiği itfa (`A = 0`, `L = 0`); yalnız kilit, satış yok.
- `S*` uygulanınca `|A|` < 1e-9; iflas dışı hücrelerde `A`, `s` ile azalır (tek kök); `s_c` bulunursa `D = 0`. `L = 0`, `Y = 1`'de SD tavansız = S\*.
- Kapı dilimlerinin toplamı `x`; sabit nokta artığı < 1e-6; `x_max` ≤ 1.
- Satılan ≤ tutulan; günlük satış ≤ `α·V`; kilitte satış 0; resmi fiyat bir günde %10'dan fazla inmez; nakit < 0 olmaz, eksik kalan borç olarak yazılır.
- `L = 0`, `φ = 1`'de `Z + M` hem `x` hem `Y` ile azalmaz. İhbar 0 + T+2 = B0; kapı %100 = B0; swing %0 = B0.
- E1–E3 portföyleri yeniden yatırımdan sonra da sınırlara uyar, NAV'ı korur, taşan tutar bildirilir. Vaka B sayısal çözümü kapalı formüle eşittir.
- Başlangıç NAV'ı, DTL'ler ve net tampon Modül 2 ile birebir; TP2 sepetleri Modül 3 toplamına eşit.
- 31.07 sonrası piyasa verisi bozulunca ana sonuç aynıdır.

## 10. Şerhler

- **Kullanılan sayıların çoğu ölçüm değil varsayımdır** (`β`, `φ`, `L`, kilit sonrası hacim). Sonuç "bu varsayımlar altında araç şu yönde çalışır" biçiminde okunur.
- Tek fon, tek dalga. Diğer fonların satışı, kurucu toplamı ve soruşturma haberleri modelde yoktur; `TP2`'nin `TLY`'ye verdiği repo (23,35 mlr TL) yalnız T4'te ve tampon kollarında görünür, iki vaka birbirini beslemez; gerçek koşu daha ağır olabilir.
- Araçların davranış etkisi yalnız `β` ve ön kaçışla temsil edilir. Yatırımcının aracı bildiği varsayılır; TEFAS dağıtımında bu iyimserdir.
- Sabit indirim, nakde gerçekten ihtiyacı olan yatırımcıyı da cezalandırır; "aşırı düzeltir" etiketi bunu gösterir, refah hesabı yapılmaz.
- Swing araştırması tahvil ve olağan hisse fonlarına dayanır; bu yoğunlukta bir hisse fonuna aktarımı dış değerlemedir.
- `V` fonların kendi işlemini içerir; kapasite iyimserdir.
- BIST 30 üyeliği ve T+2 ikincil kaynaktandır. IOSCO rehberi ve Banque de France WP 914 siteleri 403 verdiği için okunamadı.

## 11. Yeniden üretim

```bash
python analysis/src/module7_policy.py --panel <panel.parquet>            # tam koşu
python analysis/src/module7_policy.py --panel <panel.parquet> --yalniz-denetim
```

Yalnız `numpy`, `pandas` ve parquet okuyucu; tek çekirdek, rastgelelik yok. Girdi: Modül 2 ve 3'ün `analysis/data/processed/` çıktıları ve İş Yatırım günlük paneli (depoda yok).
**Süre hedefi tutmadı:** tasarımda 1 dakikanın altı yazıyordu, tam koşu yaklaşık 2 dakika 15 saniye. Zamanın çoğu 619 hisselik E1–E3 portföylerinin eğrilerine gidiyor.

| Dosya (`analysis/data/processed/`) | İçerik |
|---|---|
| `module7_headline.csv` | Manşet tablo, bazdan farklar ve `V_ref` payıyla |
| `module7_grid.csv` | 160 hücre × araçlar |
| `module7_break.csv` | `s*`, `ŝ`, `s_c` ve kırılma ölçütleri |
| `module7_curve.csv` | `A(x)`, x = %1–%60 |
| `module7_sensitivity.csv` | Tek tek duyarlılıklar |
| `module7_tp2.csv` | Vaka B ızgarası |
| `module7_results.json` | Denetimler, portföyler, koşu eşikleri, son çıkan, etiketi değiştiren kollar |

`break`, `curve` ve `sensitivity` tasarımdaki dosya listesinde yoktu; içerikleri tasarımda var, ayrı dosyaya yazıldı.

## 12. Neon High tasarım itirazları (25.12.2026)

Ham metin ve ayrıntılı cevap repo dışındadır. Cebir ve veri iddiaları elle sınandı.

| # | İtiraz | Karar | Değişiklik veya gerekçe |
|---|---|---|---|
| 1 | Kimlik yalnız `V_ref` paydasıyla tutar; iflas ve eksi tampon muhasebesi eksik | **Kabul** | Sayısal denetimde başlangıç NAV'ı paydası tutmadı. Payda, `x = 0` referansı ve kesim kuralı yazıldı |
| 2 | İhbarda satış, süre bittikten sonra başlıyor görünüyor | **Kabul** | Kasıt bu değildi, metin belirsizdi. Satış 2. günden; `K-süre` `1 + n < L` oldu |
| 3 | Vaka B paydası farklı, `x_max` > 1, R3'ün %66'sı `TLY` reposu | **Kabul** | Oran doğrulandı (%65,9). Payda düzeltildi, R3 bölündü, T4 eklendi |
| 4 | Bütün hisselerin kilitlenmesi çeşitlendirmeyi bastırır | **Kabul, şerhli** | Ana kapsam sabit 12 hisse. Tersi de varsayımla kazandırır; bütün hisseler kolu yan yana verilir |
| 5 | En küçük sabit nokta koşu dengesini gizler; SK'da çözüm olmayabilir | **Kısmen** | En büyük sabit nokta ve `β_m` eklendi. Yığılma kuralı **ret**: `x₀` ≥ %5 iken eşikler (%1, %3) arama aralığının dışında; yayılı talepte `β = 0` |
| 6 | `s_c = (Z + M)/x` bayat fiyatı dışlıyor ve örtük | **Kabul** | Formül düzeltildi, sayısal olarak sınandı, kökle çözülecek |
| 7 | `OZATD` paydası bozuk; muafiyet ve kapasite kuralı eksik | **Kabul** | Sermaye paydası duyarlılığı, taşma ve liste kuralı. Muafiyet kuralın kendisidir, E2 karşılığıdır |
| 8 | Manşet tablo seçici, etiketler çakışıyor | **Kabul** | E2 ve E3 hisse, SK eklendi; "kötüleştirir" ve öncelik sırası; sağlamlık adı daraltıldı |
| 9 | T+2 takas yapay gecikme üretir; kapı kuralı eksik | **Kabul** | Takvim kayması ayrıldı; kapı tavanı, vadesi ve ön satış yazıldı. 1. gün öğleden sonra satış **ret**: fiyatın satıştan önce sabitlenmesi mekanizmasını bozar |
| 10 | Teminat satışında son fiyat kullanılıyor; tasfiye sırası yok | **Kabul** | Ortalama etkiye geçildi. "Neredeyse iki kat" abartılı, denenen örnekte 1,45 kat |
| 11 | Bazı hücreler tanım gereği belli | **Kabul** | Bölüm 8'de liste, tabloda işaret. "İhbar = baz" iddiası 2. maddeyle düştü |
| 12 | Kapasite birimi, `φ` zamanı, kendi satışında %10 sınırı | **Kabul** | Adet kapasitesi, son satıştan sonra `φ`, günlük kısma, kök bulucu |
| 13 | Repo kaldıracı ve "Diğer" kalemi sabit | **Kısmen** | Brüt tamponda orantılı geri ödeme, %20 gizli kayıp duyarlılığı. Ana kolda borç zaten kapatılmış sayılır, yeniden kaldıraç kuralı gerekmez |
| 14 | SD'nin bilgisi, HMV, `CITAS`, beş denetim | **Kabul** | Hepsi yazıldı; tek tek tahvil ve kira sertifikaları rapordan bakıldı, %5'i aşan yok |

## 13. Sonuç ("deneme")

Hücreler `x₀` = %10 / %25. `Y = 1`, `α = %20`, `β = 0`, 31.07.2026. Bazdan farklar ve NAV payları `module7_headline.csv`'dedir.
\* etiket (Y, α) ızgarasında değişiyor ("varsayıma bağlı"); işaretsizler sekiz hücrede de aynı ("(Y, α) içinde sağlam"). † sonuç tanım gereği bellidir, bulgu değildir (bölüm 8).

### 13.1 Kilit yok (`L = 0`)

| Araç | `A` (puan) | `D` (puan) | `Z + M` (mlr TL) | Vadede ödenemeyen % | 3. güne kadar ödenen % | Son gün | Etiket: `A` | Etiket: `Z + M` |
|---|---:|---:|---:|---:|---:|---:|---|---|
| B0 | 3,9 / 7,7 | 3,9 / 7,7 | 7,71 / 12,74 | 45 / 78 | 55 / 22 | 6 / 18 | baz | baz |
| SK3 † | 0,4 / 3,5 | 3,4 / 6,5 | 7,56 / 12,55 | 43 / 77 | 57 / 23 | 6 / 17 | kırar\* / azaltır\* | etkisiz |
| ST2 | 1,6 / 4,9 | 3,6 / 6,9 | 7,61 / 12,62 | 43 / 77 | 57 / 23 | 6 / 18 | azaltır\* | etkisiz |
| ST10 | −7,5 / −6,1 | 2,5 / 3,9 | 7,19 / 12,08 | 38 / 75 | 62 / 25 | 6 / 16 | aşırı düzeltir / aşırı düzeltir\* | etkisiz |
| SD † | 0,0 / 0,0 | 3,4 / 5,6 | 7,54 / 12,39 | 43 / 77 | 57 / 23 | 6 / 17 | kırar\* | etkisiz |
| S\* † | 0,0 / 0,0 | 3,4 / 5,6 | 7,54 / 12,39 | 43 / 77 | 57 / 23 | 6 / 17 | kırar | etkisiz |
| G5 | 2,9 / 4,8 | 3,7 / 6,9 | 7,67 / 12,61 | 28 / 71 | 50 / 20 | 6 / 18 | azaltır\* / azaltır | etkisiz |
| İ5 | 0,0 / 2,9 | 3,4 / 6,4 | 7,55 / 12,52 | 0 / 47 | 0 / 0 | 8 / 17 | kırar\* / azaltır | etkisiz |
| İ20 | 0,0 / 0,0 | 3,4 / 5,6 | 7,55 / 12,39 | 0 / 0 | 0 / 0 | 23 / 23 | kırar | etkisiz |
| UV20 † | 3,9 / 7,7 | 3,9 / 7,7 | 7,71 / 12,74 | 0 / 0 | 0 / 0 | 21 / 21 | etkisiz | etkisiz |
| İ10+SD10 | 0,0 / 0,0 | 3,4 / 5,6 | 7,55 / 12,39 | 0 / 17 | 0 / 0 | 13 / 17 | kırar / kırar\* | etkisiz |
| E1 hisse | 0,8 / 1,6 | 0,8 / 1,6 | 1,67 / 2,61 | 0 / 0 | 100 / 100 | 3 / 3 | azaltır | azaltır |
| E1 nakit † | 0,0 / 0,0 | 0,0 / 0,0 | 0,00 / 0,00 | 0 / 0 | 100 / 100 | 3 / 3 | kırar | kırar |
| E2 hisse | 0,8 / 1,4 | 0,8 / 1,4 | 1,54 / 2,37 | 0 / 0 | 100 / 100 | 3 / 3 | kırar\* / kırar | kırar\* / kırar |
| E3 hisse | 0,9 / 1,6 | 0,9 / 1,6 | 1,74 / 2,74 | 0 / 0 | 100 / 100 | 3 / 3 | azaltır | azaltır |
| E3 nakit † | 0,0 / 0,0 | 0,0 / 0,0 | 0,00 / 0,00 | 0 / 0 | 100 / 100 | 3 / 3 | kırar | kırar |

- **Fiyat araçları paylaşımı değiştirir.** 32 kilitsiz ızgara hücresinin tamamında swing, kapı, ihbar ve valörün `Z + M` etiketi "etkisiz"dir.
- **Sabit indirim ayar ister.** `s*` = %3,4 (x₀ = %10) ve %5,6 (%25). %2 az, %10 fazla gelir: %10'da çıkan, kalandan 7,5 puan fazla kaybeder; yine de yol açtığı kaybın tamamını ödemez (tam telafi %27,7). (Y, α) ızgarasında `s*` %1,7–6,6 arasında oynar (x₀ = %10).
- **Swing nakit sorununu çözmez.** `s*` uygulansa bile vadede %43 ödenemez; fonun net nakdi %1,9'dur. İhbar bunu 20 günde sıfırlar, çünkü satışa zaman tanır.
- E1 ve E2 birbirine yakındır (1,67 ve 1,54 mlr TL). Muafiyetin farkı küçük görünür, çünkü kırpılan para ikisinde de 598 yeni hisseye yayılır. E1'de `DSTKF` fonun %12'sinde kalır (satışı 37 gün).

### 13.2 Beş günlük taban kilidi (`L = 5`)

| Araç | `A` (puan) | `D` (puan) | `Z + M` (mlr TL) | Vadede ödenemeyen % | 3. güne kadar ödenen % | Son gün | Etiket: `A` | Etiket: `Z + M` |
|---|---:|---:|---:|---:|---:|---:|---|---|
| B0 | 45,7 / 58,1 | 8,3 / 20,7 | 5,49 / 9,13 | 71 / 88 | 29 / 12 | 13 / 34 | baz | baz |
| B0, bütün hisseler kilitli | 46,6 / 59,1 | 8,5 / 21,0 | 5,62 / 9,18 | 79 / 92 | 21 / 8 | 14 / 35 | baz | baz |
| SK3 † | 41,0 / 52,5 | 7,7 / 19,2 | 5,38 / 8,99 | 70 / 88 | 30 / 12 | 13 / 33 | etkisiz | etkisiz |
| ST2 | 42,6 / 54,3 | 7,9 / 19,7 | 5,42 / 9,04 | 71 / 88 | 29 / 12 | 13 / 33 | etkisiz | etkisiz |
| ST10 | 30,1 / 39,3 | 6,5 / 15,7 | 5,12 / 8,65 | 68 / 87 | 32 / 13 | 12 / 30 | azaltır | etkisiz |
| SD | 40,6 / 47,8 | 7,7 / 17,9 | 5,37 / 8,88 | 70 / 88 | 30 / 12 | 13 / 32 | etkisiz | etkisiz |
| S\* † | 0,0 / 0,0 | 2,9 / 5,1 | 4,27 / 7,53 | 59 / 83 | 41 / 17 | 10 / 22 | kırar | azaltır / etkisiz |
| G5 | 39,2 / 28,2 | 7,5 / 12,7 | 5,34 / 8,34 | 70 / 86 | 30 / 14 | 13 / 27 | etkisiz / azaltır | etkisiz |
| İ5 | 1,6 / 5,0 | 3,1 / 6,4 | 4,32 / 7,68 | 18 / 67 | 0 / 0 | 10 / 23 | kırar | azaltır / etkisiz |
| İ20 | 0,0 / 0,1 | 2,9 / 5,1 | 4,27 / 7,53 | 0 / 0 | 0 / 0 | 23 / 23 | kırar | azaltır / etkisiz |
| UV20 † | 45,7 / 58,1 | 8,3 / 20,7 | 5,49 / 9,13 | 0 / 32 | 0 / 0 | 21 / 34 | etkisiz | etkisiz |
| İ10+SD10 | 0,0 / 0,0 | 2,9 / 5,1 | 4,27 / 7,53 | 0 / 40 | 0 / 0 | 13 / 22 | kırar | azaltır / etkisiz |
| E1 hisse | 8,0 / 9,9 | 1,3 / 3,3 | 1,09 / 1,65 | 0 / 0 | 100 / 100 | 3 / 3 | kırar | kırar |
| E1 hisse, bütün hisseler kilitli | 43,2 / 52,5 | 5,1 / 14,4 | 1,18 / 1,88 | 79 / 92 | 21 / 8 | 6 / 8 | etkisiz | azaltır |
| E1 nakit † | 7,4 / 8,8 | 0,7 / 2,2 | 0,00 / 0,00 | 0 / 0 | 100 / 100 | 3 / 3 | kırar | kırar |
| E1 nakit, bütün hisseler kilitli † | 7,7 / 9,2 | 0,8 / 2,3 | 0,00 / 0,00 | 0 / 0 | 100 / 100 | 3 / 3 | kırar | kırar |
| E2 hisse | 4,8 / 6,2 | 1,1 / 2,4 | 1,24 / 1,90 | 0 / 0 | 100 / 100 | 3 / 3 | kırar | kırar |
| E2 hisse, bütün hisseler kilitli | 43,1 / 52,3 | 5,1 / 14,2 | 1,09 / 1,69 | 79 / 92 | 21 / 8 | 6 / 7 | etkisiz | kırar |
| E3 hisse | 12,3 / 15,0 | 1,7 / 4,4 | 0,91 / 1,34 | 0 / 0 | 100 / 100 | 3 / 3 | azaltır | kırar |
| E3 hisse, bütün hisseler kilitli | 43,3 / 52,6 | 5,2 / 14,5 | 1,23 / 2,00 | 79 / 92 | 21 / 8 | 6 / 8 | etkisiz | azaltır |
| E3 nakit † | 11,8 / 14,1 | 1,2 / 3,5 | 0,00 / 0,00 | 0 / 0 | 100 / 100 | 3 / 3 | azaltır | kırar |
| E3 nakit, bütün hisseler kilitli † | 12,2 / 14,6 | 1,2 / 3,7 | 0,00 / 0,00 | 0 / 0 | 100 / 100 | 3 / 3 | azaltır | kırar |

- `A`'nın 37 puanı bayat fiyattan (`G`), 8 puanı seyrelmeden (`D`) gelir (x₀ = %10).
- **İhbar kilidi aşınca çalışır:** İ5, `L = 5`'te kırar, `L = 10`'da 37,9 puan bırakır (baz 109,0); İ10, `L = 20`'de 61,7 puan bırakır (baz 245,4). İ20 bütün kilitli hücrelerde kırar. Bu, "ihbar ≥ kilit" koşulunun sonucudur ve kilidin süresi önceden bilinmez.
- **Kapı**, x₀ = %25'te `A`'yı yarıya indirir, çünkü itfanın büyük kısmı kilit bittikten sonra fiyatlanır; %10'da iki dilime sığdığı için etkisizdir.
- **E kolları iki uç arasındadır.** 12 hisse kilitli: 8,0 / 4,8 / 12,3 puan (E1/E2/E3). Bütün hisseler kilitli: hepsi 43 puan, yani baz kadar. Hisse kolundan çeşitlendirmenin kilide karşı koruduğu sonucu çıkmaz; bu varsayımdır.
- **Karekök etkinin sınırı:** baz satırda kaybın %17'si (x₀ = %10), kilitsiz %25'te %39'u, kilitli %25'te %50'si `Q/V > 1` bölgesinden gelir; etki orada ölçülmemiştir. x₀ = %10, `L = 0`'da bu pay sıfırdır. Her satırın payı `qv_pay` sütunundadır.
- "Bütün hisseler kilitli" satırlarının etiketi, bütün hisseleri kilitli B0'a göredir.

### 13.3 Araçlar nerede kırılıyor?

`Y = 1`, `α = %20`; `ŝ` yöneticinin resmi fiyatla hesapladığı indirim. Tam tablo `module7_break.csv`.

| `s*` (`ŝ`) | L = 0 | 3 | 5 | 10 | 20 (post-hoc) |
|---|---:|---:|---:|---:|---:|
| x₀ = %5 | %2,0 (2,0) | %16,3 (1,9) | %28,0 (1,9) | %48,5 (1,9) | %68,5 (1,9) |
| x₀ = %10 | %3,4 (3,4) | %17,7 (3,3) | %29,3 (3,3) | %49,6 (3,3) | %68,6 (3,3) |
| x₀ = %25 | %5,6 (5,6) | %19,5 (5,5) | %30,9 (5,5) | %50,8 (5,5) | %69,4 (5,5) |
| x₀ = %50 | %7,7 (7,7) | %21,3 (7,6) | %32,5 (7,6) | %51,9 (7,6) | %69,8 (7,6) |

| Kırılma | En küçük nokta |
|---|---|
| K-tavan (%10) | `L = 3`, her x₀'da ve sekiz (Y, α) hücresinin hepsinde. Kilitsiz halde yalnız x₀ ≥ %25 ve yüksek `Y`'de |
| K-tavan (%2) | Kilitsiz, x₀ = %5 (sekiz hücrenin altısında) |
| K-fiyat | `L = 3`, her x₀'da ve her hücrede |
| K-nakit | Kilitsiz, x₀ = %10 (her hücrede); x₀ = %5'te sekiz hücrenin dördünde |
| K-süre (girdiden belli) | `1 + n < L`: İ5 için `L ≥ 10`, İ10 için `L = 20` |

`L = 3, 5, 10, 20` noktaları vardır; 1 ve 2 günlük kilit denenmedi, eşik "en çok 3 gün"dür.
Kalanı tam telafi eden `s_c`, x₀ = %10'da %27,7 (kilitsiz) ve %44,0 (`L = 5`)'tir: teorik uç.

### 13.4 Koşu eşikleri

`β`: avantajdaki her 1 puana karşılık itfanın kaç puan arttığı. **Bu sayı Türkiye için ölçülmedi**; tablo yalnız araçları kendi aralarında sıralar. Hücre: `β_m` (koşu mümkün) / `β_c` (koşu kaçınılmaz), x₀ = %10.

| Araç | L = 0 | L = 5 |
|---|---:|---:|
| B0 | 0,80 / 1,56 | 0,19 / 0,19 |
| ST2 | 0,84 / 2,61 | 0,20 / 0,20 |
| ST10 | yok / yok | 0,28 / 0,28 |
| SD, tavan %10 | yok / yok | 0,22 / 0,22 |
| G5 | 0,91 / 2,43 | 0,31 / 0,31 |
| İ5 | 0,86 / yok | 0,84 / 2,56 |
| İ20 | 0,92 / yok | 0,91 / yok |
| İ10+SD10 | yok / yok | yok / yok |
| E1 hisse | 0,87 / 7,62 | 0,77 / 1,09 |
| E2 hisse | 0,88 / 8,32 | 0,82 / 1,75 |
| E3 hisse | 0,87 / 7,30 | 0,71 / 0,71 |
| B0, bütün hisseler kilitli | – | 0,18 / 0,18 |
| E1, E2, E3 hisse, bütün hisseler kilitli | – | 0,20 / 0,20 |

- Kilit, bazda koşu eşiğini 1,56'dan 0,19'a düşürür; swing ve kapı bunu geri almaz, ihbar alır. Yoğunlaşma sınırının buradaki yararı bütün hisseler kilitlenirse kaybolur (0,20).
- **Kilitsiz hâlde `β_m` ihbar ve E kolları dahil 0,8–0,9'dur.** Neredeyse herkes çıkarsa kalan küçük payın kaybı çok büyür; bu "herkes kaçıyor" dengesini yalnız `A ≤ 0` yapan araçlar kaldırır. İhbar ve yoğunlaşma sınırı koşuyu zorlaştırır, imkânsız kılmaz.

### 13.5 Kısıtlı portföyler

| Portföy | Kırpılan (mlr TL) | Satışı 10 günü aşan pay | Ağırlıklı satış süresi (gün) |
|---|---:|---:|---:|
| Gerçek, 31.07 | 0 | %80,9 | – |
| E1 hisse / nakit | 136,3 | %24,4 / 13,7 | 15,6 / 24,8 |
| E2 hisse / nakit | 154,4 | %23,4 / 5,6 | 13,2 / 8,6 |
| E3 hisse / nakit | 113,0 | %26,9 / 26,9 | 18,1 / 40,8 |
| E1 hisse / nakit, **31.08** | 124,4 | **%42,6** / 22,4 | 40,5 / 72,0 |

- Nakde taşan tutar sıfırdır: hisse kolunda para 598 yeni hisseye sığdı (toplam 619 hisse). Bu uçta bir dağılımdır, gerçek bir fonun yapacağı şey değildir.
- 31.07'de üç kural da fonu FSB'nin %30 "likit olmayan" sınırının altına indirir. 31.08'de E1 (%42,6) ve E2 (%38,8) hisse kolları bu sınırı aşar (E3 hisse %29,2 ile aşmaz). E1'deki %42,6'nın 22,4 puanı kuraldan sonra kalan eski hisselerdendir; %30'u aşan kısım hacme değil dolaşıma göre dağıtım yapan yeniden yatırım kuralımızdan gelir. Nakit kollarında pay %22,4 ve %5,3'tür. Yine de dolaşım sınırının işlem hacmini görmediğini gösterir.
- E1 ve E2'de **%5/%20 kırpması hiç devreye girmez**: dolaşım kademesi uygulandıktan sonra muaf olmayanlardan %5'i aşan tek kalem HMV payıdır (%5,6). Sonucu fiili dolaşım kademesi belirler.

### 13.6 Vaka B: `TP2`

T3 (R1 ve R2 ödenmiyor), `Y = 1`. `ℓ₂`: fiyatı bilinmeyen teminatlı reponun kaybı, üç uç verilir. `Λ` = gereken indirim `s*`.

| `ℓ₂` | `s*`: L = 0 | L = 3 | L = 5 | L = 10 | L = 20 (post-hoc) | `A`, x = %10: L = 0 / 5 | Swing %2 ile |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | %3,7 | %9,4 | %12,4 | %17,5 | %22,4 | 4,2 / 15,7 | 1,9 / 13,2 |
| %50 | %10,9 | %16,7 | %19,6 | %24,8 | %29,6 | 13,6 / 27,2 | 11,1 / 24,4 |
| %100 | %18,2 | %23,9 | %26,9 | %32,0 | %36,9 | 24,7 / 40,9 | 22,0 / 37,8 |

**Ödenebilen en büyük itfa** (`L = 5`, fon payı):

| Senaryo | Mevcut | Swing %2 | Swing %10 | İhbar 20 | Yan cep (ayrılan dışındakinin payı) | Ek teminat kuralı | K4: kamu kâğıdı teminatı † |
|---|---:|---:|---:|---:|---:|---:|---:|
| T0: herkes öder | %79 | %81 | %88 | %79 | %79 | – | %79 |
| T3: R1 ve R2 ödemez | %40 | %40 | %44 | %44 | %66 | %45–56 | %79 |
| T4: `TLY` de ödemez | %27 | %27 | %30 | %31 | %56 | – | %66 |

- T3 ve T4'te swing, ödenebilir payı yalnız 1–4 puan büyütür. `s*` uygulansa bile bu pay T3'te %45–54'tür.
- **Ek teminat kuralı yalnız R1'i korur, o da kısa kilitte.** `L = 5`'te R1 kaybı %12,4'ten %0–0,3'e iner; ek paylar da düşerse `L = 10`'da %8,1, `L = 20`'de %15,5 kalır. R2'nin fiyatı bilinmediği için `Λ`'ya 14,5 puana kadar eklenebilir.
- İhbar, `DSTKF` teminatının satışı 60–65 gün sürdüğü için az işe yarar: 20 günde `A` 27,2'den yalnız 22,9'a iner (`ℓ₂` = %50, `L = 5`).
- T4'te R3a'nın tamamı kaybedilirse `s*` %25,4–39,9'a çıkar (`L = 5`).
- M'nin tamamı %5 iskontoyla satılırsa T3'te ödenebilir pay %40'tan %59'a çıkar, `Λ` 1,0 puan artar.
- **Vaka B kırılma eşikleri (bölüm 7):** T3'te `K-tavan` (`s* > %10`), `ℓ₂ = 0` iken `L = 5`'te, `ℓ₂ ≥ %50` iken kilitsiz hâlde başlar; mevcut yapıda ödenebilir itfa sınırı %40'tır (`K-nakit`).
- `Λ` senaryodur; fonun gerçek zararının tahmini değildir.

### 13.7 Duyarlılık: sonucu ne değiştiriyor?

Tek tek değişimler, `A` puan olarak x₀ = %10 / %25. Tam liste `module7_sensitivity.csv`; etiketi değiştiren her kol `module7_results.json` içinde `etiketi_degistiren_kollar`dadır.

| Kol | B0, L = 0 | B0, L = 5 | Değişen okuma |
|---|---:|---:|---|
| Ana | 3,9 / 7,7 | 45,7 / 58,1 | |
| Brüt tampon | **0 / 6,0** | 41,6 / 56,8 | %10'da satış gerekmez, `L = 0` "ölçülemez" |
| 31.08 portföyü | **0 / 5,1** | 36,1 / 48,3 | Aynı; tampon %12,3 |
| Ters repo ödenmez | 4,7 / 7,7 | 50,9 / 64,0 | Kapı ve İ5 zayıflar (%10, `L = 0`) |
| "Diğer"de %20 gizli kayıp | 7,7 / 12,4 | 53,7 / 67,9 | Kilitsiz hâlde bile SD ve İ20 3,7 / 4,5 puan bırakır: görmediklerini düzeltemezler |
| `φ` = 2/3 | 2,7 / 5,7 | 44,5 / 56,4 | Kilitsiz hâlde SD **ve ihbar** fazla düzeltir (x₀ = %10'da SD, İ5, İ10, İ20: −1,2; %25'te SD ve İ20: −1,9): fiyat satışın dibinde yazılır |
| Orantılı dilim satışı | 5,4 / 10,2 | 47,4 / 60,3 | Kayıp büyür (7,7 → 10,9 mlr TL), İ5 "azaltır"a iner |
| Tampon korunur | 4,3 / 7,9 | 46,1 / 58,3 | Kayıp az büyür (7,7 → 8,5 mlr TL); vadede ödenemeyen pay %45'ten %62'ye çıkar (x₀ = %10, `L = 0`) |
| Kilitlenen hisselerde kilit sonrası hacim %10 | – | 54,2 / 72,1 | Kayıp üç katına çıkar (5,5 → 16,9 mlr TL), ödeme 88. güne uzar (%25'te 250. günde bitmez); İ5 %25'te "azaltır"a iner |
| Kilitte hacmin %1'i satılır | – | 45,6 / 58,0 | Yok |
| Satış takası T+2 | 3,9 / 7,7 | 45,7 / 58,1 | `A` ve kayıp aynı. Ödeme en çok 2 gün kayar ("takvim kayması"); E1–E3 hissede vadede ödenemeyen pay bu yüzden %0'dan %80–92'ye çıkar |
| **Talep 10 güne yayılı** | 1,9 / 3,6 | 11,2 / 14,9 | Avantaj dörtte bire iner; **ST10 kilitte de "kırar"**, ST2 %10'da "azaltır". Kapı hiç devreye girmez. İ5 kilitte 0,5 / 2,6, E1 hisse 2,0 / 2,3 |
| Kapıda ön kaçış +5 / +10 puan (G5) | 3,5 / 4,1 (x₀ = %10) | 36,0 / 32,4 (x₀ = %10) | Kilitsiz hâlde kapı "etkisiz", kaybı büyütür (7,7 → 9,7 / 11,3 mlr TL) |
| Yönetici toplamı sınırı (E1 hisse) | 0,9 / 1,7 | 10,9 / 13,4 | Kilitte "kırar" → "azaltır" |
| `OZATD` paydası sermaye (E1 hisse) | 0,8 / 1,6 | 8,4 / 10,5 | Etiket aynı |

**E1'in kilitteki "kırar" etiketi sınırdadır:** 31.08 portföyü, yönetici toplamı ve "Diğer"de gizli kayıp kollarında "azaltır"a, bütün hisseler kilitliyken "etkisiz"e döner. Bu yüzden özet "kırar" demez.

### 13.8 İkincil: son çıkan

Kalan portföyün tamamı aynı etkiyle satılırsa pay başına ele geçen (başlangıç NAV'ı = 100), x₀ = %10:

| | B0 | ST10 | S\* | İ20 | E1 hisse | E3 hisse |
|---|---:|---:|---:|---:|---:|---:|
| Kilit yok | 88,9 | 90,0 | 89,3 | 89,3 | 97,0 | 96,5 |
| 5 gün, 12 hisse | 57,5 | 58,6 | 60,5 | 60,5 | 88,9 | 84,2 |
| 5 gün, bütün hisseler | – | – | – | – | 61,9 | 61,6 |

## 14. Kabul denetimleri ve düzeltilen denetimler

31 denetimin tamamı geçti (`module7_results.json` → `acceptance_checks`, `tumu_gecti: true`). Açıkça yazılması gerekenler:

- **İlk koşuda 18 denetim geçti, 2'si kaldı; ikisi de denetimin hatasıydı, model değişmedi.** (1) Uç durum kimlik denetimindeki yapay fonda "Diğer" kalemi eksiye düşüyordu; yerine tutarlı bir uç durum kondu. (2) "`A`, `s` ile azalır" denetimi iflas hücrelerini de sınıyordu; kilitli metin zaten "iflas dışı" diyor.
- Dört denetim (dilim toplamı, eksi nakit, sabit nokta artığı, `x_max` ≤ 1) ile iki tam-koşu duyarlılık denetimi (`kimlik_duyarlilik`, `E_sinir_duyarlilik`) sonuçlar görüldükten sonra koda eklendi (toplam 26). Hepsi ilk denemede geçti, hiçbir sayı değişmedi.
- **Bağımsız Opus denetiminin bulgusuyla 5 yeni denetim eklendi (26 → 31):** denetçi, ilk 26 denetimin ihbar, kapı, %10 sınır bağlaması, muafiyet ve TP2 teminat etkisini yeterince sınamadığını gösterdi. `elle_ihbar`, `elle_kapi`, `elle_yuzde10_baglar`, `muafiyet` ve `tp2_elle` eklendi ve tümü geçti; çıktı CSV/JSON dosyaları bayt bayt aynı kaldı.
- **Yapı gereği geçen denetimler (bekçi):** `kapi100_ihbar0_swing0`'ın ihbar 0 / swing 0 kısmı, `tp2_kapali_formul`, `tp2_xmax_en_cok_1`, `dilim_toplami_x`, `eksi_nakit_yok`, `SD_esit_S_yildiz` (zaten † işaretli) ve dışsal düşüşü saymayan `gunluk_yuzde10`. Bu yerler bağımsız Opus denetim motoruyla ayrıca sınandı.
- "Yönetici toplamı" duyarlılığı da aynı şekilde sonradan eklendi. Hızlandırma öncesi ve sonrası çıktılar aynıdır; en büyük fark 0,25 mn TL (orantılı dilim kolu).
- **Neon High'ın bulduğu hata düzeltildi:** "Tampon korunur" kolunda ödeme, korunması gereken nakdi de kullanıyordu. Düzeltmeyle yalnız bu kol değişti; ana tablo, ızgara ve diğer kollar aynı kaldı.

## 15. Uygulama notları

Kilitli metnin açık bıraktığı noktalarda alınan kararlar ve denetim düzeltme notları:

- **Kilitli etiket cümlesi düzeltmesi (bölüm 8):** Kilitli metindeki "çıkan, neden olduğu kayıptan fazlasını öder" ifadesi yalnız `A < 0` ("çıkan, kalandan fazla kaybeder") anlamındadır; örneğin ST10'da (`x₀ = %10, L = 0`) çıkanın indirimle bıraktığı 2,22 mlr TL, neden olduğu 7,19 mlr TL kaybın altındadır (tam telafi `s_c` = %27,7).
- **Kilitte %1 satış kolu:** Dışsal %10 düşüşün üstüne kendi satışı eklendiği için en kötü hisse günde %11,0 iner; bölüm 9'daki %10 sınırı ana ızgarada kendi satışını sınırlar. Sonuca etkisi ihmal edilebilir.
- **`TP2` ihbar satış günü:** Vaka B'de ihbar süresindeki satış günü `n − L`, Vaka A'da `n + 1 − L`'dir (`L = 5, n = 20`'de fark ≈0,3 puan).
- **Ters repo ödenmez:** yalnız likidite kaybolur, alacağın değeri korunur (iyimser).
- **Brüt tampon:** repo borcu özkaynakla orantılı geri ödenir, diğer alacak ve borç sabit kalır.
- **Yeniden yatırım:** HMV payı sınır hesabında araç sayılır. E3'te yeni hisseye ayrıca 10 günlük satış sınırı uygulanır, yoksa kural kendi göstergesini bozardı. Fon yüzdesi sınırları portföy değerine (227,0 mlr TL), E3 fon toplam değerine bölünür.
- **Yönetici toplamı kolu** sınırı iki katına çıkarır (%16/12/8/4) ve `TLY`'yi tek fon sayar; diğer fonların payı düşülmez, yani gevşek uçtur.
- **İhbarda** ön satış ihtiyacı, bekleyen pay × bir önceki günün resmi NAV'ıdır; brüt tamponda buna itfanın gerektireceği repo ödemesi eklenir.
- **Son gün** ödemenin bittiği gündür; ödeme ağırlıklı ortalama bekleme `bekleme` sütunundadır (talep günü 0).
- Ön satış ve ön kaçış yalnız kapıda koşuldu.
- **Kilit sonrası hacim %10** yalnız kilitlenen hisselere uygulanır; hem kapasiteye hem etki formülündeki `V`'ye girer. Yönetici tahmini bunu bilmez.
- **`TP2` ihbar satırları:** süre içinde satılan teminatın kaybı fiyata girer, kalanı görünmez.
- **M'nin satışı** yalnız ödenebilir en büyük itfa için hesaplandı (`xmax_M5`, `Lambda_M5`: M'nin tamamı satılır).
- **`OZATD` paydası sermaye** alınınca dolaşım oranı 1 olur, kademe de %2'ye iner.
- **Yayılı talepte ihbar:** her günün talebi kendi süresini bekler. SD yayılı talepte koşulmadı; yöneticinin sonraki günlerin talebini bilip bilmediği tasarımda tanımlı değil.
- `Q/V > 1` payı, hisse başına `Q = V` noktasından sonra eklenen kayıptır.
- Grafik üretilmedi; `A(x)` verisi `module7_curve.csv`'dedir.

## 16. Neon High sonuç itirazları (25.12.2026)

İlk çağrı süre sınırında kesildi, görünen tek itiraz doğruydu ve işlendi; ikinci çağrı 12 itiraz verdi. Her biri kod ve CSV üzerinden sınandı. **Kod düzeltmelerinden sonra manşet tablo ve ızgarada `A`, `D`, `Z + M`, ödenemeyen pay ve `s*` değişmedi**; değişenler aşağıda.

| # | İtiraz | Karar | Yapılan |
|---|---|---|---|
| 0 | "Tampon korunur" kolunda ödeme korunan nakdi kullanıyor | **Kabul** | Düzeltildi; kolda kayıp 7,7 → 8,5 mlr TL |
| 1 | Hacim düşüşü kilitlenmeyen hisselere ve yönetici tahminine de uygulanıyor | **Kabul** | Yalnız kilitli hisseler; SD "azaltır"dan "etkisiz"e, E1 ana değerine döndü |
| 2 | `OZATD` kolunda payda sermaye, kademe eski orandan | **Kabul** | Kademe %2; bu kol artık E1'in etiketini değiştirmiyor |
| 3 | Brüt tamponda borç ödemesi bir gün geç, ihbarda bekleyen itfa eksik | **Kabul** | İki yapay fark gitti: İ20'de vade açığı %4,7 → 0, `A` 0,6 → 0 |
| 4 | "Kaybın %99'u `Q/V > 1`'den" yanlış ölçü | **Kabul** | Eşikten sonraki kayıp ölçülüyor: %17–50 |
| 5 | "Swing yetmez" hükmü tek günlük dalgaya bağlı, özette saklı | **Kabul** | Özete yazıldı; yayılı talep kapı, ihbar ve E kollarında da koşuldu. SD için **ret** (bölüm 15) |
| 6 | `φ` = 2/3'te ihbar da fazla düzeltiyor, yazılmamış | **Kabul** | Özete ve 13.7'ye yazıldı |
| 7 | M satılmadan iskonto kaybı `A`'ya ekleniyor | **Kabul** | `A10_M5` kaldırıldı |
| 8 | Teminat ve %40 cümleleri tek hücreden | **Kabul** | `L = 10–20`, T4 ve M satışı eklendi |
| 9 | "Bütün hisseler" kolu koşu eşiğinde yok, farkı yanlış bazla | **Kabul** | İkisi de eklendi; manşette etiket değişmedi, yalnız E2 (bütün hisseler) kayıp etiketi "sağlam" oldu |
| 10 | 31.08'deki aşım kuraldan çok yeniden yatırım kuralından | **Kabul** | Cümle düzeltildi |
| 11 | Özette tanım gereği belli hükümler ve fazla genel cümleler | **Kabul** | Kusursuz swing özetten çıktı; valör, bekleme ve kayıp cümleleri daraltıldı |
| 12 | İki yuvarlama, takvim kayması ve bekleme günü eksik | **Kabul** | Düzeltildi, sütunlar eklendi; "son gün" tanımı ve ızgaradaki "bütün hisseler" satırlarında 6 `A` / 21 `Z + M` etiketi de güncellendi |

## 17. Bağımsız Opus High son denetimi (25.12.2026)

Temiz bağlamlı Opus High denetçisi kilitli tasarımdan sıfırdan bir simülasyon motoru kurarak 1.000'den fazla hücreyi yeniden üretti (72 ızgara hücresi, 36 E1/E2 hisse, 18 E1 nakit, 20 brüt tampon ve 880 `TP2` satırı; en büyük fark $5{,}3 \times 10^{-7}$, CSV yuvarlaması). Tam rapor repo dışındadır (`calisma/m7/denetim/RAPOR.md`).

- **Hüküm:** *"Düzeltmeyle geçer."* Model ve çıktılar doğru, yeniden koşu gerekmedi.
- **İşlenen bulgular:** (1) `ST10` / `A < 0` yorumu düzeltildi, bölüm 15'e not kondu; (2) ihbar, kapı, %10 sınır, muafiyet ve `TP2` için 5 yeni elle çözülmüş kabul denetimi eklendi (26 → 31, tümü geçti) ve yapı gereği geçen denetimler bölüm 14'te işaretlendi; (3) üç yuvarlama hatası düzeltildi (`7,5` → `7,6`, `%60` → `%59`, `%81–92` → `%80–92`); (4) brüt tampon / 31.08 uyarısı `L = 5` kilidini de kapsayacak şekilde genişletildi; (5) özetteki tanım gereği hükümler işaretlendi ve başlık daraltıldı; (6) Vaka B kırılma eşikleri bölüm 13.6'ya, `%5/%20` kuralının E1/E2'de devreye girmediği bölüm 13.5'e, `%1` kilit içi satış ve `TP2` ihbar gün farkı bölüm 15'e eklendi.
- **Kayıt:** Denetim sonrası yapılan metin düzeltmeleri ikinci bir bağımsız denetimden geçmedi.

## Kaynaklar

- FSB (2023). *Revised Policy Recommendations to Address Structural Vulnerabilities from Liquidity Mismatch in Open-Ended Funds*.
- SPK, *Yatırım Fonlarına İlişkin Rehber*, 28.08.2026 tarih ve 52/1589 sayılı karar.
- Chen, Q., Goldstein, I. ve Jiang, W. (2010). Payoff complementarities and financial fragility. *Journal of Financial Economics*, 97(2), 239–262.
- Goldstein, I., Jiang, H. ve Ng, D. T. (2017). Investor flows and fragility in corporate bond funds. *Journal of Financial Economics*, 126(3), 592–613.
- Capponi, A., Glasserman, P. ve Weber, M. (2020). Swing pricing for mutual funds. *Management Science*, 66(8), 3581–3602. [Derleme (2023)](https://par.nsf.gov/servlets/purl/10523736), *Annual Review of Financial Economics*.
- Jin, D., Kacperczyk, M., Kahraman, B. ve Suntheim, F. (2022). Swing pricing and fragility in open-end mutual funds. *Review of Financial Studies*, 35(1), 1–50.
