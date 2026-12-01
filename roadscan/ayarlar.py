"""
Projenin tüm sabitleri tek yerde.
Yeni bir best.pt geldiğinde ya da klasörler değiştiğinde yalnızca bu dosya güncellenir.
"""

from pathlib import Path

# prototip/ klasörü (bu dosya: prototip/roadscan/ayarlar.py)
PROTOTIP_DIR = Path(__file__).resolve().parent.parent

# --- Modeller ---
# Kaynak: github.com/BeratMert29/roadscan (ağırlıklar depoda yok, ayrıca alınır).
# Her model: dosya yolu, mimari ve eğitildiği çözünürlük (imgsz).
# Tahminde eğitimdeki imgsz kullanılmalı; A5_960 960 piksel ile eğitildi.
# Birden fazla model eklenirse arayüzde model seçimi ve Karşılaştır sekmesi
# kendiliğinden açılır.
MODEL_TANIMLARI = {
    "A5_960": {
        "yol": PROTOTIP_DIR / "../A5_960_best.pt",
        "mimari": "YOLOv8n",
        "imgsz": 960,
    },
}

# --- Örnek görseller (sızıntısız) ---
# Örnekler yalnızca modelin EĞİTİMDE GÖRMEDİĞİ görüntülerden seçilir.
# Hangi görüntünün hangi bölmede olduğu, modeli eğitenin manifest dosyasında yazar.
MANIFEST = PROTOTIP_DIR / "veri/rdd4_v1_manifest.csv"   # sütunlar: stem, split, n_D00..n_D40 ...
ORNEK_BOLMESI = "test"
GORUNTU_KLASORU = PROTOTIP_DIR / "../processed_clean"   # içindeki tüm .jpg'ler taranır (yalnızca okunur)
VERI_YAML = PROTOTIP_DIR / "../processed_clean/data.yaml"  # sınıf sırası (testlerde kontrol)

# --- Arayüz varsayılanları ---
VARSAYILAN_ESIK = 0.25
ORNEK_SAYISI = 24         # toplam örnek görsel
ORNEK_SAYFA_BOYUTU = 12   # bir sayfada gösterilen örnek

# --- Sınıflar (sıra data.yaml ile aynı olmalı: 0, 1, 2, 3) ---
SINIF_ADLARI_TR = {
    "D00": "Boyuna çatlak",
    "D10": "Enine çatlak",
    "D20": "Timsah sırtı çatlak",
    "D40": "Çukur",
}

# Her sınıf için sabit renk (RGB). Kutularda, rozetlerde ve kartlarda aynı
# renk kullanılır; böylece görüntüdeki renk ile özet kart eşleşir.
SINIF_RENKLERI = {
    "D00": (255, 77, 109),   # kırmızı-pembe
    "D10": (250, 204, 21),   # sarı
    "D20": (34, 211, 238),   # camgöbeği
    "D40": (192, 132, 252),  # mor
}


def hex_renk(kod):
    """(R, G, B) → '#rrggbb' (HTML/CSS için)."""
    return "#%02x%02x%02x" % SINIF_RENKLERI[kod]
