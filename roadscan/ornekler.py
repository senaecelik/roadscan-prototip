"""
Örnek görsel seçimi.
Test klasöründen ORNEK_SAYISI kadar görüntü seçilir. Rastgele seçimde nadir
sınıflar (D20, D40) neredeyse hiç gelmeyeceği için seçim sınıf dengelidir:
etiket dosyalarına bakılır ve her sınıfı içeren görüntülerden eşit sayıda alınır.
Uygulama her açıldığında farklı örnekler seçilir.
"""

import random

from roadscan.ayarlar import ETIKET_KLASORU, ORNEK_SAYISI, SINIF_ADLARI_TR, TEST_KLASORU


def ornekleri_sec():
    """Örnek görsellerin dosya yollarını (str) döndürür; klasör yoksa boş liste."""
    if not TEST_KLASORU.exists():
        print(f"Uyarı: test klasörü bulunamadı, örnekler gösterilmeyecek: {TEST_KLASORU.resolve()}")
        return []
    dosyalar = sorted(TEST_KLASORU.glob("*.jpg"))

    # Etiket dosyasındaki sınıf numarası (0,1,2,3) → kod. Sıra data.yaml ile aynı.
    kodlar = list(SINIF_ADLARI_TR)  # ["D00", "D10", "D20", "D40"]
    sinif_gruplari = {kod: set() for kod in kodlar}
    for goruntu in dosyalar:
        etiket = ETIKET_KLASORU / (goruntu.stem + ".txt")
        if etiket.exists():
            for satir in etiket.read_text().splitlines():
                if satir.strip():
                    sinif_gruplari[kodlar[int(satir.split()[0])]].add(goruntu)

    # Her sınıftan eşit sayıda görüntü al (aynı görüntü iki kez seçilmez)
    secilen = []
    for kod in kodlar:
        adaylar = sorted(sinif_gruplari[kod] - set(secilen))
        secilen += random.sample(adaylar, min(ORNEK_SAYISI // len(kodlar), len(adaylar)))

    # Eksik kaldıysa (ör. etiket klasörü yoksa) rastgele tamamla
    kalan = [p for p in dosyalar if p not in secilen]
    secilen += random.sample(kalan, min(ORNEK_SAYISI - len(secilen), len(kalan)))
    random.shuffle(secilen)
    return [str(p) for p in secilen]
