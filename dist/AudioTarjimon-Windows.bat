@echo off
REM Audio Tarjimon - Windows uchun bir martalik o'rnatuvchi. Ikki marta bosing.
REM Nima qiladi: kerak bo'lsa Git'ni o'rnatadi, ilovani GitHub'dan %USERPROFILE%\AudioTarjimon ga
REM yuklab oladi va o'rnatadi. Oxirida Ish stoli va Pusk menyusida "Audio Tarjimon" ikonkasi paydo bo'ladi.
REM Qayta ishga tushirilsa - ilovani eng yangi versiyaga yangilaydi.
setlocal
chcp 65001 >nul
title Audio Tarjimon - yuklab olish
set "OMBOR=https://github.com/labtopG/AudioTarjimon.git"
set "PAPKA=%USERPROFILE%\AudioTarjimon"

echo =======================================
echo    Audio Tarjimon - yuklab olish
echo =======================================

REM 1. Git
where git >nul 2>nul
if errorlevel 1 if exist "%ProgramFiles%\Git\cmd\git.exe" set "PATH=%PATH%;%ProgramFiles%\Git\cmd"
where git >nul 2>nul
if errorlevel 1 (
    echo Git o'rnatilmoqda - bir necha daqiqa...
    winget install --id Git.Git -e --source winget --accept-source-agreements --accept-package-agreements
    set "PATH=%PATH%;%ProgramFiles%\Git\cmd"
)
where git >nul 2>nul
if errorlevel 1 (
    echo.
    echo Git topilmadi. https://git-scm.com/download/win dan o'rnating va bu faylni qayta ishga tushiring.
    pause
    exit /b 1
)
echo Git bor

REM 2. Ilovani yuklab olish yoki yangilash
if exist "%PAPKA%\.git" (
    echo Ilova allaqachon bor - yangilanmoqda: %PAPKA%
    git -C "%PAPKA%" pull --ff-only
) else (
    echo Ilova yuklab olinmoqda: %PAPKA%
    git clone -q "%OMBOR%" "%PAPKA%"
)
if not exist "%PAPKA%\ornatish.bat" (
    echo.
    echo Yuklab bo'lmadi. Internetni tekshirib, qayta urining.
    pause
    exit /b 1
)

REM 3. O'rnatish (Python, kutubxonalar, Ish stolidagi ikonka)
call "%PAPKA%\ornatish.bat"
endlocal
