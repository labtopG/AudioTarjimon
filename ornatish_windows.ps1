# Audio Tarjimon - Windows o'rnatuvchi. To'g'ridan-to'g'ri emas, ornatish.bat orqali ishga tushiring.
#   ornatish.bat          - o'rnatish (bir marta): Ish stoli va Pusk menyusida yorliq paydo bo'ladi
#   ornatish.bat olib     - yorliqlarni olib tashlash (dastur papkasi va kutubxona joyida qoladi)
param([string]$Buyruq = "")

$ErrorActionPreference = "Stop"
$Papka = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Papka
$IshStoli = [Environment]::GetFolderPath("Desktop")
$Pusk = [Environment]::GetFolderPath("Programs")
$Yorliq = "Audio Tarjimon.lnk"

function Yoz($matn, $rang = "Gray") { Write-Host $matn -ForegroundColor $rang }

if ($Buyruq -eq "olib") {
    foreach ($joy in @($IshStoli, $Pusk)) { Remove-Item (Join-Path $joy $Yorliq) -ErrorAction SilentlyContinue }
    Yoz "Yorliqlar olib tashlandi. Dasturni butunlay o'chirish uchun papkani o'chiring:" "Green"
    Yoz "   $Papka"
    Yoz "   Kutubxona va sozlamalar (videolaringiz): $env:APPDATA\AudioTarjimon"
    exit 0
}

Yoz "======================================="  "Cyan"
Yoz "   Audio Tarjimon - o'rnatish"            "Cyan"
Yoz "======================================="  "Cyan"

# 1. Python 3.10+ (tkinter bilan) ni topamiz
function Python-Top {
    $nomzodlar = @(@("py", "-3.12"), @("py", "-3.13"), @("py", "-3.11"), @("py", "-3.10"), @("py", "-3"), @("python"))
    foreach ($n in $nomzodlar) {
        $exe = $n[0]
        $qolgan = @()
        if ($n.Count -gt 1) { $qolgan = @($n[1..($n.Count - 1)]) }
        if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
        try {
            & $exe @qolgan -c "import sys, tkinter, venv; sys.exit(sys.version_info < (3, 10))" 2>$null | Out-Null
            if ($LASTEXITCODE -eq 0) { return , $n }
        } catch { }
    }
    return $null
}

$python = Python-Top
if (-not $python) {
    Yoz "Python 3.10 yoki yangirog'i topilmadi." "Yellow"
    $javob = Read-Host "Python 3.12 hozir o'rnatilsinmi (winget orqali)? [H/y]"
    if ($javob -notmatch "^[yYnN]") {
        winget install --id Python.Python.3.12 -e --accept-source-agreements --accept-package-agreements
        Yoz "Python o'rnatildi. Endi ornatish.bat ni QAYTA ishga tushiring." "Green"
    } else {
        Yoz "python.org dan Python 3.12 ni o'rnating (""Add Python to PATH"" belgisini qo'ying), keyin qayta urining."
    }
    exit 1
}
$pyExe = $python[0]
$pyArgs = @()
if ($python.Count -gt 1) { $pyArgs = @($python[1..($python.Count - 1)]) }
Yoz ("Python: " + (& $pyExe @pyArgs --version)) "Green"

# 2. Alohida muhit (.venv) va kutubxonalar
$venvPy = Join-Path $Papka ".venv\Scripts\python.exe"
$belgi = Join-Path $Papka ".venv\tayyor"
$talablar = Join-Path $Papka "requirements.txt"
$kerak = -not (Test-Path $venvPy)
if (-not $kerak) {
    $kerak = -not (Test-Path $belgi)
    if (-not $kerak) { $kerak = (Get-FileHash $belgi).Hash -ne (Get-FileHash $talablar).Hash }
}
if ($kerak) {
    Yoz "Kutubxonalar o'rnatilmoqda (birinchi marta bir necha daqiqa, internet kerak)..." "Yellow"
    if (-not (Test-Path $venvPy)) {
        if (Test-Path ".venv") { Remove-Item ".venv" -Recurse -Force }
        & $pyExe @pyArgs -m venv .venv
        if ($LASTEXITCODE -ne 0) { Yoz "Muhit yaratilmadi." "Red"; exit 1 }
        & $venvPy -m pip install -q --upgrade pip
    }
    & $venvPy -m pip install -q -r requirements.txt
    if ($LASTEXITCODE -ne 0) { Yoz "Kutubxonalarni o'rnatishda xato (internetni tekshiring)." "Red"; exit 1 }
    Copy-Item $talablar $belgi -Force
}
Yoz "Kutubxonalar tayyor" "Green"

# 3. Deno (YouTube'dan yuklash uchun)
$denoBor = (Get-Command deno -ErrorAction SilentlyContinue) -or (Test-Path "$env:USERPROFILE\.deno\bin\deno.exe")
if ($denoBor) {
    Yoz "Deno bor" "Green"
} else {
    $javob = Read-Host "Deno topilmadi (YouTube'dan yuklash uchun kerak). Hozir o'rnatilsinmi? [H/y]"
    if ($javob -notmatch "^[yYnN]") {
        if (Get-Command winget -ErrorAction SilentlyContinue) {
            winget install --id DenoLand.Deno -e --accept-source-agreements --accept-package-agreements
        } else {
            Invoke-RestMethod https://deno.land/install.ps1 | Invoke-Expression
        }
    } else {
        Yoz "Keyinroq: winget install DenoLand.Deno"
    }
}

# 4. Ish stoli va Pusk menyusida yorliq
$pythonw = Join-Path $Papka ".venv\Scripts\pythonw.exe"
$shell = New-Object -ComObject WScript.Shell
foreach ($joy in @($IshStoli, $Pusk)) {
    $l = $shell.CreateShortcut((Join-Path $joy $Yorliq))
    $l.TargetPath = $pythonw
    $l.Arguments = '"' + (Join-Path $Papka "boshlash.pyw") + '"'
    $l.WorkingDirectory = $Papka
    $l.IconLocation = (Join-Path $Papka "rasmlar\logo.ico") + ",0"
    $l.Description = "Inglizcha video darslar va PDF kitoblarni o'zbek va rus tiliga tarjima qiladi"
    $l.Save()
}
Yoz "Ish stoli va Pusk menyusiga yorliq qo'shildi" "Green"
Yoz ""
Yoz "Tayyor! Ish stolidagi ""Audio Tarjimon"" ikonkasini bosing." "Cyan"
