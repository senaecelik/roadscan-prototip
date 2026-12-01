"""
Modele ihtiyaç duymayan hızlı testler: ayarlar, sızıntısız örnek seçimi, arayüz bileşenleri.
Çalıştırma (prototip/ içinde):  pytest
"""

from pathlib import Path

import gradio as gr
import pytest
import yaml

from roadscan import ayarlar
from roadscan.arayuz import bilesenler
from roadscan.ornekler import kimlik_deseni, manifest_oku, ornekleri_sec


def test_sinif_sirasi_data_yaml_ile_ayni():
    """Etiketlerdeki 0,1,2,3 numaraları SINIF_ADLARI_TR sırasıyla eşleşmeli."""
    if not ayarlar.VERI_YAML.exists():
        pytest.skip("data.yaml bulunamadı")
    adlar = yaml.safe_load(ayarlar.VERI_YAML.read_text())["names"]
    if isinstance(adlar, dict):  # {0: "D00", ...} biçimi de olabilir
        adlar = [adlar[i] for i in sorted(adlar)]
    assert list(ayarlar.SINIF_ADLARI_TR) == adlar


def test_her_sinifin_rengi_var():
    assert set(ayarlar.SINIF_RENKLERI) == set(ayarlar.SINIF_ADLARI_TR)
    assert ayarlar.hex_renk("D00").startswith("#") and len(ayarlar.hex_renk("D00")) == 7


def test_model_tanimlari_eksiksiz():
    """Her model tanımında yol, mimari ve imgsz olmalı."""
    assert ayarlar.MODEL_TANIMLARI
    for tanim in ayarlar.MODEL_TANIMLARI.values():
        assert isinstance(tanim["yol"], Path)
        assert tanim["mimari"]
        assert isinstance(tanim["imgsz"], int) and tanim["imgsz"] % 32 == 0  # YOLO adımı 32


def test_kimlik_deseni_dosya_adindan_bulur():
    manifest = {"x": {"source": "United_States"}, "y": {"source": "Japan"}}
    desen = kimlik_deseni(manifest)
    assert desen.search("test_00000_United_States_004746_jpg.rf.ab12.jpg").group(0) == "United_States_004746"
    assert desen.search("Japan_000123.jpg").group(0) == "Japan_000123"


def test_ornekler_yalnizca_test_bolmesinden():
    """SIZINTI KONTROLÜ: tüm örnekler modelin görmediği test bölmesinden gelmeli,
    24 farklı görüntü olmalı ve her sınıf en az bir örnekte bulunmalı."""
    if not ayarlar.MANIFEST.exists() or not ayarlar.GORUNTU_KLASORU.exists():
        pytest.skip("manifest veya görüntü klasörü bulunamadı")
    manifest = manifest_oku()
    desen = kimlik_deseni(manifest)
    ornekler = ornekleri_sec()

    assert len(ornekler) == ayarlar.ORNEK_SAYISI
    kimlikler = [desen.search(Path(y).name).group(0) for y in ornekler]
    assert len(set(kimlikler)) == len(kimlikler)
    assert all(manifest[k]["split"] == ayarlar.ORNEK_BOLMESI for k in kimlikler)
    for kod in ayarlar.SINIF_ADLARI_TR:
        assert any(int(manifest[k][f"n_{kod}"]) > 0 for k in kimlikler), f"{kod} örneği yok"


def test_bilesenler_bos_durum():
    """Görüntü yokken: 4 soluk kart, bekleme şeridi, başlıklı boş tablo."""
    assert bilesenler.ozet_kartlari(None).count('class="kart bos"') == 4
    assert bilesenler.olcum_seridi(None) == bilesenler.BEKLEME_HTML
    tablo = bilesenler.tespit_tablosu(None)
    assert list(tablo.columns) == bilesenler.TABLO_SUTUNLARI and tablo.empty


def test_baslik_ayarlardan_okunur():
    """Üst bantta model adı, mimari ve çözünürlük ayarlardan gelmeli."""
    html = bilesenler.baslik_html("mps", ayarlar.MODEL_TANIMLARI)
    for ad, tanim in ayarlar.MODEL_TANIMLARI.items():
        assert ad in html and tanim["mimari"] in html and str(tanim["imgsz"]) in html


def test_arayuz_kurulur():
    """Sayfa hatasız kurulmalı (sunucu başlatılmaz, model yüklenmez)."""
    from roadscan.arayuz.sayfa import arayuz_olustur
    assert isinstance(arayuz_olustur(), gr.Blocks)
