"""
Modellerle gerçek tahmin testleri. Model dosyaları yoksa tümü atlanır.
Çalıştırma (prototip/ içinde):  pytest
"""

import pytest
from PIL import Image

from roadscan import ayarlar

if not all(t["yol"].resolve().exists() for t in ayarlar.MODEL_TANIMLARI.values()):
    pytest.skip("model dosyaları bulunamadı (README → 'Gerekli dosyalar')", allow_module_level=True)

from roadscan.arayuz.sayfa import karsilastirma_ciktisi, tek_model_ciktisi  # noqa: E402
from roadscan.cizim import kutulari_ciz  # noqa: E402
from roadscan.modeller import modelleri_yukle  # noqa: E402
from roadscan.tahmin import TahminSonucu, tahmin_et  # noqa: E402

MODEL = next(iter(ayarlar.MODEL_TANIMLARI))  # ilk (ana) model


@pytest.fixture(scope="module")
def goruntu():
    """Görüntü klasöründeki ilk görüntü (her çalıştırmada aynı)."""
    ilk = next(iter(sorted(ayarlar.GORUNTU_KLASORU.rglob("*.jpg"))), None)
    if ilk is None:
        pytest.skip("görüntü bulunamadı")
    return Image.open(ilk).convert("RGB")


def test_modeller_bir_kez_yuklenir():
    """İki çağrı aynı sözlüğü döndürmeli (yeniden yükleme yok)."""
    assert modelleri_yukle() is modelleri_yukle()
    assert set(modelleri_yukle()) == set(ayarlar.MODEL_TANIMLARI)


def test_model_sinif_adlari_eslesir():
    """Modelin içindeki sınıf sırası Türkçe sözlükle aynı olmalı.
    Yeni bir best.pt geldiğinde sınıfların karışmasını bu test yakalar."""
    for model in modelleri_yukle().values():
        assert list(model.names.values()) == list(ayarlar.SINIF_ADLARI_TR)


def test_tahmin_sonucu_esige_uyar(goruntu):
    sonuc = tahmin_et(MODEL, goruntu, 0.25)
    assert isinstance(sonuc, TahminSonucu)
    assert sonuc.sure_ms > 0
    guvenler = [t.guven for t in sonuc.tespitler]
    assert all(g >= 0.25 for g in guvenler)
    assert guvenler == sorted(guvenler, reverse=True)  # en güvenli başta
    assert sum(sonuc.sayim().values()) == len(sonuc.tespitler)


def test_yuksek_esik_daha_az_tespit(goruntu):
    dusuk = tahmin_et(MODEL, goruntu, 0.10)
    yuksek = tahmin_et(MODEL, goruntu, 0.60)
    assert len(yuksek.tespitler) <= len(dusuk.tespitler)


def test_kutular_goruntu_icinde(goruntu):
    """imgsz farklı olsa bile kutular orijinal görüntü koordinatlarında olmalı."""
    genislik, yukseklik = goruntu.size
    for t in tahmin_et(MODEL, goruntu, 0.10).tespitler:
        x1, y1, x2, y2 = t.kutu
        assert -1 <= x1 < x2 <= genislik + 1 and -1 <= y1 < y2 <= yukseklik + 1


def test_cizim_boyutu_korur(goruntu):
    sonuc = tahmin_et(MODEL, goruntu, 0.10)
    assert kutulari_ciz(goruntu, sonuc.tespitler).size == goruntu.size
    assert kutulari_ciz(goruntu, []).size == goruntu.size


def test_arayuz_ciktilari(goruntu):
    """Olay fonksiyonları doğru sayıda çıktı vermeli (model başına 4)."""
    assert len(tek_model_ciktisi(MODEL, goruntu, 0.25)) == 4
    assert len(karsilastirma_ciktisi(goruntu, 0.25)) == 4 * len(ayarlar.MODEL_TANIMLARI)
    assert tek_model_ciktisi(MODEL, None, 0.25)[0] is None
