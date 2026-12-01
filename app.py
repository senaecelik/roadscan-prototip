"""
RoadScan — Yol Hasarı Tespiti Prototip Arayüzü
VBM689 Derin Öğrenmenin Uygulamaları (Hacettepe)

Giriş noktası: modelleri bir kez yükler, arayüzü kurar ve yerel sunucuyu başlatır.
Asıl kod roadscan/ paketindedir.

Çalıştırma:  python app.py   →   http://127.0.0.1:7860
"""

import sys

from roadscan.arayuz.sayfa import arayuz_olustur
from roadscan.ayarlar import GORUNTU_KLASORU
from roadscan.modeller import CIHAZ, ModelBulunamadiHatasi, modelleri_yukle


def main():
    # 1) Modelleri açılışta BİR KEZ yükle; dosya yoksa anlaşılır mesajla çık.
    try:
        modelleri_yukle()
    except ModelBulunamadiHatasi as hata:
        print(hata)
        sys.exit(1)
    print(f"Modeller hazır. Kullanılan cihaz: {CIHAZ}")

    # 2) Arayüzü kur ve yalnızca bu bilgisayarda yayınla.
    demo = arayuz_olustur()
    demo.launch(
        share=False,
        # Gradio güvenlik gereği yalnızca prototip/ klasöründeki dosyaları sunar.
        # Örnek görseller ../processed_clean altında olduğu için o klasöre okuma izni veriyoruz.
        allowed_paths=[str(GORUNTU_KLASORU.resolve())],
    )


if __name__ == "__main__":
    main()
