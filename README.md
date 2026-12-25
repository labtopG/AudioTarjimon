# Audio Tarjimon

<img src="rasmlar/logo_64.png" align="right" width="64">

Inglizcha video darslar va PDF kitoblarni **o'zbekcha**, **ruscha** yoki **turkcha** o'qish, eshitish va ko'rish
uchun dastur. Windows va Linux'da ishlaydi.

![Audio Tarjimon](docs/ekran_yorug.png)

## Nima qila oladi

- **YouTube darslar** — darsni ilovaning o'zida qidirasiz yoki havolasini qo'yasiz. Video brauzerda
  (Firefox bo'lsa — Firefox'da) YouTube'ning rasmiy pleyerida o'ynaydi, asl ovoz o'chiriladi,
  o'rniga **tarjima ovozi** eshitiladi va pastda **subtitr** chiqadi. Ovoz video bilan birga yuradi:
  pauza, oldinga/orqaga o'tkazish, tezlik — hammasi mos keladi
- **Internetsiz ko'rish** — darsni bir marta yuklab olsangiz, u tasviri va tarjima ovozi bilan
  kompyuteringizda saqlanadi. Chapdagi **"Internetsiz"** tugmasi bunday videolarni ko'rsatadi
- **Kompyuterdagi video** — istalgan video faylni (MP4, MKV, AVI, WMV...) tanlaysiz, dastur uni
  tarjima va **dublyaj** qiladi: tasvir saqlanadi, nutq tarjima ovozi bilan almashtiriladi
- **PDF kitob** — sahifama-sahifa o'qiysiz: chapda asl matn, o'ngda tarjima. Sahifani eshitish ham mumkin
- **Kutubxona** — hamma darslar va kitoblar saqlanadi, "Oldingi / Keyingi" bilan o'tasiz
- **Aqlli tarjima** — "Rust", "Linux", "C++" kabi nomlar tarjima qilinmaydi va to'g'ri talaffuz qilinadi,
  raqamlar so'z bilan aytiladi (1400 → "bir ming to'rt yuz"), gʻ/oʻ harflari to'g'ri o'qiladi,
  ikki tilli videolarda ham hamma gaplar tarjima qilinadi
- **Hamma uchun tushunarli** — tarjimadagi kitobiy so'zlar soddalashtiriladi, murakkab atamalar
  belgilanadi va sichqoncha ustiga borganda oddiy tilda tushuntiriladi
- **Oflayn tarjimon** — Google bloklasa yoki internet bo'lmasa, tarjima kompyuterning o'zida davom
  etadi (Meta NLLB-200 modeli, bir marta ~600 MB yuklanadi). Xohlasangiz, "Doim oflayn" rejimi
