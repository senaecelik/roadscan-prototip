"""
Modellerle gerçek tahmin testleri. Model dosyaları yoksa tümü atlanır.
Çalıştırma (prototip/ içinde):  pytest
"""

import pytest
from PIL import Image

from roadscan import ayarlar

if not all(yol.resolve().exists() for yol in ayarlar.MODEL_YOLLARI.values()):
    pytest.skip("model dosyaları bulunamadı", allow_module_level=True)

from roadscan.arayuz.sayfa import iki_model_ciktisi, tek_model_ciktisi  # noqa: E402
from roadscan.cizim import kutulari_ciz  # noqa: E402
from roadscan.modeller import modelleri_yukle  # noqa: E402
from roadscan.tahmin import TahminSonucu, tahmin_et  # noqa: E402


@pytest.fixture(scope="module")
def goruntu():
    """Test klasöründeki ilk görüntü (her çalıştırmada aynı)."""
    dosyalar = sorted(ayarlar.TEST_KLASORU.glob("*.jpg"))
    if not dosyalar:
        pytest.skip("test görüntüsü bulunamadı")
    return Image.open(dosyalar[0]).convert("RGB")


def test_modeller_bir_kez_yuklenir():
    """İki çağrı aynı sözlüğü döndürmeli (yeniden yükleme yok)."""
    assert modelleri_yukle() is modelleri_yukle()
    assert set(modelleri_yukle()) == set(ayarlar.MODEL_YOLLARI)


def test_model_sinif_adlari_eslesir():
    """Modelin içindeki sınıf sırası Türkçe sözlükle aynı olmalı.
    Yeni bir best.pt geldiğinde sınıfların karışmasını bu test yakalar."""
    for model in modelleri_yukle().values():
        assert list(model.names.values()) == list(ayarlar.SINIF_ADLARI_TR)


def test_tahmin_sonucu_esige_uyar(goruntu):
    sonuc = tahmin_et("Improved", goruntu, 0.25)
    assert isinstance(sonuc, TahminSonucu)
    assert sonuc.sure_ms > 0
    guvenler = [t.guven for t in sonuc.tespitler]
    assert all(g >= 0.25 for g in guvenler)
    assert guvenler == sorted(guvenler, reverse=True)  # en güvenli başta
    assert sum(sonuc.sayim().values()) == len(sonuc.tespitler)


def test_yuksek_esik_daha_az_tespit(goruntu):
    dusuk = tahmin_et("Improved", goruntu, 0.10)
    yuksek = tahmin_et("Improved", goruntu, 0.60)
    assert len(yuksek.tespitler) <= len(dusuk.tespitler)


def test_cizim_boyutu_korur(goruntu):
    sonuc = tahmin_et("Improved", goruntu, 0.10)
    assert kutulari_ciz(goruntu, sonuc.tespitler).size == goruntu.size
    assert kutulari_ciz(goruntu, []).size == goruntu.size


def test_arayuz_ciktilari(goruntu):
    """Olay fonksiyonları doğru sayıda çıktı vermeli (tek model: 4, iki model: 8)."""
    assert len(tek_model_ciktisi("Improved", goruntu, 0.25)) == 4
    assert len(iki_model_ciktisi(goruntu, 0.25)) == 4 * len(ayarlar.MODEL_YOLLARI)
    bos = tek_model_ciktisi("Improved", None, 0.25)
    assert bos[0] is None
