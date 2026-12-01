# RoadScan — Prototip Arayüz

VBM689 Derin Öğrenmenin Uygulamaları dersi, RoadScan grup projesi.
Yol fotoğraflarındaki hasarları önceden eğitilmiş bir **YOLOv8n** modeliyle tespit eden bir web demosu (Gradio). **Model eğitimi yapılmaz, yalnızca tahmin yapılır.**

Model ve eğitim kodu: [BeratMert29/roadscan](https://github.com/BeratMert29/roadscan).

| Kod | Hasar türü |
|-----|------------|
| D00 | Boyuna çatlak |
| D10 | Enine çatlak |
| D20 | Timsah sırtı çatlak |
| D40 | Çukur |

## Kullanılan model
| | |
|---|---|
| Deney | `A5_960_v8n_s0` |
| Mimari | YOLOv8n (COCO ön eğitimli) |
| Girdi çözünürlüğü | 960 px (tahminde de 960 kullanılır) |
| Veri | RDD2022, 7 ülke, 38.312 görüntü, `rdd4_v1` bölmesi (benzer görüntüler gruplanarak %70/15/15, seed 42) |
| Doğrulama sonucu | mAP50 **0,529** · mAP50-95 0,263 · D40 AP50-95 0,193 |

Metrikler eğitim deposunun README'sinden alınmıştır (doğrulama kümesi, tek seed). Test kümesi sonuçları henüz raporlanmamıştır.

## Özellikler
- Fotoğraf yükleme → kutu, sınıf (Türkçe adıyla) ve güven skoru çizilmiş sonuç
- Güven eşiği kaydırıcısı (varsayılan 0,25), değişince sonuç güncellenir
- Bulunan hasarlar tablosu + sınıf başına toplam sayı (renkli özet kartları)
- **Sızıntısız örnek görseller:** 24 örnek (sayfa başına 12), yalnızca modelin eğitimde görmediği **test bölmesinden**, sınıf dengeli seçilir (bkz. "Örnek görseller nasıl seçilir?")
- Tahmin süresi (ms)
- Birden fazla model tanımlanırsa model seçimi ve **Karşılaştır** sekmesi kendiliğinden açılır

## Klasör yapısı
```
roadmap/
├── A5_960_best.pt                 ← model ağırlıkları (depoda yok, ayrıca alınır)
├── processed_clean/               ← yerel görüntüler (yalnızca okunur)
└── prototip/
    ├── app.py                     ← giriş noktası: modeli yükler, arayüzü başlatır
    ├── requirements.txt
    ├── pytest.ini
    ├── README.md
    ├── veri/
    │   └── rdd4_v1_manifest.csv   ← görüntü → bölme listesi (depoda yok, ayrıca alınır)
    ├── roadscan/                  ← uygulama paketi
    │   ├── ayarlar.py             ← TÜM sabitler: model tanımları, yollar, eşik, sınıflar, renkler
    │   ├── modeller.py            ← cihaz seçimi (MPS/CPU) + modelleri bir kez yükleme
    │   ├── tahmin.py              ← görüntü → TahminSonucu (Gradio'dan bağımsız)
    │   ├── cizim.py               ← HUD tarzı kutu çizimi
    │   ├── ornekler.py            ← test bölmesinden sınıf dengeli örnek seçimi
    │   └── arayuz/                ← yalnızca Gradio arayüzü
    │       ├── tema.py            ← renkler, fontlar
    │       ├── bilesenler.py      ← tablo, özet kartları, ölçüm şeridi, üst bant
    │       ├── sayfa.py           ← sekmeler, düzen ve olaylar
    │       └── statik/
    │           ├── stil.css
    │           └── koyu_mod.js
    └── testler/
        ├── test_yapi.py           ← modelsiz hızlı testler (sızıntı kontrolü dahil)
        └── test_tahmin.py         ← modelle tahmin testleri
```

### Katmanlar
Veri tek yönde akar: **ayarlar → modeller → tahmin → arayüz**.
- **Çekirdek** (`ayarlar`, `modeller`, `tahmin`, `cizim`, `ornekler`) Gradio'yu bilmez. Bu yüzden arayüz olmadan test edilebilir ve başka bir arayüze (ör. REST API) taşınabilir.
- **Arayüz** (`arayuz/`) yalnızca `TahminSonucu`'nu ekranda gösterilecek biçime çevirir; tahmin mantığı içermez.
- **`app.py`** yalnızca başlatıcıdır. Model dosyası eksikse çekirdek `ModelBulunamadiHatasi` fırlatır, `app.py` mesajı yazıp çıkar.

## Gerekli dosyalar (depoda yok)
Boyutları ve sahiplikleri nedeniyle şu dosyalar bu depoya eklenmemiştir:

1. **Model ağırlıkları:** `A5_960_v8n_s0` deneyinin `weights/best.pt` dosyası. Eğitimi yapan kişiden alınıp `roadmap/A5_960_best.pt` olarak konur.
2. **Manifest:** [`data/processed/rdd4_v1/manifest.csv`](https://github.com/BeratMert29/roadscan/blob/main/data/processed/rdd4_v1/manifest.csv) → `prototip/veri/rdd4_v1_manifest.csv`.
3. **Görüntüler:** RDD2022 görüntüleri `roadmap/processed_clean/` altında.

Yollar farklıysa `roadscan/ayarlar.py` içinden güncellenir.

## Kurulum
Python **3.11** önerilir (3.15 için PyTorch paketi bulunmayabilir).

```bash
cd ~/Desktop/roadmap/prototip
/opt/homebrew/bin/python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Çalıştırma
```bash
.venv/bin/python app.py
```
Tarayıcıda **http://127.0.0.1:7860** adresini açın. Terminal açık kaldığı sürece uygulama çalışır; durdurmak için `Ctrl+C`.

Apple Silicon'da GPU hızlandırması (MPS) varsa otomatik kullanılır, yoksa CPU'ya geçilir. Kullanılan cihaz üst bantta yazar.

## Testler
```bash
.venv/bin/python -m pytest
```
- `test_yapi.py`: sınıf sırası, model tanımları, **örneklerin yalnızca test bölmesinden gelmesi (sızıntı kontrolü)**, boş durum bileşenleri, arayüzün kurulabilmesi.
- `test_tahmin.py`: modelin bir kez yüklenmesi, **modelin sınıf sırasının Türkçe adlarla eşleşmesi**, eşiğe uyulması, yüksek eşikte daha az tespit, kutuların görüntü içinde kalması, çizimin boyutu koruması.

Model dosyası yoksa tahmin testleri atlanır (hata vermez).

## Örnek görseller nasıl seçilir?
Model, eğitimi yapanın kendi veri bölmesiyle (`rdd4_v1`) eğitildi. Yerel `processed_clean/test` klasörü **bu bölmeyle aynı değildir**: oradaki 737 görüntünün 525'i (%71) yeni modelin **eğitim** kümesindedir. Bu görüntüleri örnek olarak göstermek sonuçları olduğundan iyi gösterirdi (sızıntı).

Bu yüzden `ornekler.py`:
1. Manifest'ten her görüntünün kimliğini (ör. `United_States_004746`) ve bölmesini okur,
2. Yerel dosya adlarından aynı kimliği çıkarır,
3. Yalnızca **test** bölmesindeki görüntüleri aday yapar (yerelde 625 görüntü),
4. Manifest'teki sınıf sayılarına göre her sınıftan eşit sayıda seçer.

Manifest yoksa örnek gösterilmez ve terminale uyarı yazılır.

## Model dosyasını değiştirme
Yeni bir `best.pt` geldiğinde:

1. **Aynı adla değiştir:** dosyayı `roadmap/A5_960_best.pt` olarak eskisinin yerine koyun, **ya da**
2. **Tanımı güncelle:** `roadscan/ayarlar.py` içindeki `MODEL_TANIMLARI`'nda yolu, mimariyi ve **eğitimdeki `imgsz`** değerini girin. Karşılaştırma için sözlüğe ikinci bir model eklemeniz yeterlidir; model seçimi ve Karşılaştır sekmesi kendiliğinden açılır.

Ardından:
1. `pytest` çalıştırın: yeni modelin sınıf sırası (D00, D10, D20, D40) farklıysa `test_model_sinif_adlari_eslesir` başarısız olur.
2. Model farklı bir veri bölmesiyle eğitildiyse **o bölmenin manifest'ini** kullanın; yoksa örneklerde sızıntı olabilir.
3. Uygulamayı **yeniden başlatın**. Modeller yalnızca açılışta yüklenir.

Dosya bulunamazsa uygulama açılmaz ve terminalde hangi dosyanın eksik olduğunu Türkçe olarak yazar.

## Sınırlılıklar
- **Demo sonuçları akademik ölçüm değildir.** Tek tek görüntülerde görülen sonuçlar modelin genel başarısını göstermez; metrikler (mAP vb.) bir kümenin tamamı üzerinde hesaplanır.
- **D40 (çukur) en zor sınıftır.** D40 AP50-95 değeri (0,193) genel ortalamanın (0,263) altındadır; çukurlar ışık, gölge ve su birikintisine göre çok değişken görünür.
- **Örnekler yalnızca ABD görüntülerinden gelir.** Model 7 ülkeyle eğitilmiş olsa da yerelde yalnızca ABD görüntüleri bulunduğu için örnek görseller ABD sokaklarıdır.
- **Eğitim dağılımının dışındaki fotoğraflarda başarı düşebilir (alan kayması).** Çok farklı açı, çözünürlük veya kamerayla çekilmiş fotoğraflarda model hasarları kaçırabilir. Bu bir yazılım hatası değil, modelin sınırlılığıdır.
- Tahmin süresi bilgisayara ve ilk çalıştırmaya (ısınma) göre değişir; ilk tahmin genellikle daha yavaştır. 960 px girdi, 640 px'e göre daha yavaştır.
