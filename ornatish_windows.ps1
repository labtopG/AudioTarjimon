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

# 1. 64-bitli Python 3.10 - 3.14 (tkinter bilan). Yangirog'i (3.15) yoki 32-bitlisi yaramaydi: onnxruntime
#    va av kutubxonalarining tayyor fayllari yo'q, pip ularni manba kodidan yig'olmay xato beradi.
if (-not [Environment]::Is64BitOperatingSystem) {
    Yoz "Bu kompyuterda 32-bitli Windows o'rnatilgan. Audio Tarjimon faqat 64-bitli Windows 10/11 da ishlaydi." "Red"
    exit 1
}
$Tekshiruv = "import sys, struct, sysconfig, tkinter, venv; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 14) and struct.calcsize('P') == 8 and not sysconfig.get_config_var('Py_GIL_DISABLED') else 1)"

function Python-Yaraydimi($exe, $qolgan) {
    try {
        & $exe @qolgan -c $Tekshiruv 2>$null | Out-Null
        return ($LASTEXITCODE -eq 0)
    } catch { return $false }
}

function Python-Top {
    $nomzodlar = @()
    foreach ($v in @("312", "313", "311", "310", "314")) {
        foreach ($joy in @("$env:LOCALAPPDATA\Programs\Python\Python$v\python.exe", "$env:ProgramFiles\Python$v\python.exe")) {
            if (Test-Path $joy) { $nomzodlar += , @($joy) }
        }
    }
    $nomzodlar += @(@("py", "-3.12"), @("py", "-3.13"), @("py", "-3.11"), @("py", "-3.10"), @("py", "-3.14"), @("py", "-3"))
    $nomzodlar += , @("python")
    foreach ($n in $nomzodlar) {
        $exe = $n[0]
        $qolgan = @()
        if ($n.Count -gt 1) { $qolgan = @($n[1..($n.Count - 1)]) }
        if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
        if (Python-Yaraydimi $exe $qolgan) { return , $n }
    }
    return $null
}

$python = Python-Top
if (-not $python) {
    Yoz "Mos Python topilmadi (64-bitli 3.10 - 3.14 kerak)." "Yellow"
    $javob = Read-Host "64-bitli Python 3.12 hozir o'rnatilsinmi? Boshqa Python bo'lsa, unga tegilmaydi. [H/y]"
    if ($javob -match "^[yYnN]") {
        Yoz "python.org dan 64-bitli Python 3.12 ni o'rnating, keyin qayta urining."
        exit 1
    }
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        winget install --id Python.Python.3.12 -e --source winget --architecture x64 --accept-source-agreements --accept-package-agreements
        $python = Python-Top
    }
    if (-not $python) {
        Yoz "Python python.org dan yuklanmoqda (~26 MB)..." "Yellow"
        $ornatuvchi = Join-Path $env:TEMP "python-3.12.10-amd64.exe"
        try {
            [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
            $ProgressPreference = "SilentlyContinue"
            Invoke-WebRequest "https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe" -OutFile $ornatuvchi -UseBasicParsing
            $imzo = Get-AuthenticodeSignature $ornatuvchi
            if ($imzo.Status -ne "Valid" -or $imzo.SignerCertificate.Subject -notmatch "Python Software Foundation") {
                throw "faylning raqamli imzosi to'g'ri emas"
            }
            Start-Process $ornatuvchi -ArgumentList "/passive", "InstallAllUsers=0", "Include_test=0" -Wait
        } catch { Yoz "Python yuklanmadi: $_" "Red" }
        Remove-Item $ornatuvchi -ErrorAction SilentlyContinue
        $python = Python-Top
    }
    if (-not $python) {
        Yoz "Python o'rnatilmadi. https://www.python.org/downloads/windows/ dan 64-bitli Python 3.12 ni" "Red"
        Yoz "(Windows installer 64-bit) o'rnating va bu faylni qayta ishga tushiring." "Red"
        exit 1
    }
}
$pyExe = $python[0]
$pyArgs = @()
if ($python.Count -gt 1) { $pyArgs = @($python[1..($python.Count - 1)]) }
Yoz ("Python: " + (& $pyExe @pyArgs --version) + " (64-bit)") "Green"

# 2. Alohida muhit (.venv) va kutubxonalar
$venvPy = Join-Path $Papka ".venv\Scripts\python.exe"
$belgi = Join-Path $Papka ".venv\tayyor"
$talablar = Join-Path $Papka "requirements.txt"
if ((Test-Path $venvPy) -and -not (Python-Yaraydimi $venvPy @())) {
    Yoz "Oldingi urinishda mos bo'lmagan Python ishlatilgan, muhit yangidan yaratiladi." "Yellow"
    Remove-Item (Join-Path $Papka ".venv") -Recurse -Force
}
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
    # Bu kutubxonalar faqat tayyor fayldan o'rnatiladi (manba kodidan yig'ish oddiy kompyuterda ishlamaydi)
    & $venvPy -m pip install -q --only-binary "av,ctranslate2,onnxruntime,tokenizers,sentencepiece,numpy,piper-tts" -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Yoz "Kutubxonalarni o'rnatishda xato. Internetni tekshirib, qayta urining." "Red"
        Yoz ("Yordam so'rasangiz, shu qatorni ham yuboring: " + (& $venvPy -c "import sys, platform; print(sys.version, platform.platform())")) "Yellow"
        exit 1
    }
    Copy-Item $talablar $belgi -Force
}
Yoz "Kutubxonalar tayyor" "Green"

