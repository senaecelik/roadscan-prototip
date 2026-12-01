"""
Tahmin (inference) katmanı.
Gradio'yu bilmez: görüntü + model adı + eşik alır, TahminSonucu döndürür.
Bu sayede arayüz olmadan da test edilebilir.
"""

import time
from dataclasses import dataclass

from roadscan.ayarlar import MODEL_TANIMLARI, SINIF_ADLARI_TR
from roadscan.modeller import CIHAZ, modelleri_yukle


@dataclass
class Tespit:
    """Tek bir hasar tespiti."""
    kod: str        # "D00", "D10", "D20", "D40"
    guven: float    # 0–1 arası güven skoru
    kutu: tuple     # (x1, y1, x2, y2) piksel koordinatları

    @property
    def ad(self):
        """Sınıfın Türkçe adı."""
        return SINIF_ADLARI_TR.get(self.kod, "?")


@dataclass
class TahminSonucu:
    """Bir görüntünün bir modelle tahmin sonucu."""
    model_adi: str
    esik: float
    sure_ms: float
    tespitler: list  # Tespit listesi, en güvenli olan başta

    def sayim(self):
        """Her sınıf için tespit sayısı (0 olanlar dahil)."""
        return {kod: sum(1 for t in self.tespitler if t.kod == kod) for kod in SINIF_ADLARI_TR}


def tahmin_et(model_adi, goruntu, esik):
    """PIL görüntüsü üzerinde tahmin yapar; eşiğin altındaki tespitler atılır.
    Görüntü, modelin eğitildiği çözünürlüğe (imgsz) ölçeklenir."""
    model = modelleri_yukle()[model_adi]
    imgsz = MODEL_TANIMLARI[model_adi]["imgsz"]
    goruntu = goruntu.convert("RGB")

    baslangic = time.perf_counter()
    sonuc = model.predict(goruntu, conf=esik, imgsz=imgsz, device=CIHAZ, verbose=False)[0]
    sure_ms = (time.perf_counter() - baslangic) * 1000

    tespitler = [
        Tespit(kod=model.names[int(k.cls)], guven=float(k.conf), kutu=tuple(k.xyxy[0].tolist()))
        for k in sonuc.boxes
    ]
    tespitler.sort(key=lambda t: t.guven, reverse=True)
    return TahminSonucu(model_adi=model_adi, esik=esik, sure_ms=sure_ms, tespitler=tespitler)
