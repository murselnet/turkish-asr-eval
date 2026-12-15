# Turkish ASR Eval

[Canlı demo](https://huggingface.co/spaces/murselnet/turkish-asr-eval) · [PyPI](https://pypi.org/project/turkish-asr-eval/) · [English](README.md)

Türkçe ses tanıma çıktınızı doğru metinle karşılaştırın. Python 3.10+ gerekir.
Ses dosyası veya API anahtarı gerekmez. Web demosu metinleri tarayıcıda işler.

```bash
python -m pip install turkish-asr-eval
turkish-asr-eval compare --reference "1500 TL gönder" --hypothesis "150 TL gönder"
turkish-asr-eval batch --input examples/pairs.csv --output rapor.html
```

Toplu işlemde [örnek CSV](examples/pairs.csv) biçimini kullanın. UTF-8 dosyasında
`reference,hypothesis` başlıkları gerekir. Çıktı için yeni bir HTML veya JSON dosyası seçin.

```python
from turkish_asr_eval import evaluate

r = evaluate("Kartımı iptal etmeyin", "Kartımı iptal edin", semantic=True)
print(f"Kelime hata oranı: {r.wer:.2%}")
print(r.critical_errors)
```

Kelime (WER) ve karakter (CER) hata oranlarında düşük değer daha iyidir.
`semantic=True` sayı, tutar, tarih, saat ve belirli olumsuzluk kalıplarını kontrol eder.
CLI bu kontrolleri varsayılan olarak açar. Uyarılar WER ve CER değerlerini değiştirmez.
Örneğin bir tutarın yazıyla karşılığı aynı olsa bile WER sıfırdan büyük olabilir.
Çok anlamlı sözcükler, bitişik sayılar ve desteklenmeyen ekler yanlış sonuç verebilir.
Uyarıları bağlam içinde değerlendirin. [Kapsam ve sınırlar](README.md#review-flags).
