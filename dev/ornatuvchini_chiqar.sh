#!/usr/bin/env bash
# Yuklab olish sahifasi va o'rnatuvchilarni GitHub'ga chiqaradi (bir marta bajariladi).
#
#   bash dev/ornatuvchini_chiqar.sh
#
# 1. GitHub Releases'da "ornatuvchi" degan release yaratib, unga dist/ dagi 2 ta o'rnatuvchini qo'yadi.
#    GitHub ularning har bir yuklab olinishini muddatsiz sanaydi — ilovadagi "⬇️ N kishi yukladi" shu son.
# 2. GitHub Pages'ni yoqadi: docs/index.html — bir tugmali yuklab olish sahifasi.
#
# Diqqat: o'rnatuvchilarni qayta yuklash (--clobber) ularning hisobini 0 ga tushiradi, shuning uchun
# release allaqachon bo'lsa, skript fayllarga tegmaydi. O'rnatuvchilarni o'zgartirish deyarli kerak emas:
# ular har doim ilovaning eng yangi versiyasini GitHub'dan oladi.
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1
command -v gh >/dev/null || { echo "❌ gh topilmadi"; exit 1; }
OMBOR="$(gh repo view --json nameWithOwner -q .nameWithOwner)" || { echo "❌ GitHub repozitoriy topilmadi (gh auth login?)"; exit 1; }
EGA="${OMBOR%%/*}"; NOM="${OMBOR##*/}"

if gh release view ornatuvchi >/dev/null 2>&1; then
    echo "✓ \"ornatuvchi\" release allaqachon bor (yuklashlar hisobi saqlanadi)"
else
    gh release create ornatuvchi dist/AudioTarjimon-Linux.sh dist/AudioTarjimon-Windows.bat \
        --title "Audio Tarjimon — o'rnatuvchi" \
        --notes "Yuklab olish sahifasi: https://${EGA,,}.github.io/$NOM/

**Windows:** AudioTarjimon-Windows.bat ni yuklab, ikki marta bosing.
**Linux:** terminalda: \`bash <(curl -fsSL https://github.com/$OMBOR/releases/download/ornatuvchi/AudioTarjimon-Linux.sh)\`

O'rnatuvchi har doim ilovaning eng yangi versiyasini o'rnatadi." \
        && echo "✓ Release yaratildi: https://github.com/$OMBOR/releases/tag/ornatuvchi" \
        || { echo "❌ Release yaratilmadi"; exit 1; }
fi

if gh api "repos/$OMBOR/pages" >/dev/null 2>&1; then
    echo "✓ GitHub Pages allaqachon yoqilgan"
else
    gh api -X POST "repos/$OMBOR/pages" -f "source[branch]=main" -f "source[path]=/docs" >/dev/null \
        && echo "✓ GitHub Pages yoqildi (sahifa 1-2 daqiqada ochiladi)" \
        || echo "⚠️  Pages yoqilmadi. Brauzerda: Settings → Pages → Branch: main, /docs → Save"
fi

echo
echo "Yuklab olish sahifasi:  https://${EGA,,}.github.io/$NOM/"
echo "Shu havolani do'stlaringizga yuboring."
