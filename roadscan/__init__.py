"""
RoadScan çekirdek paketi.

Katmanlar:
  ayarlar   → tüm sabitler (yollar, eşik, sınıf adları, renkler)
  modeller  → cihaz seçimi ve modelleri bir kez yükleme
  tahmin    → görüntü + model + eşik → TahminSonucu (Gradio'dan bağımsız)
  cizim     → tespit kutularını görüntüye çizme
  ornekler  → test klasöründen sınıf dengeli örnek seçimi
  arayuz/   → yalnızca Gradio arayüzü (tema, HTML bileşenleri, sayfa düzeni)
"""