# 3. Ish stoli va Pusk menyusida yorliq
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

# 4. Microsoft Visual C++ (msvcp140.dll, msvcp140_1.dll). onnxruntime va ctranslate2 usiz ochilmaydi, yangi
#    o'rnatilgan Windows'da esa u bo'lmasligi mumkin. Haqiqatan kerakligini kutubxonani ochib ko'rib bilamiz.
$Ochilish = Join-Path $Papka "dev\kutubxona_sinovi.py"
function Kutubxona-Xatosi {
    $chiqish = (& $venvPy $Ochilish | Out-String).Trim()
    if ($LASTEXITCODE -eq 0) { return "" }
    if ($chiqish) { return $chiqish }
    return "noma'lum xato, kod $LASTEXITCODE"
}
$xato = Kutubxona-Xatosi
if ($xato) {
    Yoz "Microsoft Visual C++ yetishmayapti, Microsoft saytidan yuklanmoqda (~25 MB)..." "Yellow"
    Yoz "Windows ruxsat so'rasa, 'Ha' ('Da' / 'Yes') ni bosing." "Yellow"
    $vc = Join-Path $env:TEMP "vc_redist.x64.exe"
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $ProgressPreference = "SilentlyContinue"
        Invoke-WebRequest "https://aka.ms/vc14/vc_redist.x64.exe" -OutFile $vc -UseBasicParsing
        $imzo = Get-AuthenticodeSignature $vc
        if ($imzo.Status -ne "Valid" -or $imzo.SignerCertificate.Subject -notmatch "O=Microsoft Corporation") {
            throw "faylning raqamli imzosi to'g'ri emas"
        }
        $jarayon = Start-Process $vc -ArgumentList "/install", "/passive", "/norestart" -Wait -PassThru
        if ($jarayon.ExitCode -eq 3010) { Yoz "Kompyuterni bir marta o'chirib yoqing." "Yellow" }
    } catch { Yoz "Visual C++ o'rnatilmadi: $_" "Red" }
    Remove-Item $vc -ErrorAction SilentlyContinue
    $xato = Kutubxona-Xatosi
}
if ($xato) {
    Yoz "Ilova hali ochilmaydi:" "Red"
    Yoz "   $xato" "Red"
    Yoz "Shu faylni oching va o'rnating: https://aka.ms/vc14/vc_redist.x64.exe" "Yellow"
    Yoz "Keyin kompyuterni o'chirib yoqing va bu o'rnatuvchini qayta ishga tushiring." "Yellow"
} else {
    Yoz "Kutubxonalar ochilishi tekshirildi" "Green"
}

# 5. Deno (YouTube'dan yuklash uchun). O'rnatilmasa ham ilova ishlaydi, shuning uchun xatosi o'rnatishni to'xtatmaydi.
#    Deno'ning o'z skripti eski Windows 10 dagi curl bilan ishlamaydi, shu sababli faylni o'zimiz yuklaymiz.
$denoPapka = Join-Path $env:USERPROFILE ".deno\bin"
$denoExe = Join-Path $denoPapka "deno.exe"
if ((Get-Command deno -ErrorAction SilentlyContinue) -or (Test-Path $denoExe)) {
    Yoz "Deno bor" "Green"
} else {
    Yoz "Deno yuklanmoqda (YouTube uchun kerak, ~45 MB)..." "Yellow"
    $zip = Join-Path $env:TEMP "deno.zip"
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $ProgressPreference = "SilentlyContinue"
        New-Item -ItemType Directory -Force $denoPapka | Out-Null
        Invoke-WebRequest "https://github.com/denoland/deno/releases/latest/download/deno-x86_64-pc-windows-msvc.zip" -OutFile $zip -UseBasicParsing
        Expand-Archive $zip -DestinationPath $denoPapka -Force
        & $denoExe --version | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "deno ishga tushmadi" }
        Yoz "Deno o'rnatildi" "Green"
    } catch {
        Yoz "Deno o'rnatilmadi: $_" "Yellow"
        Remove-Item $denoExe -Force -ErrorAction SilentlyContinue
        Yoz "Ilova ishlaydi, faqat YouTube'dan yuklash ishlamasligi mumkin. Keyinroq bu faylni qayta ishga tushiring." "Yellow"
    }
    Remove-Item $zip -ErrorAction SilentlyContinue
}

Yoz ""
if ($xato) { Yoz "O'rnatish tugamadi: yuqoridagi qizil yozuvga qarang." "Red"; exit 1 }
Yoz "Tayyor! Ish stolidagi ""Audio Tarjimon"" ikonkasini bosing." "Cyan"
