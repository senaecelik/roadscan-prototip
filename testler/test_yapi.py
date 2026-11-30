"""
Modele ihtiyaç duymayan hızlı testler: ayarlar, örnek seçimi, arayüz bileşenleri.
Çalıştırma (prototip/ içinde):  pytest
"""

from pathlib import Path

import gradio as gr
import pytest
import yaml

from roadscan import ayarlar
from roadscan.arayuz import bilesenler
from roadscan.ornekler import ornekleri_sec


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


def test_ornek_secimi_dengeli():
    """24 farklı örnek seçilmeli ve her sınıf en az bir örnekte bulunmalı."""
    if not ayarlar.TEST_KLASORU.exists():
        pytest.skip("test klasörü bulunamadı")
    ornekler = ornekleri_sec()
    assert len(ornekler) == ayarlar.ORNEK_SAYISI
    assert len(set(ornekler)) == len(ornekler)

    kodlar = list(ayarlar.SINIF_ADLARI_TR)
    gorulen = set()
    for yol in ornekler:
        etiket = ayarlar.ETIKET_KLASORU / (Path(yol).stem + ".txt")
        for satir in etiket.read_text().splitlines():
            if satir.strip():
                gorulen.add(kodlar[int(satir.split()[0])])
    assert gorulen == set(kodlar)


def test_bilesenler_bos_durum():
    """Görüntü yokken: 4 soluk kart, bekleme şeridi, başlıklı boş tablo."""
    assert bilesenler.ozet_kartlari(None).count('class="kart bos"') == 4
    assert bilesenler.olcum_seridi(None) == bilesenler.BEKLEME_HTML
    tablo = bilesenler.tespit_tablosu(None)
    assert list(tablo.columns) == bilesenler.TABLO_SUTUNLARI and tablo.empty


def test_arayuz_kurulur():
    """Sayfa hatasız kurulmalı (sunucu başlatılmaz)."""
    from roadscan.arayuz.sayfa import arayuz_olustur
    assert isinstance(arayuz_olustur(), gr.Blocks)
