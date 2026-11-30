"""
Tespit kutularını görüntüye çizme (HUD tarzı).
Ultralytics'in hazır çizimi yerine kendimiz çiziyoruz; böylece etikette
Türkçe ad da görünür (ör. "D40 Çukur 0.62"). Her kutu:
yarı saydam dolgu + ince çerçeve + kalın köşe parantezleri + etiket.
"""

from PIL import Image, ImageDraw, ImageFont

from roadscan.ayarlar import SINIF_RENKLERI

VARSAYILAN_RENK = (0, 255, 0)


def _yazi_tipi_al(boyut=14):
    # macOS'taki Menlo (monospace) Türkçe karakterleri destekler; yoksa Arial, o da yoksa varsayılan.
    for yol in ("/System/Library/Fonts/Menlo.ttc",
                "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try:
            return ImageFont.truetype(yol, boyut)
        except OSError:
            continue
    return ImageFont.load_default()


YAZI_TIPI = _yazi_tipi_al()


def kutulari_ciz(goruntu, tespitler):
    """goruntu: PIL görüntüsü, tespitler: Tespit listesi → çizilmiş yeni görüntü."""
    # 1) Yarı saydam dolgu için ayrı bir katman çizip görüntünün üstüne koy
    katman = Image.new("RGBA", goruntu.size, (0, 0, 0, 0))
    katman_ciz = ImageDraw.Draw(katman)
    for t in tespitler:
        katman_ciz.rectangle(t.kutu, fill=SINIF_RENKLERI.get(t.kod, VARSAYILAN_RENK) + (45,))
    sonuc = Image.alpha_composite(goruntu.convert("RGBA"), katman).convert("RGB")

    ciz = ImageDraw.Draw(sonuc)
    for t in tespitler:
        x1, y1, x2, y2 = t.kutu
        renk = SINIF_RENKLERI.get(t.kod, VARSAYILAN_RENK)
        # 2) İnce çerçeve
        ciz.rectangle([x1, y1, x2, y2], outline=renk, width=1)
        # 3) Köşe parantezleri: kutunun kısa kenarının ~%25'i uzunluğunda
        k = max(6, min(20, int(min(x2 - x1, y2 - y1) * 0.25)))
        for cx, cy, yx, yy in [(x1, y1, 1, 1), (x2, y1, -1, 1), (x1, y2, 1, -1), (x2, y2, -1, -1)]:
            ciz.line([(cx, cy), (cx + yx * k, cy)], fill=renk, width=3)
            ciz.line([(cx, cy), (cx, cy + yy * k)], fill=renk, width=3)
        # 4) Etiket: renkli zemin üzerine koyu yazı (kutunun üstüne sığmazsa altına)
        etiket = f"{t.kod} {t.ad} {t.guven:.2f}"
        sol, ust, sag, alt = ciz.textbbox((0, 0), etiket, font=YAZI_TIPI)
        yukseklik = alt - ust + 6
        etiket_y = y1 - yukseklik - 2 if y1 - yukseklik - 2 > 0 else y2 + 2
        ciz.rectangle([x1, etiket_y, x1 + (sag - sol) + 8, etiket_y + yukseklik], fill=renk)
        ciz.text((x1 + 4, etiket_y + 3 - ust), etiket, fill=(5, 8, 13), font=YAZI_TIPI)
    return sonuc
