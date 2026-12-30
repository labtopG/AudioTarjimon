# O'zgarishlar tarixi

## v2.11.3 — 2026-12-30

- **Eski dasturlash darslari yangilanadi**: ochganingizda ilova yangi qoidalar bilan qayta tarjima qilishni o'zi
  taklif qiladi (brauzerda ochiladigan YouTube darslarida va Internetsiz ro'yxatida ham)
- Qayta tarjima yarmida to'xtasa, eski tarjima yo'qolmaydi

## v2.11.2 — 2026-12-30

- C++ darslari: noto'g'ri eshitilgan so'zlar tuzatiladi ("STV" — `std`, "C out" — `cout`, "end L" — `endl`)
- "logical and", "bitwise or", "AND" o'z holida qoladi; "8-bit", "each bit" — "bit", "a bit" — "biroz"
- Yangi atamalar: byte, header, stack, heap, constructor, return type va boshqalar

## v2.11.1 — 2026-12-30

- **Kod so'zlari o'z holida qoladi va to'g'ri aytiladi**: if, else, bool, true, false, int, string, cout...
  Oddiy gapdagi "if" esa "agar" deb tarjima bo'laveradi. Video, PDF va saytlarda, hamma tilda
- Butunlay koddan iborat qatorlar tarjima qilinmaydi; "x == 5" — "iks teng besh" deb o'qiladi

## v2.11.0 — 2026-12-30

- **Inglizcha qolgan so'zlar avtomatik to'g'ri o'qiladi** (117 ming so'zlik CMUdict lug'ati). So'zlarni qo'lda
  kiritish shart emas
- **Dasturlash atamalari so'zma-so'z tarjima qilinmaydi**: "loop" — "sikl" ("halqa" emas), "string" — "satr"
- Uzun darsda Google band bo'lsa, sifati pastroq oflayn tarjimonga o'tishdan oldin kutadi
- Sun'iy intellekt tarjimasiga dasturlash darslari uchun aniqroq ko'rsatma berildi

## v2.10.0 — 2026-12-30

- **Ko'rilayotgan videoga xalaqit bermaydi.** Yangi video tayyor bo'lganda o'zi ochilmaydi, pastda "✓ Tayyor" va
  "Ko'rish" tugmasi chiqadi. Har video VLC ning alohida oynasida ochiladi, oldingisi yopilmaydi
- **Navbat**: bir video tayyorlanayotganda keyingilarini qo'shib qo'yish mumkin, ular ketma-ket bajariladi

## v2.9.1 — 2026-12-29

- **Ovoz `x`, `y`, `z`, `i`, `n` kabi harflarni to'g'ri aytadi**: "xi", "yi" emas, "iks", "igrek", "zet", "ay", "en"
- Inglizcha qolgan kod so'zlari (`while`, `true`, `JSON`, `URL`, `Wi-Fi`...) aytilishi bo'yicha o'qiladi

## v2.9.0 — 2026-12-29

- **Juda uzun videolar (o'nlab soat) ilovani yopib qo'ymaydi.** Nutq 10 daqiqalik parchalarda tinglanadi, tarjima
  ovozi xotirada emas, diskda turadi. Oldin 1 soat ovoz ~3,3 GB xotira olardi
- **To'xtagan joyidan davom etadi**: tinglash va ovoz yozish bekor qilinsa yoki kompyuter o'chsa, video qayta
  qo'shilganda oldingi natija saqlanib qoladi
- Tinglash foizi ko'rinadi; diskda joy yetmasa, oldindan aytadi

## v2.8.2 — 2026-12-27

- **Rasm joyida qotib turishi tuzatildi.** Gaplar zich kelgan joyda video 15 baravargacha sekinlashar edi, endi
  ko'pi bilan 2 baravar. Eski videoda shu nuqson bo'lsa, ilova uni yangidan yig'ishni taklif qiladi
- Linux: VLC rasmni videokartasiz, X11 oynasida chiqaradi (ajralib qoladigan qora oyna va osilib qolishga qarshi)
- Yangi video ochilganda ilova ochgan oldingi VLC yopiladi, panelda ortiqcha VLC belgilari yig'ilmaydi
- `dev/video_tekshir.py`: tayyor video nega qotishini o'lchaydi

## v2.8.1 — 2026-12-27

- **Videoni oldinga/orqaga o'tkazganda qotish kamaytirildi.** VLC endi tez o'tkazish rejimida ochiladi. Tayanch
  kadrlari juda siyrak videoni ilova bir marta qayta ishlashni taklif qiladi

## v2.8.0 — 2026-12-27

- **Tayyor video VLC da ham ochiladi.** Video tayyor bo'lganda ilova qaysi pleyerda ochishni so'raydi, tanlovni
  eslab qolish mumkin (⚙ Sozlamalar → "Tayyor videoni ochish"). VLC bo'lmasa, o'rnatishga yordam beradi

## v2.7.3 — 2026-12-26

- **Windows: `DLL load failed while importing onnxruntime_pybind11_state` tuzatildi.** O'rnatuvchi kutubxonalarni
  ochib ko'radi, Microsoft Visual C++ yetishmasa, uni Microsoft saytidan o'zi yuklab o'rnatadi
- Ilova shu sababli ochilmasa, nima qilish kerakligini ilova tilida aytadi va yuklash sahifasini ochadi

## v2.7.2 — 2026-12-26

- Windows: Deno'ni o'rnatish eski Windows 10 da ham ishlaydi; xato bersa ham o'rnatish to'xtamaydi va
  Ish stolidagi ikonka undan oldin yaratiladi

## v2.7.1 — 2026-12-26

- **Windows'da o'rnatish tuzatildi** (`Failed to build 'av'`): Python 3.15 va 32-bitli Python uchun kerakli
  kutubxonalar hali yo'q. O'rnatuvchi endi mos Python'ni (64-bit, 3.10–3.14) tanlaydi, bo'lmasa 3.12 ni yoniga
  o'zi o'rnatadi va to'xtamasdan davom etadi. Oldingi urinishdan qolgan muhitni o'zi tozalaydi
- Linux o'rnatuvchisi ham 3.10–3.14 versiyalarni tanlaydi

## v2.7.0 — 2026-12-26

- **Xotirjam ovoz**: tarjima ovozi oddiy tezlikdan 12% sekinroq gapiradi. Sozlamalarda tanlov: Sekin (-22%),
  Xotirjam, Oddiy tezlik. Video, dublyaj, PDF va saytlar ovoziga birdek ta'sir qiladi
- Tarjima uzun bo'lsa ham ovoz umuman tezlashtirilmaydi (oldin 8% gacha), video uni kutadi
- Eski ovozlar ochilganda qayta yasaladi; internet bo'lmasa, oldingisi ishlayveradi

## v2.6.1 — 2026-12-26

- Saytning bosh sahifasida va yon menyusi yo'q sahifalarda ham boblar menyusi chiqadi (saytning umumiy menyusi)
- Gaplar o'rtasidan bo'linib tarjima qilinmaydi: HTML kodidagi qator ko'chirish endi yangi gap deb olinmaydi

## v2.6.0 — 2026-12-26

- **Boblar menyusi**: tarjima qilingan sahifaning chap tomonida saytning o'z boblari (tarjima bilan), qidiruvi bor.
  Menyusi yo'q saytlarda (learncpp kabi) bosh sahifadagi mundarija ishlatiladi
- **Oldingi / Keyingi sahifa** tugmalari tepada ham, pastda ham (bob nomi bilan)
- Qisqa sahifalarda saytning umumiy menyusi matnga qo'shilib ketmaydi
- Oldin ochilgan sahifalar o'zi yangilanadi, matni o'zgarmagan bo'lsa qayta tarjima qilinmaydi

## v2.5.0 — 2026-12-25

- **Veb-saytlarni o'qish**: havola (ardupilot.org, learncpp.com va boshqalar) tanlangan tilda brauzerda ochiladi —
  rasmlar, jadvallar va kod namunalari bilan. Menyu, reklama va izohlar olib tashlanadi
- Dastur kodi, parametr va funksiya nomlari (LOIT_SPEED, std::cout, main()) tarjima qilinmaydi
- Sahifa ichidagi havolalar ham tarjima bilan ochiladi; til, harf kattaligi, fon va asl matnni ko'rsatish
- Sayt sahifani ilovaga bermasa: brauzerda Ctrl+S bilan saqlangan faylni ochish
- Sahifani tarjima ovozi bilan tinglash

## v2.4.1 — 2026-12-24

- **Gap boshidagi harf va so'zlar tushib qolmaydi**: sekin boshlanadigan "s", "h", "sh" endi jimlik deb
  kesilmaydi, gap ichidagi vergul pauzasi gap chegarasi bilan adashtirilmaydi
- Birinchi so'z video ochilgach kamida 0,6 s dan keyin aytiladi (karnay uyg'onib ulgurishi uchun)
- YouTube pleyeri: boshqa joyga o'tkazilsa, ovoz gapning boshidan boshlanadi; video tezligi almashganda
  ovoz uzilmaydi

## v2.4.0 — 2026-12-24

- **Tabiiy tezlikdagi ovoz**: tarjima asl gapdan uzun bo'lsa, ovoz endi tezlashmaydi (oldin 1.3x gacha,
  endi ko'pi bilan 1.08x) — video o'sha joyda sekinlashib, ovozni kutadi. Dublyaj faylida ham, YouTube
  pleyerida ham. Tasvir sifati o'zgarmaydi (faqat kadr vaqtlari suriladi)
- YouTube darslarining ovozi o'zi qayta yasaladi; eski dublyaj ochilganda yangidan yasash taklif qilinadi

## v2.3.0 — 2026-12-24

- **Qotib qolish tuzatildi**: uzun darsning arabcha matni ochilganda ilova bir daqiqagacha qotardi
  (sinovda 66 s -> 1,4 s)
- **Ilova arab tilida**: العربية tanlansa, tugma va yozuvlar ham arabcha (matnlar_ar.py), pleyer sahifasi ham

## v2.2.0 — 2026-12-24

- **Bekor qilish** tugmasi (pastki qatorda, ish ketayotganda ko'rinadi): yuklash, tinglash, tarjima,
  ovoz yozish va video yig'ishni to'xtatadi. Chala fayllar tozalanadi, tayyor bo'lgan tarjima
  bo'laklari saqlanadi va keyin o'sha joydan davom etadi

## v2.1.0 — 2026-12-24

- **Arab tiliga tarjima**: yuqorida to'rtinchi til — العربية. Video matni, dublyaj (ar-SA-HamedNeural,
  zaxira: Piper kareem), PDF, YouTube pleyeri va oflayn tarjimon. Interfeys oldingi tilda qoladi
- Arabcha matn: lotincha so'z aralashgan qatorlar tartibi tuzatildi; oyna yoki harf kattaligi
  o'zgarsa, qatorlar qayta bo'linadi
- O'zbek imlo tahriri xavfsizroq: dastur kodi va buyruqlarga, "asta asta", "10 10" kabi takrorlarga
  tegilmaydi; ma'noni buzishi mumkin bo'lgan ibora almashtirishlari olib tashlandi
- Oyna tor bo'lsa, yuqori paneldagi yozuvlar ustma-ust tushmaydi

## v2.0.0 — 2026-12-24

- **Arab tili**: arabcha videolar va PDF kitoblar o'zbek, rus va turk tiliga tarjima qilinadi.
  Arabcha nutq aniqlansa — kattaroq Whisper modeli (small) o'zi ishlatiladi. PDF'dagi arabcha harflar va
  raqamlar joyiga qo'yiladi, ekranda o'ngdan chapga, ulangan harflar bilan ko'rsatiladi
- **O'zbek imlosi tahriri** (uz_tahrir.py): oʻ/gʻ, tutuq belgisi, «», tinish belgilari, takror so'zlar,
  gap boshidagi katta harf, g'aliz iboralar — har bir o'zbekcha tarjimada
- **Sun'iy intellekt — adabiy tarjima** (ai_tarjima.py): Claude bilan ravon, kitobiy o'zbek tilida
  tarjima. Sozlamalarda API kalit va "Eng sifatli / Tez va arzon". Ishlamasa — o'zi Google'ga qaytadi
- **Tez tarjima** oynasi: 5 til (o'zbek, rus, turk, ingliz, arab), yozish bilan tarjima, ⇄, nusxa olish

## v1.9.1 — 2026-12-22

- "⬇️ N kishi yukladi" pastki qatorga ko'chirildi (yuqorida sig'mayotgan edi). Bosilsa: Windows va Linux
  bo'yicha alohida
- "Faol kompyuterlar" soni olib tashlandi: ochiq repozitoriyni robotlar ham klonlaydi, shuning uchun u
  noto'g'ri edi. Endi faqat aniq son — o'rnatuvchi necha marta yuklab olingani

## v1.9.0 — 2026-12-22

- **Bir tugmali yuklab olish sahifasi** (docs/index.html, GitHub Pages): Windows yoki Linux'ni o'zi aniqlaydi
- **O'rnatuvchilar** (dist/): Windows uchun .bat (ikki marta bosiladi), Linux uchun bitta qator — git va
  Python'ni tekshiradi, ilovani GitHub'dan yuklab o'rnatadi, Ish stoliga ikonka qo'yadi
- **"⬇️ 34 kishi yukladi"**: ilova egasining sarlavhasida o'rnatuvchilar necha marta yuklab olingani
  (GitHub Releases buni muddatsiz sanaydi)
- `dev/ornatuvchini_chiqar.sh` — release va sahifani bir buyruq bilan chiqarish

## v1.8.1 — 2026-12-22

- Foydalanuvchilar statistikasi endi **to'planib boradi**: GitHub faqat 14 kunni saqlasa ham, har kungi
  sonlar egasining kompyuterida (statistika.json) yig'iladi. "👥" belgisini bossangiz: hozir faol,
  eng ko'p bo'lgan son va sanash boshlangandan beri jami ochilishlar

## v1.8.0 — 2026-12-22

- **👥 Foydalanuvchilar soni**: ilova egasining kompyuterida sarlavhada "👥 34 kishi" ko'rinadi —
  oxirgi 14 kunda ilovani ishlatgan alohida kompyuterlar soni (GitHub statistikasidan).
  Foydalanuvchilardan hech qanday ma'lumot yig'ilmaydi; boshqalarda bu belgi ko'rinmaydi

## v1.7.3 — 2026-12-22

- **Ovoz yozish foizi**: "🔊 Ovoz yozilmoqda — 45%". Pastdagi chiziq ham endi aniq foizni ko'rsatadi
  (tarjima bo'laklari, model yuklash, ovoz yozish)
- **Oflayn tarjima "•" chiqarib qo'yardi**: endi ilova birinchi gaplarda modelni tekshiradi, kirish tartibini
  o'zi tanlaydi; model baribir noto'g'ri ishlasa — buzuq tarjimani saqlamaydi, tushunarli xabar beradi
- `python oflayn_tarjima.py` — oflayn tarjimonni tekshirish (fayllar, tokenlar, ikkala tartib)

## v1.7.2 — 2026-12-22

- **Oflayn tarjimonni yuklash tuzatildi**: foiz 0% da qotib qolardi. Endi haqiqiy foiz, MB, tezlik va
  qolgan vaqt ko'rsatiladi; internet uzilsa — to'xtagan joyidan davom etadi (boshidan emas)
- `huggingface_hub` kutubxonasi endi kerak emas

## v1.7.1 — 2026-12-22

- **⚙ Sozlamalar** tugmasi yuqori panelda: tarjima usuli, oflayn tarjimon, qorong'i mavzu,
  yangilanish, xatolar jurnali va ma'lumotlar papkasi — hammasi bitta oynada
- Tarjima usuli endi aniq nomlangan: **"Avtomatik"** (standart) — Google bilan tarjima qiladi, to'xtasa
  o'zi oflaynga o'tib ishni oxirigacha yetkazadi (natija: tayyor dublyaj video); yoki **"Doim oflayn"**
- "Haqida" oynasi soddalashtirildi

## v1.7.0 — 2026-12-22

- **Oflayn tarjimon (NLLB-200)**: Google bloklasa yoki internet bo'lmasa, ilova xato bermasdan
  kompyuterning o'zidagi tarjimonga o'tadi. Model bir marta yuklanadi (~600 MB)
- **Tarjima usuli** sozlamasi ((i) tugmasi): "Google + oflayn zaxira" yoki "Doim oflayn" — Google'siz,
  matn kompyuterdan chiqmaydi
- **Ish yo'qolmaydi**: tarjima yarmida to'xtasa, keyingi safar o'sha joydan davom etadi
- Google band bo'lsa uzoq kutilmaydi (5 soniya, keyin oflayn)

## v1.6.2 — 2026-12-21

- **O'lchov birliklari va pul ovozda to'liq aytiladi**: "16km" → "o'n olti kilometr", "60 km/soat" →
  "soatiga oltmish kilometr", "$16" → "o'n olti dollar", "512GB", "3.5GHz", "25°C", "5 min" va boshqalar;
  ruschada kelishik to'g'ri ("2 километра", "5 километров"), o'zbekcha qo'shimcha saqlanadi ("16 kmda")
- Tuzatildi: "25°C" dagi "C" dasturlash tili deb o'qilardi
- Eski tarjima ovozlari avtomatik yangilanadi

## v1.6.1 — 2026-12-21

- **Tuzatildi: gap boshidagi harflar tushib qolardi.** Ovoz endi gaplar orasidagi jimlikdan kesiladi
  (Microsoft bergan vaqtlar kechikishi kuzatib boriladi), kesilgan joylar yumshoq kiritiladi
- **Shoshilish kamaydi**: eng katta tezlashtirish 1.5x dan 1.3x ga tushirildi
- Eski usulda yasalgan tarjima ovozi "Videoni ko'rish" / "Faqat ovoz" bosilganda avtomatik qayta
  yasaladi (tarjima qaytadan qilinmaydi). Yuklangan dublyaj videolar uchun — "Qayta tarjima"

## v1.6.0 — 2026-12-21

- **Sodda til**: tarjimadagi kitobiy so'zlar oddiysiga almashtiriladi ("ushbu" → "bu",
  "biroq" → "lekin", "amalga oshiriladi" → "qilinadi"); rus va turk tillarida ham
- **Atamalar izohi**: matndagi murakkab so'zlar (kompilyator, yadro, BIOS, IRQ ... 45 ta) belgilanadi,
  sichqoncha ustiga borganda oddiy tilda ma'nosi chiqadi; 3 tilda; "Atamalar izohi" kaliti bilan o'chiriladi
- **Kutubxonada qidiruv**: nomini yozgan sari ro'yxat filtrlanadi (Esc — tozalash)

## v1.5.1 — 2026-12-21

- Eski kutubxonadan o'tishda: boshqa papka ichiga tushib qolgan dars papkalari ham topiladi
- `kutubxona.json` da yozuvi yo'qolgan darslar papkaning o'zidan tiklanadi (video, YouTube, PDF)

## v1.5.0 — 2026-12-21

- **Kutubxona doimiy joyda**: Linux — `~/.local/share/AudioTarjimon`, Windows — `%APPDATA%\AudioTarjimon`.
  Ilovani boshqa papkaga ochsangiz yoki yangilasangiz ham videolaringiz yo'qolmaydi
- **Oldingi versiyalardagi darslar avtomatik qaytadi**: ilova uy papkasidan eski kutubxonalarni
  topib, "Hammasi" ro'yxatiga qo'shadi (qattiq havola bilan — joy olmaydi); eski sozlamalar va lug'at ham
- O'chirilgan dars eski papkadan qayta qo'shilmaydi

## v1.4.0 — 2026-12-21

- **Ilova interfeysi 3 tilda**: tarjima tili tanlansa (O'zbekcha / Русский / Türkçe), butun ilova
  shu tilga o'tadi — tugmalar, sahifalar, xabarlar, xatolar, "kuting" oynasi va brauzerdagi pleyer
- Til almashganda ochiq dars, filtr va qidiruv natijalari saqlanib qoladi
- `til.py` + `matnlar.py` (136 ta matn), `dev/matnlarni_yig.py` — tarjimasi yo'q matnlarni topadi

## v1.3.0 — 2026-12-21

- **Turk tili**: tarjima, subtitr, sinxron ovoz, dublyaj, PDF — hammasi turkcha ham
- Turkcha erkak ovozi: Microsoft Ahmet, ishlamasa — oflayn Piper Fahrettin
- Lug'atdagi 60+ atamaning turkcha talaffuzi ("C++" → "si plas plas", "Linux" → "Linuks")
- Turkcha raqamlar so'z bilan: 1400 → "bin dört yüz", %50 → "yüzde elli"

## v1.2.0 — 2026-12-20

- **Qulay o'qish**: sahifa rangi — Sariq (qog'oz, standart), Oq, Kulrang, Tun
- **Matn o'lchami**: A− / A+ tugmalari, Ctrl + / Ctrl − / Ctrl 0, Ctrl + sichqoncha g'ildiragi
- Tanlangan rang va o'lcham eslab qolinadi; PDF va video matniga qo'llanadi
- Tuzatildi: keng ekranda PDF'ning "Tarjima" ustuni oyna chetidan chiqib ketardi

## v1.1.0 — 2026-12-20

- **Bir martalik o'rnatish**: Linux — `ornatish.sh`, Windows — `ornatish.bat`
- Ilova **Ish stoli** va **Ilovalar / Pusk menyusida** logo bilan chiqadi, ustiga bosib ochiladi
- `boshlash.pyw`: terminalsiz ochilish, yangilanishdan keyin kutubxonalarni o'zi o'rnatish,
  kuniga bir marta yt-dlp'ni yangilash, Deno'ni topish
- Windows uchun `logo.ico`, Linux panelida to'g'ri ikonka (WM_CLASS)
- Olib tashlash buyrug'i

## v1.0.0 — 2026-12-20

Birinchi to'liq versiya. Loyiha oddiy skriptdan boshlanib, bosqichma-bosqich o'sdi:

### 1. Boshlanish: konsol skripti
- YouTube'dan ovozni yuklash (yt-dlp), nutqni matnga aylantirish (faster-whisper),
  Google orqali tarjima, Microsoft ovozi bilan o'qish (edge-tts)
- `AudioTarjimon` klassi: hammasi bitta joyda, qayta ishlatiladigan qilib
- Ruscha tarjima, Microsoft ishlamasa — oflayn Piper ovozi

### 2. Oynali ilova
- Tkinter oyna, fondagi ishlar uchun oqimlar (threading + queue)
- Kutubxona (JSON), oldingi/keyingi dars, sozlamalarni eslab qolish
- PDF kitoblarni sahifama-sahifa tarjima qilish va eshitish
- Windows va Linux ishga tushirgichlari

### 3. Video va dublyaj
- Ilova ichida YouTube qidiruvi
- Dublyaj: har bir gap videoda aytilgan vaqtga qo'yiladi (PyAV, atempo bilan sig'dirish)
- Kompyuterdagi video fayllarni tarjima va dublyaj qilish; eski kodeklarni H.264 ga o'girish
- YouTube so'rovlari orasida tanaffus, tushunarli xato xabarlari

