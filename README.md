# RoadScan — Prototip Arayüz

VBM689 Derin Öğrenmenin Uygulamaları dersi, RoadScan grup projesi.
Yol fotoğraflarındaki hasarları önceden eğitilmiş **YOLOv8s** modelleriyle tespit eden bir web demosu (Gradio). **Model eğitimi yapılmaz, yalnızca tahmin yapılır.**

| Kod | Hasar türü |
|-----|------------|
| D00 | Boyuna çatlak |
| D10 | Enine çatlak |
| D20 | Timsah sırtı çatlak |
| D40 | Çukur |

## Özellikler
- Fotoğraf yükleme → kutu, sınıf (Türkçe adıyla) ve güven skoru çizilmiş sonuç
- Güven eşiği kaydırıcısı (varsayılan 0,25), değişince sonuç güncellenir
- Bulunan hasarlar tablosu + sınıf başına toplam sayı (renkli özet kartları)
- Model seçimi (Improved / Clean Baseline) ve **Karşılaştır** sekmesi (iki model yan yana)
- Test klasöründen 24 örnek görsel (sayfa başına 12). Seçim sınıf dengelidir: etiket dosyalarına bakılarak her sınıftan (D20 ve D40 dahil) eşit sayıda görüntü alınır. Uygulama her açıldığında yeni örnekler seçilir.
- Tahmin süresi (ms)

## Klasör yapısı
```
roadmap/
├── improved_icin_best.pt          ← ana model
├── baseline_clean_icin_best.pt    ← karşılaştırma modeli
├── baseline_icin_best.pt          ← sızıntılı veri, KULLANILMIYOR
├── processed_clean/test/          ← örnek görseller ve etiketler buradan okunur
└── prototip/
    ├── app.py                     ← giriş noktası: modelleri yükler, arayüzü başlatır
    ├── requirements.txt
    ├── pytest.ini
    ├── README.md
    ├── roadscan/                  ← uygulama paketi
    │   ├── ayarlar.py             ← TÜM sabitler: yollar, eşik, sınıf adları, renkler
    │   ├── modeller.py            ← cihaz seçimi (MPS/CPU) + modelleri bir kez yükleme
    │   ├── tahmin.py              ← görüntü → TahminSonucu (Gradio'dan bağımsız)
    │   ├── cizim.py               ← HUD tarzı kutu çizimi
    │   ├── ornekler.py            ← sınıf dengeli örnek seçimi
    │   └── arayuz/                ← yalnızca Gradio arayüzü
    │       ├── tema.py            ← renkler, fontlar
    │       ├── bilesenler.py      ← tablo, özet kartları, ölçüm şeridi, üst bant
    │       ├── sayfa.py           ← sekmeler, düzen ve olaylar
    │       └── statik/
    │           ├── stil.css
    │           └── koyu_mod.js
    └── testler/
        ├── test_yapi.py           ← modelsiz hızlı testler
        └── test_tahmin.py         ← modellerle tahmin testleri
```
Model dosyaları ve veri taşınmaz; `roadscan/ayarlar.py` bunları `../` göreli yoluyla okur.

> **Model dosyaları bu depoda yoktur.** `.pt` ağırlıkları ve RDD2022 test verisi boyutları nedeniyle depoya eklenmemiştir. Uygulamayı çalıştırmak için bu depoyu bir klasörün içine `prototip/` adıyla koyun ve aynı klasöre `improved_icin_best.pt`, `baseline_clean_icin_best.pt` ile `processed_clean/` klasörünü yerleştirin (yukarıdaki ağaçtaki gibi). Farklı bir yer kullanacaksanız yolları `roadscan/ayarlar.py` içinde güncelleyin.

