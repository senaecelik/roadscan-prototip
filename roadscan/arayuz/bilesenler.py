"""
Arayüz bileşenleri: TahminSonucu'nu ekranda gösterilecek biçimlere çevirir
(tablo, özet kartları, ölçüm şeridi) ve üst bandı üretir.
Sonuç yoksa (None) boş/bekleme hali döner.
"""

import pandas as pd

from roadscan.ayarlar import SINIF_ADLARI_TR, hex_renk

TABLO_SUTUNLARI = ["Sınıf", "Türkçe Adı", "Güven"]
BEKLEME_HTML = ('<div class="hud-olcum bekle">▸ GÖRÜNTÜ BEKLENİYOR — '
                'fotoğraf yükleyin veya örneklerden birini seçin</div>')


def tespit_tablosu(sonuc):
    """Bulunan hasarlar tablosu (boşken de başlıklar görünür)."""
    if sonuc is None:
        return pd.DataFrame(columns=TABLO_SUTUNLARI)
    return pd.DataFrame(
        [(t.kod, t.ad, round(t.guven, 3)) for t in sonuc.tespitler],
        columns=TABLO_SUTUNLARI,
    )


def ozet_kartlari(sonuc):
    """Her sınıf için toplam tespit sayısını renkli kartlar olarak (HTML) verir.
    Sayısı 0 olan sınıfların kartı soluk görünür."""
    sayim = sonuc.sayim() if sonuc else {kod: 0 for kod in SINIF_ADLARI_TR}
    kartlar = ""
    for kod, ad in SINIF_ADLARI_TR.items():
        adet = sayim[kod]
        sinif = "kart" if adet else "kart bos"
        kartlar += (
            f'<div class="{sinif}" style="--renk:{hex_renk(kod)}">'
            f'<div class="sayi">{adet:02d}</div>'
            f'<div class="kod">{kod}</div><div class="ad">{ad}</div></div>'
        )
    return f'<div class="kartlar">{kartlar}</div>'


def olcum_seridi(sonuc):
    """Sonucun altındaki gösterge şeridi: gecikme, tespit sayısı, model, eşik."""
    if sonuc is None:
        return BEKLEME_HTML
    return (
        '<div class="hud-olcum">'
        f'<span>GECİKME<b>{sonuc.sure_ms:06.1f} ms</b></span>'
        f'<span>TESPİT<b>{len(sonuc.tespitler):02d}</b></span>'
        f'<span>MODEL<b>{sonuc.model_adi.upper()}</b></span>'
        f'<span>EŞİK<b>{sonuc.esik:.2f}</b></span>'
        "</div>"
    )


def baslik_html(cihaz, model_tanimlari):
    """Üst bant: başlık, sistem durum çubuğu ve sınıf renk rozetleri.
    Model adı, mimari ve çözünürlük ayarlardan okunur (elle yazılmaz)."""
    rozetler = "".join(
        f'<span class="rozet" style="--renk:{hex_renk(k)}"><b>{k}</b> {ad}</span>'
        for k, ad in SINIF_ADLARI_TR.items()
    )
    modeller = " · ".join(model_tanimlari)
    mimariler = " · ".join(sorted({t["mimari"] for t in model_tanimlari.values()}))
    cozunurlukler = " · ".join(sorted({str(t["imgsz"]) for t in model_tanimlari.values()}))
    return f"""
<div class="hud-ust">
  <div class="hud-baslik">ROAD<b>SCAN</b><span class="alt">// YOL HASARI TESPİT SİSTEMİ</span></div>
  <div class="hud-durum">
    <span class="nokta"></span>ÇEVRİMİÇİ<i>│</i>MODEL<b>{modeller}</b><i>│</i>MİMARİ<b>{mimariler}</b><i>│</i>GİRDİ<b>{cozunurlukler} px</b><i>│</i>CİHAZ<b>{cihaz.upper()}</b><i>│</i>SINIF<b>{len(SINIF_ADLARI_TR)}</b><i>│</i>VBM689
  </div>
  <div class="rozetler">{rozetler}</div>
</div>
"""
