# Modül 2: TLY likidite uyumsuzluğu

> Betimleyici ölçümdür; usulsüzlük tespiti veya hipotez testi değildir.

Soru: TLY, %10–%25'lik bir çıkışı piyasayı bozmadan karşılayabilir miydi?

## Yeniden üretim

```bash
python analysis/src/module2_extract_positions.py --pdf-dir <pdf-klasörü>
python analysis/src/module2_liquidity_mismatch.py --panel <panel.parquet> --tefas-dir <tefas-klasörü>
```

PDF'ler ve fiyat paneli depoda değildir. PDF adları `<FON>_<YYYY.AA>.pdf` biçimindedir.
Sayıların kaynağı `data/processed/module2_results.json` dosyasıdır; önce
`acceptance_checks.tumu_gecti` alanına bakılmalıdır.

## Tasarım

| Rol | Portföy | Piyasa verisi |
|---|---|---|
| Ana sonuç | 31.07.2026 (KAP'a 03.08.2026'da yüklendi) | 31.07.2026'ya kadar |
| Duyarlılık | 31.08.2026 (yayın anı doğrulanamadı; PDF 01.09.2026 20:20'de düzenlenmiş) | 31.08.2026'ya kadar |
| Post-hoc | Aynı portföyler | 17.09–15.10.2026, ana sayılara girmez |

- **DTL** = pozisyon / (α × 20 günlük ortalama hacim), α = %10 ve %20.
- **İtfa günü:** `selale` her hisseden günlük azami miktarı satar (en hızlı yol, kalan portföy bozulur);
  `dilim` portföyü orantılı satar (kalan yatırımcıya adil yol).
- **Net tampon** = ters repo + mevduat + hazır değer + alacak − repo borcu − diğer borç.
- **Amihud:** |günlük log getiri| / milyar TL hacim, pencere medyanı ve evren yüzdeliği.
- **Fiyat etkisi:** 1 − exp(−Y·σ·√(Q/V)), Y = 0,5 / 1 / 1,5; σ 60 gün, V 20 gün.
- Corwin–Schultz BIST'te güvenilir olmadığı için kullanılmadı. Makas birkaç baz puan
  olduğundan bu ölçekte ihmal edildi.

## Şerhler

- Hacim, fonların kendi işlemlerini de içerir. Bu yüzden DTL büyük olasılıkla **alt sınırdır**.
- Karekök yasası Q/V ≲ 1 için ölçülmüştür. Burada Q/V 4–41'dir; sonuç bir dış değerlemedir.
- Kriz dönemindeki düşüş yalnız satış baskısı değildir: tasfiye kararı, soruşturma ve güven kaybı da vardır.
  Fiyat limiti nedeniyle Amihud payı ≈ %10'da kesilir; artış hacmin yok olmasından gelir.
- Fiili dolaşım, verinin kendi tanımıdır. Fon payı %100'ü aşabildiğinden (OZATD) bu tanım büyük fon
  paylarını muhtemelen dışarıda bırakır; oran "dolaşımın şu kadarını tutuyordu" diye okunmamalıdır.
- Kurucu toplamı TLY, TMV, THF ve DOH'tur. T3B raporu bulunamadı; toplam alt sınırdır.
- TP2 repo teminatı ile fon pozisyonları **toplanmaz**: teminatı kimin verdiği raporda görünmez, çakışma olabilir.
  Raporda görünmeyen ek teminat da olabilir.
- 31 Ağustos net tamponu büyük ölçüde takası bekleyen alacaktan gelir.
- **Ters repo karşı tarafa bağlıdır.** TLY'nin ters reposunun tamamı tek bir borsa dışı işlemdir
  (31 Temmuz 32,2 mlr TL, 31 Ağustos 38,9 mlr TL); teminatı aynı kurucunun bir gayrimenkul fonudur
  (`TRYTALP00036`). Karşı taraf öderse nakittir. Ödemezse net tampon %1,9 yerine **−%12,6** (31 Temmuz),
  %12,3 yerine **−%2,1** (31 Ağustos) olur. Portföy raporu karşı tarafı yazmaz;
  aynı gün ve aynı faizli (%43) KAP bildirimi [1641186](https://www.kap.org.tr/tr/Bildirim/1641186) Tera Yatırım'ı gösterir.
- **Repo borcu kurucu içidir.** TLY'nin 31 Temmuz'daki 23,35 mlr TL'lik repo borcu, TP2'nin ters repolarıyla kâğıt, sözleşme ve tutar
  bazında eşleşir ([Modül 3](MODULE3.md)). Eşleşme çıkarımdır; raporlar karşı tarafı yazmaz.

## Kaynaklar

- KAP portföy dağılım raporları, TLY: [Haziran](https://kap.org.tr/tr/api/file/download/4028328d9f0a0a58019f1fa852ba0fe9),
  [Temmuz](https://kap.org.tr/tr/api/file/download/4028328c9f52dc3f019fc82f8f2d7200) 2026.
  Ağustos 2026 ile TMV, THF, DOH ve TP2 raporları: KAP eklerinin Fintables kopyası
  (`storage.fintables.com/media/uploads/kap-attachments/<FON>_2026.<AA>.pdf`).
- Günlük fiyat, hacim ve fiili dolaşım: İş Yatırım. Fon pay sayısı: TEFAS.
- Amihud, Y. (2002). Illiquidity and stock returns. *Journal of Financial Markets*, 5(1), 31–56.