### Katmanlar
Veri tek yönde akar: **ayarlar → modeller → tahmin → arayüz**.
- **Çekirdek** (`ayarlar`, `modeller`, `tahmin`, `cizim`, `ornekler`) Gradio'yu bilmez. Bu yüzden arayüz olmadan test edilebilir ve başka bir arayüze (ör. REST API) taşınabilir.
- **Arayüz** (`arayuz/`) yalnızca `TahminSonucu`'nu ekranda gösterilecek biçime çevirir; tahmin mantığı içermez.
- **`app.py`** yalnızca başlatıcıdır. Model dosyası eksikse çekirdek `ModelBulunamadiHatasi` fırlatır, `app.py` mesajı yazıp çıkar.

## Kurulum
Python **3.11** önerilir (3.15 için PyTorch paketi bulunmayabilir).

```bash
cd ~/Desktop/roadmap/prototip
/opt/homebrew/bin/python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Çalıştırma
```bash
source .venv/bin/activate     # her yeni terminalde bir kez
python app.py
```
Tarayıcıda **http://127.0.0.1:7860** adresini açın. Durdurmak için terminalde `Ctrl+C`.

Apple Silicon'da GPU hızlandırması (MPS) varsa otomatik kullanılır, yoksa CPU'ya geçilir. Kullanılan cihaz üst bantta yazar.

## Testler
```bash
pytest
```
- `test_yapi.py`: sınıf sırasının `data.yaml` ile aynı olması, örnek seçiminin dengesi, boş durum bileşenleri, arayüzün kurulabilmesi.
- `test_tahmin.py`: modellerin bir kez yüklenmesi, **modelin sınıf sırasının Türkçe adlarla eşleşmesi**, eşiğe uyulması, yüksek eşikte daha az tespit, çizimin görüntü boyutunu koruması.

Model dosyaları yoksa tahmin testleri atlanır (hata vermez).

## Model dosyasını değiştirme
Yeni bir `best.pt` eğitildiğinde iki yol var:

1. **Aynı adla değiştir:** yeni dosyayı `roadmap/improved_icin_best.pt` (veya `baseline_clean_icin_best.pt`) adıyla eskisinin yerine koyun.
2. **Yolu güncelle:** `roadscan/ayarlar.py` içindeki `MODEL_YOLLARI` sözlüğünde dosya yolunu değiştirin. Yeni bir model eklemek için sözlüğe yeni bir satır eklemeniz yeterlidir; menüde ve Karşılaştır sekmesinde kendiliğinden görünür.

Ardından:
1. `pytest` çalıştırın: yeni modelin sınıf sırası (D00, D10, D20, D40) farklıysa `test_model_sinif_adlari_eslesir` testi başarısız olur.
2. Uygulamayı **yeniden başlatın** (`Ctrl+C`, sonra `python app.py`). Modeller yalnızca açılışta yüklenir.

Dosya bulunamazsa uygulama açılmaz ve terminalde hangi dosyanın eksik olduğunu Türkçe olarak yazar.

## Sınırlılıklar
- **Model D40 (çukur) sınıfında zayıftır.** Çukur örnekleri çok azdır (test kümesinde 16 çukur kutusuna karşılık 567 boyuna çatlak kutusu) ve çukurlar farklı ışık/gölge koşullarında çok değişken görünür. Bu nedenle çukurlar kaçırılabilir veya düşük güvenle bulunabilir.
- **Demo sonuçları akademik ölçüm değildir.** Tek tek görüntülerde görülen sonuçlar modelin genel başarısını göstermez; raporlanan metrikler (mAP vb.) test kümesinin tamamı üzerinde ayrıca hesaplanmıştır.
- **Eğitim dağılımının dışındaki fotoğraflarda başarı düşer (alan kayması).** Modeller 640×640, araç üstü kameradan çekilmiş ABD Street View kareleriyle eğitildi. Farklı açı, çözünürlük, ülke veya kamerayla çekilmiş fotoğraflarda model hasarları bulamayabilir. Bu bir yazılım hatası değil, modelin sınırlılığıdır; çözümü veri çeşitlendirme ve ince ayardır (fine-tuning).
- Tahmin süresi bilgisayara ve ilk çalıştırmaya (ısınma) göre değişir; ilk tahmin genellikle daha yavaştır.
