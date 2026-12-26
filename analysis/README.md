> Modül 2 (TLY likidite uyumsuzluğu): [MODULE2.md](MODULE2.md)  
> Modül 3 (bulaşma ağı): [MODULE3.md](MODULE3.md)  
> Modül 4 (balon ve fiyat davranışı): [MODULE4.md](MODULE4.md)  
> Modül 5 (olay çalışması ve DiD): [MODULE5.md](MODULE5.md)  
> Modül 6 (DSTKF tersine değerleme): [MODULE6.md](MODULE6.md)  
> Modül 7 (politika karşı-olgusalı, deneme): [MODULE7.md](MODULE7.md)

# Modül 1: Ex-ante TEFAS kırılganlık taraması

> Yüksek skor istatistiksel benzerliktir; fon veya kurucu hakkında usulsüzlük ya da risk tespiti değildir.

Soru: 1 Eylül 2026'ya kadar kamuya açık fon verisiyle hesaplanan basit bir skor, SPK'nın
2026/61 sayılı bülteninde listelenen fonları diğerlerinden ayırabiliyor mu?

## Yeniden üretim

Python 3.14 ile hazırlanmıştır. Depo kökünden:

```bash
python -m pip install -r analysis/requirements.txt
python analysis/src/module1_fragility_scanner.py --tefas-dir <tefas-klasörü> --makro-path <makro.parquet>
```

| Argüman | İçerik |
|---|---|
| `--tefas-dir` | `info_YAT_*.parquet` ve `dist_YAT_*.parquet` dosyaları (`TEFAS_DATA_DIR` ile de verilebilir) |
| `--makro-path` | `tarih` ve `tlref` kolonları olan parquet dosyası (`MAKRO_PATH` ile de verilebilir) |
| `--out-dir` | Çıktı klasörü (varsayılan: `analysis/data/processed`) |

Ham veri depoda değildir.

## Çıktılar

| Dosya | İçerik |
|---|---|
| `module1_ppf_scores.csv` | Para piyasası fonları: ham özellikler, yüzdelikler, F1–F4, skor, etiket |
| `module1_serbest_scores.csv` | Serbest fonlar: aynı kolonlar |
| `module1_results.json` | Testler, kıyaslar, duyarlılık, yanlış pozitifler, gri fonlar, post-hoc ek |

CSV'lerdeki `yanlis_pozitif_top5`, fonun kendi evreninde (A veya tüm serbest) ilk %5'e girip
etiketli olmadığını gösterir; tabaka içi liste JSON'dadır.

Performans sayıları bu dosyada tekrar edilmez; kaynak `module1_results.json` dosyasıdır.
Sonuç okunmadan önce `acceptance_checks.tumu_gecti` alanına bakılmalıdır.

## Tasarım

**Kesim:** 1 Eylül 2026 (dahil). Özellikler yalnız bu tarihe kadarki satırlardan üretilir.
Betik her koşuda kesim sonrası satırları rastgele bozup özellik matrisinin birebir aynı
kaldığını sınar.

