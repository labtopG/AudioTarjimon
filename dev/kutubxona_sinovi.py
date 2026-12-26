"""O'rnatuvchi uchun: og'ir kutubxonalar shu kompyuterda ochiladimi? Ochilmasa, sababini yozadi (kod 1)."""
import importlib
import sys

for nom in ("numpy", "onnxruntime", "ctranslate2", "av", "tokenizers", "sentencepiece"):
    try:
        importlib.import_module(nom)
    except Exception as xato:          # noqa: BLE001
        print((nom + ": " + str(xato)).encode("ascii", "backslashreplace").decode())
        sys.exit(1)
