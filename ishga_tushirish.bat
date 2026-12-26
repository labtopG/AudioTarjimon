@echo off
REM Audio Tarjimon - Windows uchun ishga tushirgich.
REM Birinchi marta kerakli kutubxonalarni o'zi o'rnatadi, keyingi safar darhol ochiladi.
title Audio Tarjimon
cd /d "%~dp0"

REM 1. Birinchi ishga tushirish: Python va kutubxonalarni o'rnatuvchi tayyorlaydi (mos Python'ni o'zi tanlaydi)
if not exist ".venv\tayyor" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0ornatish_windows.ps1"
    if errorlevel 1 (
        pause
        exit /b 1
    )
)

REM 2. Yangilanishdan keyin yangi kutubxona qo'shilgan bo'lsa - o'rnatamiz
fc /b requirements.txt ".venv\tayyor" >nul 2>nul
if errorlevel 1 (
    echo Yangi kutubxonalar o'rnatilmoqda...
    ".venv\Scripts\python.exe" -m pip install -q -r requirements.txt && copy /y requirements.txt ".venv\tayyor" >nul
)

REM 3. YouTube tez-tez o'zgaradi: yuklovchini jimgina yangilaymiz
".venv\Scripts\python.exe" -m pip install -q -U "yt-dlp[default]" --retries 0 --timeout 5 >nul 2>nul

REM 4. Deno (YouTube'dan yuklash uchun kerak)
set "PATH=%USERPROFILE%\.deno\bin;%PATH%"
where deno >nul 2>nul
if errorlevel 1 (
    echo Diqqat: Deno topilmadi, YouTube'dan yuklash ishlamasligi mumkin.
    echo O'rnatish: winget install DenoLand.Deno
    timeout /t 5 >nul
)

REM Oyna ochiladi; bu qora oyna kichraytirilgan holda qoladi (xato bo'lsa, shu yerda ko'rinadi)
start "Audio Tarjimon (jurnal)" /min ".venv\Scripts\python.exe" ilova.py