**Etiket:** [SPK Bülteni 2026/61](https://spk.gov.tr/data/6aac56ff8f95db07100fd82d/2026-61.pdf)
listesi (7 kurucu, 131 fon). HPP ve HIN kodları ikincil kaynaktan
([FonAlfa](https://fonalfa.com/tasfiye-edilen-fonlar/)) alınmıştır. KSA kodla eşlenir.
Listedeki kurucuların listede olmayan fonları **gri** sayılır ve ana testten çıkar.

**Evrenler:** A = unvanında "Para Piyasası" geçenler; B = kalan serbest fonlar. Kesim gününde
fiyatı ve en az 60 pozitif fiyat günü olan fonlar skorlanır. THF ve KHA etiketlidir ancak
iki evrenin de dışındadır.

**Özellikler** (işaretler literatürden sabit, sonuç ters çıkarsa çevrilmez):

| Aile | İçerik |
|---|---|
| F1 | Yıllık bileşik getiri eksi bileşik [TCMB gecelik borç verme](https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB+TR/Main+Menu/Temel+Faaliyetler/Para+Politikasi/Merkez+Bankasi+Faiz+Oranlari/faiz-oranlari) tavanı |
| F2 | TLREF üzeri getirinin sıra otokorelasyonu ve Sharpe oranı |
| F3 | A: ters repo/taahhütlü satım ve özel kredi payı. B: varlık sınıfı HHI ve kaldıraç |
| F4 | Yatırımcı başına büyüklük ve net akım |

Skor, tabaka içi yüzdeliklerin eşit ağırlıklı ortalamasıdır (en az 3 aile dolu). Ağırlık,
eşik veya model araması yoktur. Ana pencere 120 iş günü; 60 ve 250 yalnız sağlamlık içindir.

**Testler:** Birincil test kurucu düzeyindedir (A ve özel olmayan serbest hisse fonları):
fon skorlarının medyanı, AUC (Mann–Whitney), 100.000 çekimlik tek yönlü permütasyon,
Bonferroni eşiği p < 0,025, bir-kurucu-dışarıda ve kurucu kümeli bootstrap. Fon düzeyi
Precision@K, Recall (%5, %10) ve ROC-AUC ikincildir; taban oranı ve ulaşılabilecek azami
Recall ile birlikte okunmalıdır.

**Post-hoc ek:** 1 Eylül – 14 Ekim 2026 akım özeti yalnız betimleyicidir; skora ve testlere
girmez. Fiyatı kesilen veya son günde fiyatı olmayan fonlarda sonraki çıkışlar gözlenemez.

## Metodolojik şerhler

- **Tek kriz, 7 kurucu.** Gelecek krizler için yakalama oranı iddiası yoktur.
- Bazı tabakalarda ilgili kurucuların bütün fonları listededir; etiket fiilen kurucu
  etiketidir. Etkin pozitif sayısı fon sayısı değil, kurucu sayısıdır.
- Etiket bir düzenleyici karardır, fon bazında temerrüt değildir.
- Özellikler kriz **sonrası** seçilmiştir. Veri ex-ante'dir, tasarım değildir.
- Arşiv 15 Ekim 2026'da indirilmiştir; geriye dönük düzeltme dışlanamaz. Beş yılda
  fon unvanı değişimi görülmediğinden TEFAS unvanları büyük olasılıkla indirme tarihini
  yansıtır; evren, tabaka ve kurucu unvandan türediği için kesim sızıntı testi bunu
  yakalayamaz.
- Ağustos 2026 öncesinde biten fon sayısı çok azdır. Bu hayatta kalma yanlılığına işaret
  eder; eski tarihli plasebo testleri güvenilir olmaz.
- Unvanda "Hisse Senedi" geçip geçmediği tek başına güçlü bir ayırıcıdır; havuzlanmış
  serbest fon AUC'si manşet sonuç sayılmaz. B-HİSSE tabakasında kurucunun fon sayısı tek
  başına yüksek bir kıyas (0,880) verir; PPF'de aynı kıyas 0,417 olduğundan savunulabilir
  ana bulgu PPF tarafıdır.
- Teminat, repo karşı tarafı ve vadesiz mevduat veri setinde ayrı görünmez; varlık sınıfı
  HHI'si tek hisse yoğunlaşmasını ölçmez.
- 60/250 günlük koşular pencere sağlamlığı içindir. Gri fon duyarlılığı ise boş bir
  kontroldür: 49 gri fonun tamamı DİĞER ve DÖVİZ tabakalarında yer aldığı için A ve
  B-HİSSE birincil sonuçlarını değiştirmez.
- Test başarısızsa sonuç "ayrıştırma gösterilemedi" diye yazılır, parametre değiştirilmez.

## Veri kaynakları

- TEFAS yatırım fonu (YAT) bilgi ve varlık dağılımı arşivi;
  kolon anlamları için [pytefas şeması](https://github.com/mirzazad/pytefas/blob/main/pytefas/schema.py)
- TCMB TLREF serisi ve faiz oranları tablosu
- [SPK Bülteni 2026/61](https://spk.gov.tr/data/6aac56ff8f95db07100fd82d/2026-61.pdf)

## Akademik referanslar

- Kacperczyk, M. ve Schnabl, P. (2013). How Safe Are Money Market Funds?
  *The Quarterly Journal of Economics*, 128(3), 1073–1122.
- Getmansky, M., Lo, A. W. ve Makarov, I. (2004). An Econometric Model of Serial Correlation
  and Illiquidity in Hedge Fund Returns. *Journal of Financial Economics*, 74(3), 529–609.
