"""
Örnek görsel seçimi (sızıntısız).

Model, modeli eğitenin kendi veri bölmesiyle (rdd4_v1) eğitildi. Örnek olarak
eğitimde görülmüş bir görüntü gösterilirse sonuç olduğundan iyi görünür (sızıntı).
Bu yüzden:
  1) Manifest dosyası okunur: her görüntünün kimliği (stem, ör. United_States_004746)
     ve hangi bölmede olduğu (split: train/val/test) yazar.
  2) Yerel klasördeki görüntülerin adlarından bu kimlik çıkarılır.
  3) Yalnızca TEST bölmesindeki görüntüler aday olur.
  4) Manifest'teki sınıf sayılarına göre her sınıftan eşit sayıda seçilir.
Manifest yoksa sızıntı riski alınmaz: örnek gösterilmez, uyarı yazılır.
"""

import csv
import random
import re

from roadscan.ayarlar import (GORUNTU_KLASORU, MANIFEST, ORNEK_BOLMESI,
                              ORNEK_SAYISI, SINIF_ADLARI_TR)


def manifest_oku():
    """{stem: satır} sözlüğü. Satır sütunları: stem, source, split, n_D00 ... n_D40 ..."""
    with open(MANIFEST, newline="", encoding="utf-8") as f:
        return {satir["stem"]: satir for satir in csv.DictReader(f)}


def kimlik_deseni(manifest):
    """Dosya adından görüntü kimliğini bulan düzenli ifade.
    Kaynak adları (United_States, Japan, ...) manifest'ten alınır;
    ör. 'test_00000_United_States_004746_jpg.rf.ab12.jpg' → 'United_States_004746'."""
    kaynaklar = sorted({s["source"] for s in manifest.values()}, key=len, reverse=True)
    return re.compile("(?:" + "|".join(map(re.escape, kaynaklar)) + r")_\d+")


def ornek_adaylari(manifest):
    """{stem: dosya yolu}: yerelde bulunan ve ORNEK_BOLMESI'ndeki görüntüler.
    Aynı görüntünün birden çok kopyası varsa ilki alınır."""
    desen = kimlik_deseni(manifest)
    adaylar = {}
    for yol in sorted(GORUNTU_KLASORU.rglob("*.jpg")):
        eslesme = desen.search(yol.name)
        if eslesme and manifest.get(eslesme.group(0), {}).get("split") == ORNEK_BOLMESI:
            adaylar.setdefault(eslesme.group(0), yol)
    return adaylar


def ornekleri_sec():
    """Örnek görsellerin dosya yollarını (str) döndürür; gerekli dosyalar yoksa boş liste."""
    if not MANIFEST.exists():
        print(f"Uyarı: manifest bulunamadı, örnekler gösterilmeyecek: {MANIFEST.resolve()}\n"
              "(Sızıntı riski alınmaz: hangi görüntünün test bölmesinde olduğu bilinmeden örnek seçilmez.)")
        return []
    if not GORUNTU_KLASORU.exists():
        print(f"Uyarı: görüntü klasörü bulunamadı, örnekler gösterilmeyecek: {GORUNTU_KLASORU.resolve()}")
        return []

    manifest = manifest_oku()
    adaylar = ornek_adaylari(manifest)

    # Her sınıftan eşit sayıda görüntü al (aynı görüntü iki kez seçilmez)
    kodlar = list(SINIF_ADLARI_TR)
    secilen = []
    for kod in kodlar:
        havuz = [s for s in sorted(adaylar) if int(manifest[s][f"n_{kod}"]) > 0 and s not in secilen]
        secilen += random.sample(havuz, min(ORNEK_SAYISI // len(kodlar), len(havuz)))

    # Eksik kaldıysa kalan test görüntülerinden rastgele tamamla
    kalan = [s for s in sorted(adaylar) if s not in secilen]
    secilen += random.sample(kalan, min(ORNEK_SAYISI - len(secilen), len(kalan)))
    random.shuffle(secilen)
    return [str(adaylar[s]) for s in secilen]
