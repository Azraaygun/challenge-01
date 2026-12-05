"""degerlendir.sh tarafından çağrılır: test-seti/ üzerinde mAP@0.5 + FPS/gecikme ölçer.

Test seti biçimi: goruntuler/*.jpg|png, etiketler/*.txt (YOLO, normalize), siniflar.txt.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np

from metrik import map_hesapla


def etiketleri_oku(yol):
    kutular = []
    if yol.is_file():
        for satir in yol.read_text(encoding="utf-8").splitlines():
            p = satir.split()
            if len(p) == 5:
                kutular.append((int(p[0]), tuple(float(x) for x in p[1:])))
    return kutular


def modeli_yukle(model_dizini):
    # TODO: model eğitilip derlenince doldurulacak (onnxruntime + TIDLExecutionProvider,
    # artifacts/ yolu, kutu çözme: DFL + NMS). Model yokken sahte sonuç ÜRETME.
    raise NotImplementedError("Model henüz eklenmedi: model/ ve tespit kodu yazılmalı")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test-seti", required=True)
    ap.add_argument("--model-dizini", required=True)
    ap.add_argument("--sonuc", required=True)
    a = ap.parse_args()

    ts = Path(a.test_seti)
    siniflar = [s for s in (ts / "siniflar.txt").read_text(encoding="utf-8").splitlines() if s.strip()]
    tespit = modeli_yukle(Path(a.model_dizini))  # tespit(goruntu_yolu) -> [(sinif, skor, (x,y,w,h))]

    goruntuler = sorted(p for p in (ts / "goruntuler").iterdir() if p.suffix.lower() in (".jpg", ".png"))
    tahminler, gercekler, sureler = [], [], []
    for g in goruntuler:
        for sinif, kutu in etiketleri_oku(ts / "etiketler" / (g.stem + ".txt")):
            gercekler.append((g.stem, sinif, kutu))
        t0 = time.perf_counter()
        sonuc = tespit(g)
        sureler.append((time.perf_counter() - t0) * 1000)
        tahminler += [(g.stem, s, sk, k) for s, sk, k in sonuc]

    deger = map_hesapla(tahminler, gercekler, len(siniflar))
    ort = float(np.mean(sureler))
    cikti = {
        "metrik_adi": "mAP@0.5",
        "metrik_degeri": round(deger, 4),
        "fps": round(1000 / ort, 2),
        "gecikme_ort_ms": round(ort, 2),
        "gecikme_p95_ms": round(float(np.percentile(sureler, 95)), 2),
        "ornek_sayisi": len(goruntuler),
    }
    Path(a.sonuc).write_text(json.dumps(cikti, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
