"""
Cihaz seçimi ve model yükleme.
Modeller yalnızca BİR KEZ yüklenir; her tahminde yeniden yüklemek saniyeler sürerdi.
"""

from functools import lru_cache

import torch
from ultralytics import YOLO

from roadscan.ayarlar import MODEL_TANIMLARI

# Apple Silicon'da MPS (Metal) varsa onu, yoksa CPU'yu kullan.
CIHAZ = "mps" if torch.backends.mps.is_available() else "cpu"


class ModelBulunamadiHatasi(FileNotFoundError):
    """Model dosyası yoksa anlaşılır bir Türkçe mesajla fırlatılır.
    Programdan çıkma kararını bu modül değil, app.py verir."""


@lru_cache(maxsize=1)
def modelleri_yukle():
    """{model adı: YOLO modeli} sözlüğü döndürür.
    lru_cache sayesinde ilk çağrıda yüklenir, sonraki çağrılar aynı sözlüğü verir."""
    modeller = {}
    for ad, tanim in MODEL_TANIMLARI.items():
        yol = tanim["yol"].resolve()
        if not yol.exists():
            raise ModelBulunamadiHatasi(
                f"\nHATA: '{ad}' model dosyası bulunamadı:\n  {yol}\n"
                "Model ağırlıkları GitHub deposunda yok; eğitimi yapan kişiden alınmalı.\n"
                "Dosyayı bu yola koyun ya da roadscan/ayarlar.py içindeki "
                "MODEL_TANIMLARI yolunu güncelleyin.\n"
                "(Ayrıntı: README.md → 'Model dosyasını değiştirme')\n"
            )
        print(f"Model yükleniyor: {ad}  ({yol.name}, {tanim['mimari']}, imgsz={tanim['imgsz']})")
        modeller[ad] = YOLO(str(yol))
    return modeller
