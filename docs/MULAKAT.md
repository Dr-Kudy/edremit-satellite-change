# Edremit çalışmasını nasıl öğrenir ve anlatırsın?

Projeyi açıp aşağıdaki alıştırmaları kendin yap. Sonuçları açıklayabildiğin adımları örnek ver. Kodu tek başına yazdığını, sahada gözlem yaptığını veya değişimin nedenini kanıtladığını söyleme. Yapay zekâ kod, yöntem seçenekleri, görselleştirme ve testlerde rol aldı. Kendi katkını anlatırken gerçekten yaptığın kontrol ve kararları belirt.

## İlk iki dakika

1. [Karşılaştırma sayfasını](../explore.html) indirip tarayıcıda aç. İnternet gerekmez. **04b** seçiliyken 2018 ve 2026 arasındaki çizgiyi sürükle. Sarı kare 60 × 60 m. Her kenarda altı adet 10 m görüntü pikseli var. Bu ölçekte tek bir çatıyı güvenle tanımlayabilir misin?
2. Görüntü çiftini **2021 / 2024** yap. Radar grafiğinde 2021’den 2022’ye geç. 2018’e göre fark alçalan yörüngede −0,63 dB’den +5,00 dB’ye, yükselen yörüngede +1,28 dB’den +3,89 dB’ye çıkıyor. İki yön 2026’ya kadar her ağustosta başlangıcın en az 3 dB üzerinde. Arada ne olduğunu öğrenmek için 2021–2023 tarihli bağımsız görüntü aramak mantıklı. Elimizdeki veriden kesin yapım tarihi çıkmıyor.
3. **05**’i seç. Yükselen yörüngede +14,85 dB, alçalan yörüngede yalnızca +3,01 dB var. Radar eşiğini 3’ten 4’e getir. Bu örnek elenir, tüm çalışma alanında yedi hücreden beşi kalır. Sonra ayarları geri al.
4. **K1**’i aç. İki mevsimin optik koşulları sağlanıyor ama radarın iki yöndeki geri saçılımı da düşüyor. **K2**’de ilkbahar NDVI farkı pozitif. Tarım, toprak nemi, çıplak yüzey ve hasat takvimi olası açıklamalar. Bunlardan hangisinin baskın olduğunu bilmiyoruz.

## Sayıları kendin üret

Proje klasöründe terminal aç. Windows’ta gerekirse `python3` yerine `py -3` kullan.

```sh
python3 -m edremit
python3 -m unittest discover -s tests -v
```

Önce [sonuç özetini](../results/summary.json) ve [eşik tablosunu](../results/sensitivity.csv) incele. Sonra [analysis.py](../edremit/analysis.py) içinde sırayla `passes`, `screen`, `components` ve `diagnostics` işlevlerini bul. Beşer tarih neden eşleştirilmiş? 25 kombinasyon nereden geliyor? Aşağıdaki alıştırma, bütün radar eşiği seçeneklerini hafızadaki verilerle yeniden hesaplar.

```python
from edremit.analysis import cells, screen
selected, stats, grid = screen(dict(cells()))
for row in grid:
    if row["ndvi_max"] == -0.15:
        print(row["db"], row["count"], row["groups"])
```

Sırasıyla 2 dB’de 14 hücre ve 11 grup, 3 dB’de 7 hücre ve 5 grup, 4 dB’de 5 hücre ve 4 grup görmelisin. Aralarındaki fark, karar kuralına duyarlılığı anlatır. Bunlar istatistiksel güven sınırları değildir.

## Harita mühendisliği soruları

