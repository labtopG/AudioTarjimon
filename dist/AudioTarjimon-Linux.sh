#!/usr/bin/env bash
# Audio Tarjimon — Linux uchun bir martalik o'rnatuvchi.
#
# Ishga tushirish (terminalda bitta qator):
#   bash <(curl -fsSL https://github.com/labtopG/AudioTarjimon/releases/download/ornatuvchi/AudioTarjimon-Linux.sh)
# yoki yuklab olingan faylni:
#   bash ~/Downloads/AudioTarjimon-Linux.sh
#
# Nima qiladi: kerakli dasturlarni (git, Python) tekshiradi, ilovani GitHub'dan ~/AudioTarjimon ga
# yuklab oladi va o'rnatadi. Oxirida ilova Ilovalar menyusida va Ish stolida paydo bo'ladi.
# Qayta ishga tushirilsa — ilovani eng yangi versiyaga yangilaydi.
OMBOR="${AUDIO_TARJIMON_OMBOR:-https://github.com/labtopG/AudioTarjimon.git}"
PAPKA="${AUDIO_TARJIMON_PAPKA:-$HOME/AudioTarjimon}"

echo "═══════════════════════════════════════"
echo "   Audio Tarjimon — yuklab olish"
echo "═══════════════════════════════════════"

python_tayyormi() {
    for nom in python3.12 python3.13 python3.11 python3.10 python3.14 python3; do
        if command -v "$nom" >/dev/null 2>&1 && \
           "$nom" -c "import sys, tkinter, venv, ensurepip; sys.exit(not (3, 10) <= sys.version_info[:2] <= (3, 14))" 2>/dev/null; then
            return 0
        fi
    done
    return 1
}

# 1. git va Python (oyna uchun tkinter bilan)
if ! command -v git >/dev/null 2>&1 || ! python_tayyormi; then
    echo "⏳ Kerakli dasturlar o'rnatiladi: git, python3-tk, python3-venv"
    if command -v apt-get >/dev/null 2>&1; then
        echo "   (kompyuter parolingiz so'ralishi mumkin)"
        sudo apt-get update -qq && sudo apt-get install -y git python3 python3-tk python3-venv
    elif command -v dnf >/dev/null 2>&1; then
        sudo dnf install -y git python3 python3-tkinter
    elif command -v pacman >/dev/null 2>&1; then
        sudo pacman -S --needed --noconfirm git python tk
    fi
    if ! command -v git >/dev/null 2>&1 || ! python_tayyormi; then
        echo "❌ git yoki Python (tkinter bilan) o'rnatilmadi. Qo'lda o'rnating, keyin qayta urining:"
        echo "   sudo apt install git python3 python3-tk python3-venv"
        exit 1
    fi
fi
echo "✓ git va Python bor"

# 2. Ilovani yuklab olish (yoki yangilash)
if [ -d "$PAPKA/.git" ]; then
    echo "⏳ Ilova allaqachon bor — yangilanmoqda: $PAPKA"
    git -C "$PAPKA" pull --ff-only || echo "⚠️  Yangilab bo'lmadi, mavjud versiya bilan davom etamiz"
else
    if [ -e "$PAPKA" ] && [ -n "$(ls -A "$PAPKA" 2>/dev/null)" ]; then
        PAPKA="$PAPKA-$(date +%Y%m%d)"
    fi
    echo "⏳ Ilova yuklab olinmoqda: $PAPKA"
    git clone -q "$OMBOR" "$PAPKA" || { echo "❌ Yuklab bo'lmadi. Internetni tekshirib, qayta urining."; exit 1; }
fi
echo "✓ Ilova yuklab olindi"

# 3. O'rnatish (kutubxonalar, Ish stoli va menyudagi ikonka)
# (curl ... | bash bilan ishga tushirilsa ham savollarga javob berish mumkin bo'lishi uchun — klaviaturadan o'qiymiz)
if [ ! -t 0 ] && ( exec < /dev/tty ) 2>/dev/null; then
    bash "$PAPKA/ornatish.sh" < /dev/tty
else
    bash "$PAPKA/ornatish.sh"
fi
