"""
Sayfa düzeni (gr.Blocks) ve olaylar.
Sekmeler: TESPİT (her zaman) ve KARŞILAŞTIR (yalnızca birden fazla model tanımlıysa).
Solda dar ayar paneli, sağda büyük sonuç alanı.
"""

from pathlib import Path

import gradio as gr

from roadscan.arayuz import bilesenler
from roadscan.arayuz.tema import TEMA
from roadscan.ayarlar import MODEL_TANIMLARI, ORNEK_SAYFA_BOYUTU, VARSAYILAN_ESIK
from roadscan.cizim import kutulari_ciz
from roadscan.modeller import CIHAZ
from roadscan.ornekler import ornekleri_sec
from roadscan.tahmin import tahmin_et

STATIK = Path(__file__).parent / "statik"
MODEL_ADLARI = list(MODEL_TANIMLARI)
COKLU_MODEL = len(MODEL_ADLARI) > 1


# ---------------------------------------------------------------------------
# Olay fonksiyonları: tahmin yapar, sonucu arayüz çıktılarına çevirir
# ---------------------------------------------------------------------------
def tek_model_ciktisi(model_adi, goruntu, esik):
    """→ (çizilmiş görüntü, tablo, özet kartları, ölçüm şeridi)"""
    if goruntu is None:
        return (None, bilesenler.tespit_tablosu(None),
                bilesenler.ozet_kartlari(None), bilesenler.olcum_seridi(None))
    sonuc = tahmin_et(model_adi, goruntu, esik)
    return (kutulari_ciz(goruntu, sonuc.tespitler), bilesenler.tespit_tablosu(sonuc),
            bilesenler.ozet_kartlari(sonuc), bilesenler.olcum_seridi(sonuc))


def karsilastirma_ciktisi(goruntu, esik):
    """Aynı görüntüyü her modelle çalıştırır; çıktılar model sırasıyla art arda gelir."""
    ciktilar = []
    for model_adi in MODEL_ADLARI:
        ciktilar.extend(tek_model_ciktisi(model_adi, goruntu, esik))
    return ciktilar


def _sonuc_paneli(goruntu_yuksekligi):
    """Bir modelin sonuç bileşenleri: görüntü, ölçüm şeridi, kartlar, tablo.
    Döndürülen sıra olay fonksiyonlarının çıktı sırasıyla aynıdır."""
    gorsel = gr.Image(type="pil", label="Analiz", height=goruntu_yuksekligi, interactive=False)
    olcum = gr.HTML(bilesenler.olcum_seridi(None))
    kartlar = gr.HTML(bilesenler.ozet_kartlari(None))
    tablo = gr.Dataframe(bilesenler.tespit_tablosu(None), label="Tespit kaydı",
                         interactive=False, elem_classes="tablo")
    return [gorsel, tablo, kartlar, olcum]


def _ornek_listesi(ornekler, hedef):
    if ornekler:
        gr.Examples(ornekler, inputs=hedef,
                    label="Örnek görseller · modelin görmediği test bölmesinden (tıklayın)",
                    examples_per_page=ORNEK_SAYFA_BOYUTU)


# ---------------------------------------------------------------------------
# Sayfa
# ---------------------------------------------------------------------------
def arayuz_olustur():
    css = (STATIK / "stil.css").read_text(encoding="utf-8")
    koyu_mod_js = (STATIK / "koyu_mod.js").read_text(encoding="utf-8")
    ornekler = ornekleri_sec()

    with gr.Blocks(title="RoadScan", theme=TEMA, css=css, js=koyu_mod_js) as demo:
        gr.HTML(bilesenler.baslik_html(CIHAZ, MODEL_TANIMLARI))

        # ---- Sekme 1: Tespit ----
        with gr.Tab("◉ TESPİT"):
            with gr.Row(equal_height=False):
                with gr.Column(scale=2, min_width=300):
                    giris = gr.Image(type="pil", label="Giriş görüntüsü", height=300)
                    # Tek model varsa seçim kutusu gizlenir (ama değeri kullanılır).
                    model_secimi = gr.Radio(MODEL_ADLARI, value=MODEL_ADLARI[0],
                                            label="Model", visible=COKLU_MODEL)
                    esik = gr.Slider(0.05, 0.95, value=VARSAYILAN_ESIK, step=0.05,
                                     label="Güven eşiği",
                                     info="Bu değerin altındaki tespitler gösterilmez.")
                    buton = gr.Button("▶ TARAMAYI BAŞLAT", variant="primary")
                    _ornek_listesi(ornekler, giris)
                with gr.Column(scale=3):
                    ciktilar = _sonuc_paneli(goruntu_yuksekligi=480)

            girdiler = [model_secimi, giris, esik]
            # Görüntü, model veya eşik değişince sonuç kendiliğinden güncellenir.
            buton.click(tek_model_ciktisi, girdiler, ciktilar)
            giris.change(tek_model_ciktisi, girdiler, ciktilar)
            model_secimi.change(tek_model_ciktisi, girdiler, ciktilar)
            esik.release(tek_model_ciktisi, girdiler, ciktilar)  # kaydırıcı bırakılınca

        # ---- Sekme 2: Karşılaştır (yalnızca birden fazla model varsa) ----
        if COKLU_MODEL:
            with gr.Tab("⇄ KARŞILAŞTIR"):
                with gr.Row():
                    k_giris = gr.Image(type="pil", label="Giriş görüntüsü", height=260, scale=2)
                    with gr.Column(scale=3):
                        k_esik = gr.Slider(0.05, 0.95, value=VARSAYILAN_ESIK, step=0.05,
                                           label="Güven eşiği")
                        k_buton = gr.Button("⇄ KARŞILAŞTIR", variant="primary")
                        _ornek_listesi(ornekler, k_giris)

                k_ciktilar = []
                with gr.Row():
                    for model_adi in MODEL_ADLARI:
                        with gr.Column():
                            gr.HTML(f'<div class="panel-baslik">MODEL // {model_adi.upper()}</div>')
                            k_ciktilar += _sonuc_paneli(goruntu_yuksekligi=400)

                k_girdiler = [k_giris, k_esik]
                k_buton.click(karsilastirma_ciktisi, k_girdiler, k_ciktilar)
                k_giris.change(karsilastirma_ciktisi, k_girdiler, k_ciktilar)
                k_esik.release(karsilastirma_ciktisi, k_girdiler, k_ciktilar)

        gr.Markdown(
            "PROTOTİP · Buradaki sonuçlar akademik ölçüm değildir · "
            "Örnek görseller modelin eğitimde görmediği test bölmesinden seçilir.",
            elem_classes="not",
        )

    return demo
