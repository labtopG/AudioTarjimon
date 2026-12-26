#!/usr/bin/env bash
# Audio Tarjimon — Linux uchun ishga tushirgich.
# Birinchi marta kerakli kutubxonalarni o'zi o'rnatadi, keyingi safar darhol ochiladi.
cd "$(dirname "$0")" || exit 1

# 1. Oyna (tkinter) bor, versiyasi 3.10 yoki yangiroq Python'ni topamiz
PYTHON=""
for nom in python3.12 python3.13 python3.11 python3.14 python3; do
    if command -v "$nom" >/dev/null 2>&1 && \
       "$nom" -c "import sys, tkinter; sys.exit(not (3, 10) <= sys.version_info[:2] <= (3, 14))" 2>/dev/null; then
        PYTHON="$nom"
        break
    fi
done
if [ -z "$PYTHON" ]; then
    echo "❌ Oyna kutubxonasi (tkinter) bor Python topilmadi."
    echo "   O'rnating: sudo apt install python3 python3-tk python3-venv"
    exit 1
fi

# 2. Birinchi ishga tushirish: alohida muhit (.venv) va kutubxonalar
if [ ! -f .venv/tayyor ]; then
    echo "⏳ Birinchi ishga tushirish ($PYTHON): kutubxonalar o'rnatilmoqda, bir necha daqiqa kuting..."
    rm -rf .venv
    "$PYTHON" -m venv .venv || { echo "❌ Muhit yaratilmadi. O'rnating: sudo apt install python3-venv"; exit 1; }
    .venv/bin/python -m pip install --upgrade pip
    .venv/bin/python -m pip install -r requirements.txt || { echo "❌ Kutubxonalarni o'rnatishda xato."; exit 1; }
    cp requirements.txt .venv/tayyor
    echo "✅ Tayyor!"
fi

# 2b. Yangilanishdan keyin yangi kutubxona qo'shilgan bo'lsa — o'rnatamiz
if ! cmp -s requirements.txt .venv/tayyor; then
    echo "📦 Yangi kutubxonalar o'rnatilmoqda..."
    .venv/bin/python -m pip install -q -r requirements.txt && cp requirements.txt .venv/tayyor
fi

# 3. YouTube tez-tez o'zgaradi: yuklovchini jimgina yangilab qo'yamiz (internet bo'lmasa, o'tkazib yuboriladi)
.venv/bin/python -m pip install -q -U "yt-dlp[default]" --retries 0 --timeout 5 >/dev/null 2>&1

# 4. Deno (YouTube'dan yuklash uchun kerak)
export PATH="$HOME/.deno/bin:$PATH"
if ! command -v deno >/dev/null 2>&1; then
    echo "⚠️  Deno topilmadi, YouTube'dan yuklash ishlamasligi mumkin."
    echo "   O'rnatish: curl -fsSL https://deno.land/install.sh | sh"
fi

exec .venv/bin/python ilova.py
