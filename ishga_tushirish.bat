@echo off
REM Audio Tarjimon - Windows uchun ishga tushirgich.
REM Birinchi marta kerakli kutubxonalarni o'zi o'rnatadi, keyingi safar darhol ochiladi.
title Audio Tarjimon
cd /d "%~dp0"

REM 1. Python'ni topamiz (3.12 afzal)
set "PY="
py -3.12 --version >nul 2>nul && set "PY=py -3.12"
if not defined PY py -3 --version >nul 2>nul && set "PY=py -3"
if not defined PY python --version >nul 2>nul && set "PY=python"
if not defined PY (
    echo Python topilmadi. python.org dan Python 3.12 ni o'rnating.
    echo O'rnatishda "Add Python to PATH" belgisini qo'ying.
    pause
    exit /b 1
)

REM 2. Birinchi ishga tushirish: alohida muhit (.venv) va kutubxonalar
if not exist ".venv\tayyor" (
    echo Birinchi ishga tushirish: kutubxonalar o'rnatilmoqda, bir necha daqiqa kuting...
    if exist ".venv" rmdir /s /q ".venv"
    %PY% -m venv .venv
    if errorlevel 1 (
        echo Muhit yaratilmadi.
        pause
        exit /b 1
    )
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Kutubxonalarni o'rnatishda xato.
        pause
        exit /b 1
    )
    copy /y requirements.txt ".venv\tayyor" >nul
)

REM 2b. Yangilanishdan keyin yangi kutubxona qo'shilgan bo'lsa - o'rnatamiz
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