- **Arab tili** — ikki tomonga: arabcha videolar va PDF kitoblar o'zbek, rus, turk tiliga,
  inglizchalari esa arabchaga tarjima va dublyaj qilinadi
  (arabcha nutq uchun kattaroq, aniqroq model o'zi yuklanadi; arabcha matn o'ngdan chapga ko'rsatiladi)
- **To'g'ri o'zbek imlosi** — har bir tarjima oʻ/gʻ, tutuq belgisi, «qo'shtirnoq», tinish belgilari va
  g'aliz iboralar bo'yicha tahrir qilinadi
- **Sun'iy intellekt — adabiy tarjima** (ixtiyoriy) — Claude matnni haqiqiy o'zbek kitoblaridagidek
  ravon tilda tarjima qiladi. Anthropic API kaliti kerak (pullik, console.anthropic.com)
- **Veb-sayt** — istalgan ochiq sahifani (hujjat, darslik) rasmlari va kodi bilan tanlangan tilda o'qish
- **Tez tarjima** — Google Tarjimon'ga o'xshash oyna: so'z yoki matnni 5 til orasida tezda tarjima qilish
- **Ilova 4 tilda** — interfeys tanlangan tarjima tiliga o'tadi
- **Yorug' va qorong'i mavzu**, **yangilanishni bir tugma bilan o'rnatish**

![Qorong'i mavzu](docs/ekran_qorongi.png)

---

## Yuklab olish (foydalanuvchilar uchun)

**Sahifa: https://labtopg.github.io/AudioTarjimon/** — tizimingizga mos tugmani bosing.

- **Windows:** [AudioTarjimon-Windows.bat](https://github.com/labtopG/AudioTarjimon/releases/download/ornatuvchi/AudioTarjimon-Windows.bat)
  ni yuklab, ikki marta bosing ("Windows protected your PC" chiqsa: More info → Run anyway).
- **Linux:** terminalda bitta qator:
  ```bash
  bash <(curl -fsSL https://github.com/labtopG/AudioTarjimon/releases/download/ornatuvchi/AudioTarjimon-Linux.sh)
  ```

O'rnatuvchi git va Python'ni tekshiradi, ilovaning eng yangi versiyasini yuklab oladi va Ish stoliga
ikonka qo'yadi. Sahifani va o'rnatuvchilarni GitHub'ga chiqarish (bir marta): `bash dev/ornatuvchini_chiqar.sh`.

## O'rnatish (bir marta)

O'rnatgandan keyin ilova **Ish stolida** va **Ilovalar menyusida** (Windows'da — **Pusk** menyusida)
logo bilan chiqadi — ustiga bosib ochasiz, terminal kerak emas.

### Linux (Ubuntu)

```bash
sudo apt install python3 python3-tk python3-venv git    # agar yo'q bo'lsa
./ornatish.sh
```

O'rnatuvchi kutubxonalarni o'rnatadi, Deno'ni (YouTube uchun) taklif qiladi va yorliqlarni yaratadi.
Ish stolidagi ikonka birinchi marta ochilmasa: o'ng tugma → **Allow Launching**.

### Windows

1. **Python 3.12** — python.org dan (o'rnatishda **"Add Python to PATH"** belgisini qo'ying).
   O'rnatuvchi Python topmasa, uni o'zi `winget` orqali o'rnatishni taklif qiladi
2. **`ornatish.bat`** ni ikki marta bosing

### Olib tashlash

`./ornatish.sh --olib-tashlash` (Linux) yoki `ornatish.bat olib` (Windows) — yorliqlarni olib tashlaydi.
Dasturni butunlay o'chirish uchun papkani o'chiring.

### Qanday ochiladi

Ikonka `boshlash.pyw` ni ishga tushiradi: yangilanishdan keyin yangi kutubxonalar kerak bo'lsa
o'rnatadi, kuniga bir marta YouTube yuklovchisini yangilaydi (shu paytda kichik "kuting" oynasi
chiqadi), keyin ilovani ochadi. Birinchi darsda nutqni tanish modeli (~140 MB) bir marta yuklanadi.

Terminaldan ochish ham mumkin: `./ishga_tushirish.sh` / `ishga_tushirish.bat`, yoki PyCharm'da
`pip install -r requirements.txt` va `ilova.py`.

---

## Qanday foydalanish

| Nima qilmoqchisiz | Qanday |
|---|---|
| YouTube darsini ko'rish | **Yangi YouTube dars** → qidiring yoki havola qo'ying → **Boshlash** → brauzerda katta tugmani bosing |
| Internetsiz ko'rish uchun saqlash | Darsni oching → **Internetsiz ko'rish uchun yuklash** |
| Saqlangan videolar | Chapda **Internetsiz** → videoni tanlab **Ko'rish** |
| Kompyuterdagi videoni dublyaj qilish | **Video fayl** → faylni tanlang → **Ha** |
| PDF kitob o'qish | **PDF kitob** → faylni tanlang. Varaqlash: tugmalar yoki **PageUp / PageDown** |
| Dars topish | Chap paneldagi **qidiruv maydoniga** nomidan bir qismini yozing |
| Murakkab so'z ma'nosi | Matnda ko'k chiziqli so'z ustiga sichqonchani olib boring (**Atamalar izohi** kaliti yoqilgan bo'lsin) |
| Matnni kattalashtirish | **A− / A+** tugmalari, **Ctrl +** / **Ctrl −** (**Ctrl 0** — asl o'lcham), yoki **Ctrl + g'ildirak** |
| Sahifa rangi | A+ yonidagi doirachalar: Sariq (qog'oz), Oq, Kulrang, Tun |
| Boshqa tilda | Yuqorida **O'zbekcha / Русский / Türkçe** ni tanlang — tarjima ham, ilovaning o'zi ham shu tilga o'tadi |
| Tarjimani yangilash (lug'atdan keyin) | Darsni oching → **Qayta tarjima** |
| Mavzu | Yuqori o'ng burchakdagi oy / quyosh tugmasi |
| Yangi versiya | **Yangilash** tugmasi (yangi versiya bo'lsa, u ko'k rangga kiradi) |

Ba'zi video egalari videosini boshqa saytlarda ko'rsatishni taqiqlagan — ilova buni o'zi biladi
va bunday videoni yuklab, dublyaj qilib beradi.

---

## GitHub'ga joylash va yangilash

Dastur papkasi — **git repozitoriy** (barcha o'zgarishlar tarixi bilan). GitHub'ga bir marta joylang:

```bash
# 1. GitHub CLI bilan (eng oson):
sudo apt install gh          # Windows: winget install GitHub.cli
gh auth login                # brauzer orqali kirasiz
gh repo create AudioTarjimon --private --source=. --push

# 2. Yoki qo'lda: github.com da bo'sh "AudioTarjimon" repozitoriy yarating, keyin:
git remote add origin https://github.com/<login>/AudioTarjimon.git
git push -u origin main --tags
```

Boshqa kompyuterga o'rnatish: `git clone https://github.com/<login>/AudioTarjimon.git`

**Yangilash qanday ishlaydi:** yangi kodni GitHub'ga `git push` qilasiz. Ilova ochilganda buni o'zi
tekshiradi va **Yangilash** tugmasi ko'k bo'lib "Yangi versiya: v1.1.0" deb chiqadi. Bossangiz —
o'zgarishlar ro'yxati ko'rsatiladi, rozi bo'lsangiz yangi kod olinadi, yangi kutubxonalar o'rnatiladi
va ilova qayta ochiladi. Kutubxonangiz va sozlamalaringiz (`malumotlar/`) o'zgarmaydi.

Yangi versiya chiqarish (dasturchi uchun): `umumiy.py` da `VERSIYA` ni oshiring,
`CHANGELOG.md` ga yozing, keyin:

```bash
git commit -am "v1.1.0: nima o'zgardi"
git tag v1.1.0
git push && git push --tags
```

---

## Ma'lumotlar qayerda

Kutubxona (videolar, tarjimalar, kitoblar) va sozlamalar **dastur papkasidan tashqarida**, doimiy joyda
saqlanadi — ilovani boshqa papkaga ochsangiz, qayta o'rnatsangiz yoki yangilasangiz ham yo'qolmaydi:

- **Linux:** `~/.local/share/AudioTarjimon/`
- **Windows:** `%APPDATA%\AudioTarjimon\`

```
AudioTarjimon/
├── kutubxona/
│   ├── kutubxona.json          ← ro'yxat, sozlamalar (til, mavzu, shrift)
│   ├── v_<video-ID>/           ← YouTube dars: tarjima, ovoz, (yuklangan bo'lsa) dublyaj video
│   ├── f_<fayl-izi>/           ← kompyuterdagi video
│   └── p_<kitob-izi>/          ← PDF kitob
├── lugat.json                  ← nomlar lug'ati (o'zingiz to'ldirasiz)
├── ilova.log                   ← xatolar jurnali
└── modellar/                   ← oflayn ovoz modellari
```

**Oldingi versiyalardan o'tish:** v1.4.0 gacha kutubxona dastur papkasining `malumotlar/` ichida edi.
Ilova ochilganda uy papkangizdan shunday eski kutubxonalarni o'zi topadi va darslarni **"Hammasi"**
ro'yxatiga qo'shadi (pastda "Oldingi versiyadan N ta dars qo'shildi" chiqadi). Videolar qattiq havola
bilan ko'chiriladi — diskda qo'shimcha joy olmaydi. Eski papkalarni keyin xohlasangiz o'chirishingiz mumkin.

---

## Nomlar lug'ati

`malumotlar/lugat.json` — tarjima qilinmasligi va to'g'ri aytilishi kerak bo'lgan so'zlar:

```json
"Kotlin": {"uz": "Kotlin", "ru": "Котлин", "tr": "Kotlin"},
"Andrej Karpathy": {"uz": "Andrey Karpati", "ru": "Андрей Карпаты", "tr": "Andrey Karpati"}
```

`uz` / `ru` / `tr` — ovozda qanday aytilishi (ekrandagi matnda asl yozuv qoladi). So'z faqat birinchi harfi
katta bo'lsa tutiladi: "Rust" (dasturlash tili) — ha, "rust" (zang) — yo'q.

---

## Dastur tuzilishi

| Fayl | Vazifasi |
|------|----------|
| `ilova.py` | Oyna (Tkinter + sv-ttk): kutubxona, video, PDF, internetsiz sahifalar |
| `boshqaruvchi.py` | Ilova mantig'i: xizmatlarni kutubxona bilan bog'laydi |
| `kutubxona.py` | Ro'yxatni JSON faylda saqlash, oldingi/keyingi |
| `video_xizmati.py` | YouTube: qidirish, yuklash (yt-dlp), nutqni matnga (Whisper) |
| `pleyer.py` | YouTube videosini brauzerda tarjima ovozi bilan sinxron o'ynatish (127.0.0.1 server) |
| `dublyaj_xizmati.py` | Ovozni gaplar vaqtiga moslash va video bilan birlashtirish (PyAV) |
| `tarjima_xizmati.py` | Google Tarjimon: bo'laklash, qayta urinish, aralash tillarni aniqlash |
| `oflayn_tarjima.py` | Oflayn tarjimon: NLLB-200 (CTranslate2 + SentencePiece), yuklab olish |
| `ai_tarjima.py` | Sun'iy intellekt (Claude API) bilan adabiy tarjima, qatorlar sonini tekshirish |
| `matnlar_ar.py` | Interfeysning arabcha matnlari |
| `sayt_xizmati.py` | Veb-sahifadan asosiy matnni ajratish va tarjima bilan o'qish sahifasini yasash |
| `bekor.py` | Fondagi ishni xavfsiz joyda bekor qilish |
| `uz_tahrir.py` | O'zbekcha tarjimani imlo va tinish belgilari bo'yicha tahrir qilish |
| `arab_matn.py` | Arabcha PDF matnini tuzatish va ekranda o'ngdan chapga ko'rsatish |
| `statistika.py` | Ilova egasi uchun: o'rnatuvchi necha marta yuklab olingani |
| `sodda_til.py` | Kitobiy so'zlarni oddiysiga almashtirish (uz/ru/tr) |
| `izohlar.py` | Murakkab atamalar va ularning sodda izohlari (uz/ru/tr) |
| `atamalar.py` | Nomlar lug'ati, talaffuz, raqamlarni so'z bilan yozish, gʻ/oʻ imlosi |
| `ovoz_xizmati.py` | Matnni ovozga (erkak): Microsoft (internet) va Piper (oflayn); uz — Sardor, ru — Dmitry, tr — Ahmet |
| `pdf_xizmati.py` | PDF'dan sahifama-sahifa matn olish |
| `yangilash.py` | Yangi versiyani GitHub'dan git orqali o'rnatish |
| `kochirish.py` | Oldingi versiyalar kutubxonalarini topib, doimiy kutubxonaga qo'shish |
| `umumiy.py` | Versiya, papkalar, jurnal, yordamchi funksiyalar |
| `til.py`, `matnlar.py` | Interfeys tili: `_("...")` funksiyasi va ruscha/turkcha tarjimalar |
| `boshlash.pyw` | Ikonkadan ochilganda: kutubxonalarni tekshirish, "kuting" oynasi, ilovani ochish |
| `ornatish.sh`, `ornatish.bat` + `ornatish_windows.ps1` | Bir martalik o'rnatish va yorliqlar |
| `rasmlar/` | Logo va ikonkalar (`dev/ikonkalar_chiz.py` chizadi) |
| `dev/matnlarni_yig.py` | Koddagi `_("...")` matnlarining tarjimasi borligini tekshiradi |

---

## Muammolar va yechimlar

| Xabar | Yechim |
|-------|--------|
| `YouTube bu internet manzilidan yuklashga vaqtincha ruxsat bermayapti` | VPN'ni o'chiring yoki telefon internetiga ulaning, yoki 1-2 soat kuting. `pip install -U "yt-dlp[default]"` ham yordam beradi |
| Brauzerda "Video unavailable" | Video egasi boshqa saytda ko'rsatishni taqiqlagan → **Internetsiz ko'rish uchun yuklash** |
| "Google javob bermayapti — oflayn tarjimon bilan davom etamiz" | Xato emas: tarjima oflayn davom etadi. Doim shunday bo'lsin desangiz — ⚙ Sozlamalar → "Doim oflayn" |
| `Microsoft (...) ishlamadi` | Ovoz xizmati band. Ruscha va turkcha uchun dastur o'zi Piper ovoziga o'tadi |
| Yangilash: "o'zingiz qilgan o'zgarishlar bor" | Terminalda `git stash`, yangilang, keyin `git stash pop` |
| Yangilash: "git o'rnatilmagan" / "GitHub'ga ulanmagan" | Yuqoridagi "GitHub'ga joylash" bo'limi |
| Boshqa xato | Yuqoridagi ⚙ Sozlamalar → **Xatolar jurnalini ochish** — sababi o'sha yerda yozilgan |
| Kutubxonalar buzildi | Dastur papkasidagi `.venv` ni o'chiring va qayta ishga tushiring |

---

Dasturdan **shaxsiy o'rganish** uchun foydalaning. Videolar, kitoblar va ularning tarjimalarini
mualliflarning ruxsatisiz tarqatmang.

## Interfeysga yangi matn qo'shish

Oynaga yangi yozuv qo'shsangiz, uni `_()` ichiga yozing: `ttk.Label(text=_("Yangi yozuv"))`.
Keyin `matnlar.py` ga ruscha va turkcha tarjimasini qo'shing va tekshiring:

```bash
python dev/matnlarni_yig.py      # "tarjimasi yo'q: 0" chiqishi kerak
```

## Litsenziyalar

Oflayn tarjimon modeli — Meta NLLB-200 (distilled 600M), litsenziyasi **CC-BY-NC-4.0**: faqat
notijorat maqsadda foydalanish mumkin. Shaxsiy o'qish uchun — bemalol.

"Sun'iy intellekt" usulida matn Anthropic (Claude) serverlariga yuboriladi va kalit egasining
hisobidan to'lanadi. Kalit faqat shu kompyuterdagi sozlamalar faylida saqlanadi.

