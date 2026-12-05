# Skyvius: Uçta Yakın Mesafe Drone Tespiti

T3 Gemstone O1 kartı üzerinde, kameradan alınan görüntüde yakın mesafedeki drone'ları gerçek zamanlı tespit eden, tamamen çevrimdışı çalışan bir nesne tespiti uygulaması.

## Problem ve kullanım senaryosu

Yetkisiz ya da tehlikeli yakın mesafe drone varlığının hızlıca fark edilmesi gereken kapalı ve yarı kapalı alanlarda (tesis girişi, etkinlik alanı, laboratuvar) ağ bağlantısına güvenilemez ve görüntünün dışarı gönderilmesi istenmez. Tespit, görüntünün alındığı yerde, kart üzerinde yapılır: gecikme düşüktür, internet gerekmez ve görüntü cihazdan çıkmaz.

## Donanım düzeneği

[Kamera modeli ve bağlantı şekli (MIPI CSI / USB) düzenek kurulunca yazılacak.]

![Düzenek](docs/duzenek.jpg)

## Kurulum ve çalıştırma

Referans ortam: T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) + t3-gem-o1-edgeai 11.0.

Kurulum tamamlandıktan sonra uygulama internet bağlantısı olmadan çalışmalıdır.

```bash
# Kurulum (requirements.txt, apt.txt, varsa model dosyalarının indirilmesi ve kurulum.sh)
pip install -r requirements.txt   # sürümler requirements.txt içinde sabitlidir

# Uygulamayı çalıştırma
python3 src/degerlendir.py --test-seti test-seti --model-dizini model --sonuc sonuc.json

# test-seti/ ile değerlendirme (repo kök dizininden; degerlendir.sh'ı çalıştırır)
sudo python3 olcum/calistir.py --takim skyvius
```

## Model

- **Mimari:** YOLOv8n (ReLU etkinleştirmeli), giriş boyutu 640×640 [kesinleşince güncellenecek]
- **Model biçimi:** ONNX (opset 11), TIDL ile INT8 derlenmiş
- **Model dosyaları:** [`model/` altında ya da `model/indir.txt` içindeki HuggingFace/Kaggle bağlantısı, SHA256 ile]
- **Görev türü:** Nesne tespiti (tek sınıf: drone)
- **Başarım metriği ve gerekçesi:** mAP@0.5. Görevin amacı drone'un görüntüde bulunması ve yaklaşık yerinin doğru verilmesidir; sıkı kutu hizasından çok varlığın ve konumun doğru bulunması önemlidir. Bu nedenle IoU eşiği 0,5 seçilmiştir. Hesap `src/metrik.py` içindedir.
- **Eğitim verisi:** [Kendi çektiğimiz görüntüler: adet, çekim koşulları, etiketleme aracı. YOLO biçimi (`sinif x_merkez y_merkez genislik yukseklik`, normalize). Drone elde tutularak ya da hareket ettirilerek çekilir, uçurulmaz. Görüntülerde kişi bulunmaz.]
- **Test verisi:** Biçim [Test Seti Biçimleri](https://docs.t3gemstone.org/tr/competitions/t3-gemstone-challenge/edge-ai/test-set-formats) sayfasındaki nesne tespiti düzenidir: `goruntuler/`, `etiketler/` (YOLO `.txt`), `siniflar.txt`. [Boyutu ve eğitim verisinden ayrımı (farklı çekim oturumu) veri toplanınca yazılacak.]
- **Eğitim süreci:** [`yolov8n.pt` ağırlıklarından, SiLU yerine ReLU ile ince ayar; ortam ve süre eğitim yapılınca yazılacak. Betikler `training/` altında.]
- **Hızlandırıcıya derleme:** edgeai-tidl-tools `11_00_06_00` ile PC'de (x86, Ubuntu 22.04) INT8 derleme; kalibrasyon için kendi veri setimizden 100–200 görüntü. 5×5 MaxPool katmanları iki 3×3 MaxPool'a bölünür, son Conv'lardan sonrası kesilir. Derleme kartta yapılamaz; `artifacts/` karta kopyalanır.
- **Hızlandırıcıda / CPU'da çalışan kısım:** [Ölçüm sonrası yazılacak.] Beklenti: ağ gövdesi C7x hızlandırıcıda; kutu çözme (DFL + NMS) kartta numpy/OpenCV ile CPU'da.
- **Hazır model kullanıldıysa:** Ultralytics YOLOv8n başlangıç ağırlıkları (AGPL-3.0). [Lisans uyumu kesinleştirilecek.]

## Sonuçlar

[Model eğitilip kartta ölçülünce `sonuc.json` değerleri yazılacak.]

| | Değer |
|---|---|
| mAP@0.5 | |
| FPS | |
| Gecikme ortalama / p95 (ms) | |

[Hızlandırıcılı ve yalnız CPU karşılaştırması ölçülünce yazılacak.]

## Demo videosu

[Demo videosu çekilince YouTube bağlantısı eklenecek.]

## Bu yarışmadaki katkı

Proje bu yarışma için geliştirilmiştir.

## Kullanılan yapay zekâ araçları

Claude Code (Anthropic): repo iskeleti, değerlendirme betiği ve README taslağı için kullanıldı.

## Takım ve lisans

- **Takım:** skyvius
- **Takım Kaptanı:** [GitHub kullanıcı adı]
- **Üyeler:** [GitHub kullanıcı adları]
- **Danışman:** [var / yok; lise takımları için zorunludur]
- **Lisans:** Bu repodaki çalışmalar referans repodaki lisans koşullarına tabidir; [LICENSE](LICENSE) dosyasına bakın.
- **Üçüncü taraf model, veri seti ve kütüphaneler:** [adı, kaynağı, lisansı]