**04b’nin koordinatını elle bulabilir misin?** Satır 106, sütun 164, sayım sıfırdan başlıyor. Batı kenarı 485400 m, kuzey kenarı 4387820 m. Hücre merkezine gelmek için iki eksende de yarım hücre ekle. Doğu = 485400 + 164,5 × 60 = 495270 m. Kuzey = 4387820 − 106,5 × 60 = 4381430 m. EPSG:32635, WGS 84 / UTM 35 kuzey. [GeoJSON dosyasını](../results/sites.geojson) QGIS’te açıp proje koordinat sistemini buna ayarla. Dönüştürme ile yanlış koordinat sistemi atama arasındaki farkı açıkla.

**Neden 60 m?** B11’in doğal piksel aralığı 20 m. Kırmızı ve yakın kızılötesini önce 20 m’de ortalamak, kısa dalga kızılötesine sahte ayrıntı eklenmesini önler. Landsat’ın 30 m ızgarası farklı bir noktadan başlar. Bu konumda hedef kare bir yönde 15, 30, 15 m, diğer yönde 5, 30, 25 m örtüşme içerir. Bir kaynak piksel 15 × 5 m katkı yaparsa ağırlığı 75 / 3600 olur.

**Neden ilkbaharı da ölçtük?** Aynı 45.524 hücrede 2026 eksi 2018 ortalama NDVI farkı ağustosta −0,0223, ilkbaharda +0,0224. Mevsim değişince ortalama işaret de değişti. Bu sonuç, her hücrenin ters döndüğünü veya sekiz yıllık sürekli bir eğilimi göstermez.

**Neden NDVI ve NDBI tek başına yetmez?** NDVI = (yakın kızılötesi − kırmızı) / toplamları. NDBI = (kısa dalga kızılötesi − yakın kızılötesi) / toplamları. İki indeks ortak bandı zıt işaretle kullanır. Aynı fiziksel değişim ikisini de etkileyebilir.

**Neden radar değerlerini dB’ye çevirmeden önce ortalıyoruz?** dB logaritmiktir. Her 60 m hücredeki 36 doğrusal güç değerini ortalayıp 10 log₁₀ ile dönüştürüyoruz. 3 dB yaklaşık iki kat güçtür. Yüzeyin biçimi, nem ve bakış yönü de gücü etkiler. 10 m örnek aralığı, 10 m radar ayrıntısı garantisi vermez.

**En öğretici kalite kontrolü hangisiydi?** İki Sentinel-2 dağıtımında yüzde 95 ölçütü başarılıydı. Buna rağmen en büyük yansıma farkı 0,046 çıktı. Eski dağıtımda en düşük pozitif değere sıkışmış örnekleri fark ettik. Uyuşmayan gözlemler çıkarıldığında 59 hücre elendi. Ağustostaki 1.387 eşleşme 1.383 oldu, yedi aday aynı kaldı. Bir özet ölçünün örtebileceği hataları böyle sınadık.

**Yedi kare kaç hektar yapılaşma demek?** Her karenin izdüşüm alanı 3.600 m². Bu bilgi karenin ne kadarının yapılı olduğunu veya seçilemeyen gerçek değişimleri göstermez. Hedef örtü tanımı, iki tarihe ait bağımsız ve izinli yüksek çözünürlüklü referans, kör yorumlama ve seçilmeyen hücrelerde olasılıklı örnekleme gerekir. Önceki 500 örnek farklı bir 20 m kuralına aitti ve etiketleri boş kaldı.

## Mülakat provası

Bir dakikada problemi, üç ölçüm tekniğini, en güçlü karşı örneği ve sınırı anlat. Sonra bilgisayarda 05’in eşik değişimine tepkisini göster. Yapay zekâ katkısı sorulursa kullandığın araçları ve bizzat doğruladığın şeyleri ayır. Örneğin yukarıdaki işlemleri gerçekten tamamladığında “Yapay zekâ yardımıyla hazırlanan akışı çalıştırdım, 04b’nin merkezini elle denetledim ve eşik değişince hangi adayın elendiğini kontrol ettim” diyebilirsin. Henüz uygulamadığın bir adım için tamamlanmış iş iddiasında bulunma.
