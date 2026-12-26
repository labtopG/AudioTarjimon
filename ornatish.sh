#!/usr/bin/env bash
# Audio Tarjimon — Linux o'rnatuvchi.
#
#   ./ornatish.sh                 — o'rnatish (bir marta). Keyin ilova Ilovalar menyusida va
#                                   Ish stolida chiqadi, ustiga bosib ochasiz.
#   ./ornatish.sh --olib-tashlash — menyu va Ish stolidagi yorliqni olib tashlash
#                                   (dastur papkasi va kutubxonangiz joyida qoladi).
cd "$(dirname "$(readlink -f "$0")")" || exit 1
PAPKA="$(pwd)"
NOM="audio-tarjimon.desktop"
ILOVALAR="$HOME/.local/share/applications"
ISH_STOLI="$(xdg-user-dir DESKTOP 2>/dev/null)"
[ -z "$ISH_STOLI" ] && ISH_STOLI="$HOME/Desktop"

if [ "$1" = "--olib-tashlash" ]; then
    rm -f "$ILOVALAR/$NOM" "$ISH_STOLI/$NOM"
    update-desktop-database "$ILOVALAR" >/dev/null 2>&1
    echo "✅ Yorliqlar olib tashlandi. Dasturni butunlay o'chirish uchun papkani o'chiring:"
    echo "   $PAPKA"
    echo "   Kutubxona va sozlamalar (videolaringiz): ${XDG_DATA_HOME:-$HOME/.local/share}/AudioTarjimon"
    exit 0
fi

echo "═══════════════════════════════════════"
echo "   Audio Tarjimon — o'rnatish"
echo "═══════════════════════════════════════"

# 1. Oyna (tkinter) bor, 3.10 yoki yangiroq Python
PYTHON=""
for nom in python3.12 python3.13 python3.11 python3.10 python3.14 python3; do
    if command -v "$nom" >/dev/null 2>&1 && \
       "$nom" -c "import sys, tkinter, venv; sys.exit(not (3, 10) <= sys.version_info[:2] <= (3, 14))" 2>/dev/null; then
        PYTHON="$nom"
        break
    fi
done
if [ -z "$PYTHON" ]; then
    echo "❌ Kerakli Python topilmadi. Avval o'rnating:"
    echo "   sudo apt install python3 python3-tk python3-venv"
    exit 1
fi
echo "✓ Python: $($PYTHON --version)"

# 2. Alohida muhit (.venv) va kutubxonalar
if [ ! -x .venv/bin/python ] || ! cmp -s requirements.txt .venv/tayyor; then
    echo "⏳ Kutubxonalar o'rnatilmoqda (birinchi marta bir necha daqiqa, internet kerak)..."
    if [ ! -x .venv/bin/python ]; then
        rm -rf .venv
        "$PYTHON" -m venv .venv || { echo "❌ Muhit yaratilmadi. O'rnating: sudo apt install python3-venv"; exit 1; }
        .venv/bin/python -m pip install -q --upgrade pip
    fi
    .venv/bin/python -m pip install -q -r requirements.txt || { echo "❌ Kutubxonalarni o'rnatishda xato (internetni tekshiring)."; exit 1; }
    cp requirements.txt .venv/tayyor
fi
echo "✓ Kutubxonalar tayyor"

# 3. Deno (YouTube'dan yuklash uchun)
if [ -x "$HOME/.deno/bin/deno" ] || command -v deno >/dev/null 2>&1; then
    echo "✓ Deno bor"
else
    read -r -p "Deno topilmadi (YouTube'dan yuklash uchun kerak). Hozir o'rnatilsinmi? [H/y] " javob
    case "$javob" in
        [yYnN]*) echo "  Keyinroq: curl -fsSL https://deno.land/install.sh | sh" ;;
        *) curl -fsSL https://deno.land/install.sh | sh -s -- -y --no-modify-path >/dev/null \
               && echo "✓ Deno o'rnatildi" || echo "⚠️  Deno o'rnatilmadi, keyinroq qayta urining" ;;
    esac
fi

# 4. Ilovalar menyusi va Ish stoli uchun yorliq
mkdir -p "$ILOVALAR"
cat > "$ILOVALAR/$NOM" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=Audio Tarjimon
GenericName=Video va kitob tarjimoni
Comment=Inglizcha video darslar va PDF kitoblarni o'zbek va rus tiliga tarjima qiladi
Exec="$PAPKA/.venv/bin/python" "$PAPKA/boshlash.pyw"
Path=$PAPKA
Icon=$PAPKA/rasmlar/logo_256.png
Terminal=false
Categories=Education;AudioVideo;
Keywords=tarjima;translate;youtube;dublyaj;uzbek;
StartupNotify=true
StartupWMClass=AudioTarjimon
EOF
chmod +x "$ILOVALAR/$NOM" boshlash.pyw ishga_tushirish.sh 2>/dev/null
update-desktop-database "$ILOVALAR" >/dev/null 2>&1
echo "✓ Ilovalar menyusiga qo'shildi"

if [ -d "$ISH_STOLI" ]; then
    cp "$ILOVALAR/$NOM" "$ISH_STOLI/$NOM"
    chmod +x "$ISH_STOLI/$NOM"
    # Ubuntu Ish stoli yorliqni "ishonchli" deb bilishi uchun (aks holda o'ng tugma → "Allow Launching")
    gio set "$ISH_STOLI/$NOM" metadata::trusted true 2>/dev/null
    echo "✓ Ish stoliga qo'shildi"
fi

echo
echo "✅ Tayyor! Audio Tarjimon'ni Ilovalar menyusidan yoki Ish stolidagi ikonkadan oching."
echo "   (Ish stolidagi ikonka birinchi marta ochilmasa: o'ng tugma → \"Allow Launching\")"
