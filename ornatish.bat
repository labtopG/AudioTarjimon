@echo off
REM Audio Tarjimon - Windows uchun bir martalik o'rnatish.
REM Ikki marta bosing. Olib tashlash: ornatish.bat olib
title Audio Tarjimon - o'rnatish
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0ornatish_windows.ps1" %1
echo.
pause