### 4. Videoni yuklamasdan ko'rish
- YouTube'ning rasmiy pleyerida, tarjima ovozi va subtitr bilan sinxron (`pleyer.py`)
- Video egasi boshqa saytda ko'rsatishni taqiqlagan bo'lsa — yuklab dublyaj qilish
- Firefox'da ochish

### 5. Tarjima sifati
- Nomlar lug'ati: Rust, Linux, C++ ... tarjima qilinmaydi, to'g'ri talaffuz qilinadi
- gʻ / oʻ harflari to'g'ri belgida
- Raqamlarni so'z bilan o'qish (1400 → "bir ming to'rt yuz", "1991-yilda" → "...birinchi yilda")
- Ikki tilli videolar: tarjimasiz qolgan gaplar qayta tarjima qilinadi
- "Qayta tarjima" tugmasi

### 6. Zamonaviy ko'rinish
- sv-ttk mavzusi: yorug' va qorong'i rejim
- Logo va ikonkalar (emoji o'rniga)
- **Internetsiz** bo'limi: yuklangan videolar
- Versiya, "Haqida" oynasi, xatolar jurnali (`malumotlar/ilova.log`)
- Bir tugma bilan yangilash (git orqali)

### Tuzatilgan xatolar
- `av` kutubxonasining yangi versiyasi bilan `metadata_errors` xatosi
- Kutubxona paneli ba'zi kompyuterlarda yopiq holda ochilishi
