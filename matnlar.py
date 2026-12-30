"""Ilova interfeysi tarjimalari.

Kalit — o'zbekcha matn (koddagi _("...") ichidagi matn aynan shunday bo'lishi kerak).
Qiymat — (ruscha, turkcha). {n}, {nom} kabi joylar tarjimada ham saqlanishi shart.
Yangi matn qo'shgach tekshirish:  python dev/matnlarni_yig.py
"""

TARJIMALAR = {
    # ---------- Ishga tushirish ----------
    "Tayyorlanmoqda...": ("Подготовка...", "Hazırlanıyor..."),
    "Yangi kutubxonalar o'rnatilmoqda...": ("Устанавливаются новые библиотеки...", "Yeni kütüphaneler kuruluyor..."),
    "YouTube yuklovchisi tekshirilmoqda...": ("Проверка загрузчика YouTube...", "YouTube indiricisi kontrol ediliyor..."),
    "Internetni tekshirib, qayta oching.": ("Проверьте интернет и откройте снова.", "İnterneti kontrol edip tekrar açın."),
    "Batafsil: {fayl}": ("Подробнее: {fayl}", "Ayrıntılar: {fayl}"),
    "Windows'da Microsoft Visual C++ yetishmayapti. OK ni bossangiz, u Microsoft saytidan yuklanadi. Uni o'rnating va ilovani qayta oching.": (
        "В Windows не хватает Microsoft Visual C++. Нажмите OK, и он загрузится с сайта Microsoft. Установите его и снова откройте приложение.",
        "Windows'ta Microsoft Visual C++ eksik. Tamam'a basarsanız Microsoft sitesinden indirilir. Kurun ve uygulamayı yeniden açın."),
    "Video tayyor": (
        "Видео готово",
        "Video hazır"),
    "Video qaysi pleyerda ochilsin?": (
        "В каком плеере открыть видео?",
        "Video hangi oynatıcıda açılsın?"),
    "Oldinga yoki orqaga o'tkazganda video qotsa, VLC ni tanlang.": (
        "Если видео зависает при перемотке, выберите VLC.",
        "İleri veya geri sararken video takılıyorsa VLC'yi seçin."),
    "Oldinga yoki orqaga o'tkazganda video qotsa, VLC yordam berishi mumkin. U bepul, lekin bu kompyuterda hali o'rnatilmagan.": (
        "Если видео зависает при перемотке, может помочь VLC. Он бесплатный, но на этом компьютере ещё не установлен.",
        "İleri veya geri sararken video takılıyorsa VLC yardımcı olabilir. Ücretsizdir, ama bu bilgisayarda henüz kurulu değil."),
    "VLC da ochish": (
        "Открыть в VLC",
        "VLC'de aç"),
    "VLC ni o'rnatish": (
        "Установить VLC",
        "VLC'yi kur"),
    "Oddiy pleyerda ochish": (
        "Открыть в обычном плеере",
        "Normal oynatıcıda aç"),
    "Tanlovimni eslab qol, boshqa so'rama": (
        "Запомнить выбор и больше не спрашивать",
        "Seçimimi hatırla, bir daha sorma"),
    "Buni ⚙ Sozlamalarda o'zgartirish mumkin.": (
        "Это можно изменить в ⚙ Настройках.",
        "Bunu ⚙ Ayarlar'dan değiştirebilirsiniz."),
    "1. Terminalni oching (Ctrl+Alt+T)\n2. Ctrl+Shift+V ni bosing, buyruq allaqachon nusxalangan:\n\n{buyruq}\n\n3. Enter bosing va parolingizni yozing\n\nTugagach, videoni ilovada qayta oching.": (
        "1. Откройте терминал (Ctrl+Alt+T)\n2. Нажмите Ctrl+Shift+V, команда уже скопирована:\n\n{buyruq}\n\n3. Нажмите Enter и введите пароль\n\nЗатем снова откройте видео в приложении.",
        "1. Terminali açın (Ctrl+Alt+T)\n2. Ctrl+Shift+V'ye basın, komut zaten kopyalandı:\n\n{buyruq}\n\n3. Enter'a basın ve parolanızı yazın\n\nBitince videoyu uygulamada yeniden açın."),
    "Brauzerda VLC ning rasmiy sayti ochildi. Uni yuklab o'rnating va videoni ilovada qayta oching.": (
        "В браузере открылся официальный сайт VLC. Скачайте и установите его, затем снова откройте видео в приложении.",
        "Tarayıcıda VLC'nin resmî sitesi açıldı. İndirip kurun ve videoyu uygulamada yeniden açın."),
    "Tayyor videoni ochish": (
        "Открытие готового видео",
        "Hazır videoyu açma"),
    "Har safar so'ralsin": (
        "Спрашивать каждый раз",
        "Her seferinde sor"),
    "Oddiy pleyer": (
        "Обычный плеер",
        "Normal oynatıcı"),
    "🎬 Video qayta ishlanmoqda: {foiz}%": (
        "🎬 Обработка видео: {foiz}%",
        "🎬 Video işleniyor: {foiz}%"),
    "Bu videoni oldinga yoki orqaga o'tkazganda qotib qolishi mumkin.\n\nBir marta qayta ishlansa, qotmaydi. Uzun videoda bu ancha vaqt oladi, jarayon foizda ko'rinadi.\n\nHozir qayta ishlansinmi?": (
        "Это видео может зависать при перемотке.\n\nПосле однократной обработки зависать не будет. Для длинного видео это займёт немало времени, ход виден в процентах.\n\nОбработать сейчас?",
        "Bu video ileri veya geri sararken takılabilir.\n\nBir kez işlenirse takılmaz. Uzun videoda bu epey zaman alır, ilerleme yüzde olarak görünür.\n\nŞimdi işlensin mi?"),
    "Bu videoning ba'zi joylarida rasm qotib turadi: u ilovaning eski versiyasida yig'ilgan.\n\nYangidan yig'ilsa, tuzaladi. Tarjima matni o'zgarmaydi, faqat ovoz qayta yoziladi. Uzun videoda bu ancha vaqt oladi.\n\nHozir yangidan yig'ilsinmi?": (
        "В некоторых местах этого видео картинка застывает: оно собрано старой версией приложения.\n\nЕсли собрать его заново, это исправится. Текст перевода не изменится, заново запишется только озвучка. Для длинного видео это займёт немало времени.\n\nСобрать заново сейчас?",
        "Bu videonun bazı yerlerinde görüntü donuyor: uygulamanın eski sürümüyle hazırlanmış.\n\nYeniden hazırlanırsa düzelir. Çeviri metni değişmez, yalnızca ses yeniden kaydedilir. Uzun videoda bu epey zaman alır.\n\nŞimdi yeniden hazırlansın mı?"),
    "♻️ Oldin {vaqt} gacha tinglangan, o'sha joydan davom etamiz...": (
        "♻️ Ранее прослушано до {vaqt}, продолжаем с этого места...",
        "♻️ Daha önce {vaqt} noktasına kadar dinlendi, oradan devam ediyoruz..."),
    "🎧 Tinglanmoqda: {vaqt} / {jami} ({foiz}%)": (
        "🎧 Прослушивание: {vaqt} / {jami} ({foiz}%)",
        "🎧 Dinleniyor: {vaqt} / {jami} (%{foiz})"),
    "Diskda joy yetmaydi: {kerak} GB kerak, {bosh} GB bo'sh. Keraksiz fayllarni o'chirib, qayta urinib ko'ring.": (
        "Не хватает места на диске: нужно {kerak} ГБ, свободно {bosh} ГБ. Удалите ненужные файлы и попробуйте снова.",
        "Diskte yer yetmiyor: {kerak} GB gerekli, {bosh} GB boş. Gereksiz dosyaları silip yeniden deneyin."),
    "🎬 Dublyaj video yig'ilmoqda: {foiz}%": (
        "🎬 Собирается видео с озвучкой: {foiz}%",
        "🎬 Dublajlı video hazırlanıyor: {foiz}%"),
    "✓ Tayyor: {nom}": ("✓ Готово: {nom}", "✓ Hazır: {nom}"),
    "Navbatda: {n}": ("В очереди: {n}", "Sırada: {n}"),
    "Navbatdagi ish boshlandi: {nom}": ("Начато следующее задание: {nom}", "Sıradaki iş başladı: {nom}"),
    "🕒 Navbatga qo'shildi: {nom}. Hozirgi ish tugagach o'zi boshlanadi.": ("🕒 Добавлено в очередь: {nom}. Начнётся само после текущего задания.", "🕒 Sıraya eklendi: {nom}. Şimdiki iş bitince kendiliğinden başlar."),
    "Tarjimani yangilash": (
        "Обновить перевод",
        "Çeviriyi yenile"),
    "Bu dars eski qoidalar bilan tarjima qilingan: unda if, true, std, bit kabi so'zlar xato bo'lishi mumkin.\n\nYangidan tarjima qilinsinmi? Video qayta tinglanmaydi, matn va ovoz yangilanadi. Yangisi tayyor bo'lguncha eskisi saqlanadi.": (
        "Этот урок переведён по старым правилам: слова вроде if, true, std, bit могут быть переведены неверно.\n\nПеревести заново? Видео не будет распознаваться повторно, обновятся текст и озвучка. Старая версия сохранится, пока не готова новая.",
        "Bu ders eski kurallarla çevrilmiş: if, true, std, bit gibi sözcükler yanlış olabilir.\n\nYeniden çevrilsin mi? Video tekrar dinlenmez, metin ve ses yenilenir. Yenisi hazır olana kadar eskisi korunur."),
    "Ilova ochilmadi: {xato}": ("Не удалось открыть приложение: {xato}", "Uygulama açılamadı: {xato}"),
    "Kutubxonalarni o'rnatib bo'lmadi:": ("Не удалось установить библиотеки:", "Kütüphaneler kurulamadı:"),

    # ---------- Yuqori panel va chap panel ----------
    "Tarjima tili": ("Язык перевода", "Çeviri dili"),
    "Yangilash": ("Обновить", "Güncelle"),
    "Yangi versiya: v{v}": ("Новая версия: v{v}", "Yeni sürüm: v{v}"),
    "Yangi YouTube dars": ("Новый урок с YouTube", "Yeni YouTube dersi"),
    "Video fayl": ("Видеофайл", "Video dosyası"),
    "PDF kitob": ("PDF-книга", "PDF kitap"),
    "Kutubxona": ("Библиотека", "Kütüphane"),
    "Hammasi": ("Все", "Tümü"),
    "Internetsiz": ("Офлайн", "Çevrimdışı"),
    "O'chirish": ("Удалить", "Sil"),
    "Kutubxonadan qidirish": ("Поиск в библиотеке", "Kütüphanede ara"),
    "Mos dars topilmadi.": ("Подходящих уроков не найдено.", "Uygun ders bulunamadı."),
    "Atamalar izohi": ("Пояснения терминов", "Terim açıklamaları"),
    "Murakkab so'zlar belgilanadi — sichqonchani ustiga olib boring, oddiy tilda ma'nosi chiqadi.": (
        "Сложные слова подчёркнуты — наведите на них мышь, и появится объяснение простыми словами.",
        "Zor kelimeler işaretlenir — fareyle üzerine gelin, basit dilde anlamı görünür."),
    "Internetsiz ko'rsa bo'ladigan video hali yo'q.": (
        "Пока нет видео для просмотра без интернета.",
        "Henüz internetsiz izlenebilecek video yok."),
    "Kutubxona bo'sh.\nYuqoridagi tugma bilan birinchi darsni qo'shing.": (
        "Библиотека пуста.\nДобавьте первый урок кнопкой выше.",
        "Kütüphane boş.\nYukarıdaki düğmeyle ilk dersi ekleyin."),
    '"{nom}" va uning barcha fayllari o\'chirilsinmi?': (
        "Удалить «{nom}» и все его файлы?",
        "\"{nom}\" ve tüm dosyaları silinsin mi?"),

    # ---------- YouTube sahifasi ----------
    "Inglizcha yoki arabcha darsni toping yoki havolasini qo'ying — video tarjima ovozi va subtitr bilan brauzerda ochiladi.": (
        "Найдите английский или арабский урок либо вставьте ссылку — видео откроется в браузере с озвучкой и субтитрами.",
        "İngilizce veya Arapça dersi bulun ya da bağlantısını yapıştırın — video tarayıcıda çeviri sesi ve altyazıyla açılır."),
    "Qidirish": ("Поиск", "Ara"),
    "Nomi": ("Название", "Adı"),
    "Kanal": ("Канал", "Kanal"),
    "Davomi": ("Длительность", "Süre"),
    "yoki havola": ("или ссылка", "veya bağlantı"),
    "Qo'yish": ("Вставить", "Yapıştır"),
    "Video + tarjima ovozi": ("Видео + озвучка", "Video + çeviri sesi"),
    "Faqat matn": ("Только текст", "Yalnızca metin"),
    "Boshlash": ("Начать", "Başlat"),
    "Hech narsa topilmadi": ("Ничего не найдено", "Hiçbir şey bulunamadı"),
    "Dars tanlanmagan": ("Урок не выбран", "Ders seçilmedi"),
    "Qidiruv natijasidan darsni tanlang yoki havolani qo'ying.": (
        "Выберите урок в результатах поиска или вставьте ссылку.",
        "Arama sonuçlarından bir ders seçin veya bağlantıyı yapıştırın."),
    "Bo'sh": ("Пусто", "Boş"),
    "Buferda matn yo'q. Avval havolani nusxalang.": (
        "В буфере обмена нет текста. Сначала скопируйте ссылку.",
        "Panoda metin yok. Önce bağlantıyı kopyalayın."),

    # ---------- Video sahifasi ----------
    "Videoni ko'rish": ("Смотреть видео", "Videoyu izle"),
    "Dublyajni ko'rish": ("Смотреть дубляж", "Dublajı izle"),
    "Tarjimani eshitish": ("Слушать перевод", "Çeviriyi dinle"),
    "Faqat ovoz": ("Только звук", "Yalnızca ses"),
    "Internetsiz ko'rish uchun yuklash": ("Скачать для офлайна", "Çevrimdışı izlemek için indir"),
    "Qayta tarjima": ("Перевести заново", "Yeniden çevir"),
    "Papka": ("Папка", "Klasör"),
    "Asl matnni ko'rsatish": ("Показать оригинал", "Orijinal metni göster"),
    "✓ Internetsiz ko'rsa bo'ladi": ("✓ Доступно офлайн", "✓ İnternetsiz izlenebilir"),
    "Tarjima tayyorlanmoqda...": ("Готовится перевод...", "Çeviri hazırlanıyor..."),
    "Tarjima hali tayyor emas. Joriy ish tugagach, qayta oching.": (
        "Перевод ещё не готов. Откройте снова, когда текущая задача завершится.",
        "Çeviri henüz hazır değil. Mevcut iş bitince tekrar açın."),
    "Video egasi boshqa joyda ko'rsatishni taqiqlagan, video yuklanib dublyaj qilinadi": (
        "Владелец запретил показ на других сайтах — видео будет скачано и дублировано",
        "Video sahibi başka sitelerde gösterimi yasaklamış — video indirilip dublaj yapılacak"),
    "Bu darsning tarjimasi yangidan qilinadi (lug'atdagi nomlar himoyalanadi).\n"
    "Eski tarjima ovozi va dublyaj o'chiriladi, kerak bo'lganda qayta yasaladi.\n\n"
    "Lug'atga so'z qo'shish: malumotlar/lugat.json\n\nDavom etaymi?": (
        "Урок будет переведён заново (названия из словаря сохраняются).\n"
        "Старая озвучка и дубляж будут удалены и при необходимости созданы снова.\n\n"
        "Добавить слово в словарь: malumotlar/lugat.json\n\nПродолжить?",
        "Bu dersin çevirisi yeniden yapılacak (sözlükteki adlar korunur).\n"
        "Eski çeviri sesi ve dublaj silinecek, gerektiğinde yeniden oluşturulacak.\n\n"
        "Sözlüğe kelime eklemek: malumotlar/lugat.json\n\nDevam edilsin mi?"),

    # ---------- Kompyuterdagi video ----------
    "Video faylni tanlang": ("Выберите видеофайл", "Video dosyasını seçin"),
    "Video va audio": ("Видео и аудио", "Video ve ses"),
    "Hamma fayllar": ("Все файлы", "Tüm dosyalar"),
    "Nima kerak?": ("Что нужно?", "Ne gerekiyor?"),
    "Dublyaj ham tayyorlansinmi?\n\n"
    "Ha — dublyaj video + tarjima matni\n"
    "      (faqat ovozli fayl bo'lsa: tarjima ovozi)\n"
    "Yo'q — faqat tarjima matni (tezroq)": (
        "Подготовить и дубляж?\n\n"
        "Да — видео с дубляжом + текст перевода\n"
        "      (если файл только звуковой: озвучка перевода)\n"
        "Нет — только текст перевода (быстрее)",
        "Dublaj da hazırlansın mı?\n\n"
        "Evet — dublajlı video + çeviri metni\n"
        "      (yalnızca ses dosyasıysa: çeviri sesi)\n"
        "Hayır — yalnızca çeviri metni (daha hızlı)"),

    # ---------- PDF ----------
    "PDF kitobni tanlang": ("Выберите PDF-книгу", "PDF kitabı seçin"),
    "PDF fayllar": ("PDF-файлы", "PDF dosyaları"),
    "Sahifani eshitish": ("Прослушать страницу", "Sayfayı dinle"),
    "Asl matn": ("Оригинал", "Orijinal metin"),
    "Tarjima": ("Перевод", "Çeviri"),
    "(Bu sahifada matn topilmadi: bo'sh yoki rasm bo'lishi mumkin.)": (
        "(На этой странице нет текста: она пустая или это изображение.)",
        "(Bu sayfada metin bulunamadı: boş veya resim olabilir.)"),
    "Joriy ish tugagach, sahifani qayta oching.": (
        "Откройте страницу снова, когда текущая задача завершится.",
        "Mevcut iş bitince sayfayı tekrar açın."),
    "{nomi} sahifa": ("{nomi} страница", "{nomi} sayfa"),
    "Sariq": ("Жёлтая", "Sarı"),
    "Oq": ("Белая", "Beyaz"),
    "Kulrang": ("Серая", "Gri"),
    "Tun": ("Ночная", "Gece"),

    # ---------- Internetsiz videolar ----------
    "Internetsiz videolar": ("Офлайн-видео", "Çevrimdışı videolar"),
    "Bu videolar kompyuteringizda saqlangan — tasviri ham, tarjima ovozi ham internetsiz ochiladi.": (
        "Эти видео сохранены на компьютере — и изображение, и озвучка открываются без интернета.",
        "Bu videolar bilgisayarınızda kayıtlı — görüntü de çeviri sesi de internetsiz açılır."),
    "Til": ("Язык", "Dil"),
    "Hajmi": ("Размер", "Boyut"),
    "Ko'rish": ("Смотреть", "İzle"),
    "Darsni ochish": ("Открыть урок", "Dersi aç"),
    "{n} ta video, jami {hajm}": ("Видео: {n}, всего {hajm}", "{n} video, toplam {hajm}"),
    "Hozircha yuklangan video yo'q.\n\n"
    "Videoni internetsiz ko'rish uchun: kutubxonadan YouTube darsini oching va\n"
    "\"Internetsiz ko'rish uchun yuklash\" tugmasini bosing. Kompyuterdagi videolar\n"
    "(\"Video fayl\" tugmasi) dublyaj qilingach ham shu yerda chiqadi.": (
        "Скачанных видео пока нет.\n\n"
        "Чтобы смотреть без интернета: откройте урок с YouTube в библиотеке и\n"
        "нажмите «Скачать для офлайна». Видео с компьютера\n"
        "(кнопка «Видеофайл») тоже появятся здесь после дубляжа.",
        "Henüz indirilmiş video yok.\n\n"
        "İnternetsiz izlemek için: kütüphaneden bir YouTube dersini açın ve\n"
        "\"Çevrimdışı izlemek için indir\" düğmesine basın. Bilgisayardaki videolar\n"
        "(\"Video dosyası\" düğmesi) dublajdan sonra burada da görünür."),

    # ---------- Umumiy ----------
    "Tayyor": ("Готово", "Hazır"),
    "✓ Tayyor": ("✓ Готово", "✓ Hazır"),
    "Kuting": ("Подождите", "Bekleyin"),
    "Hozir boshqa ish bajarilmoqda. U tugashini kuting.": (
        "Сейчас выполняется другая задача. Дождитесь её завершения.",
        "Şu anda başka bir iş yapılıyor. Bitmesini bekleyin."),
    "Xatolik": ("Ошибка", "Hata"),

    # ---------- Haqida va yangilash ----------
    "{nom} haqida": ("О программе {nom}", "{nom} hakkında"),
    "Versiya {v}": ("Версия {v}", "Sürüm {v}"),
    "Inglizcha va arabcha video darslar, PDF kitoblar va saytlarni\no'zbek, rus, turk va arab tiliga tarjima qiladi.": (
        "Переводит английские и арабские видеоуроки, PDF-книги и сайты\nна узбекский, русский, турецкий и арабский.",
        "İngilizce ve Arapça video dersleri, PDF kitapları ve siteleri\nÖzbekçe, Rusça, Türkçe ve Arapçaya çevirir."),
    "Yangilanishni tekshirish": ("Проверить обновления", "Güncellemeleri denetle"),
    "Xatolar jurnalini ochish": ("Открыть журнал ошибок", "Hata günlüğünü aç"),
    "Ma'lumotlar papkasi": ("Папка данных", "Veri klasörü"),
    "Sizda eng yangi versiya o'rnatilgan (v{v}).": (
        "У вас установлена последняя версия (v{v}).",
        "En son sürüm yüklü (v{v})."),
    "Yangi versiya bor": ("Доступна новая версия", "Yeni sürüm var"),
    "Nimalar o'zgardi:": ("Что изменилось:", "Neler değişti:"),
    "Hozir yangilansinmi? Kutubxonangiz va sozlamalaringiz saqlanib qoladi.": (
        "Обновить сейчас? Ваша библиотека и настройки сохранятся.",
        "Şimdi güncellensin mi? Kütüphaneniz ve ayarlarınız korunur."),
    "Yangilandi": ("Обновлено", "Güncellendi"),
    "v{v} o'rnatildi. Ilova qayta ochilsinmi?": (
        "Установлена v{v}. Перезапустить приложение?",
        "v{v} yüklendi. Uygulama yeniden açılsın mı?"),
    "⬇️ Yangi versiya yuklanmoqda...": ("⬇️ Загружается новая версия...", "⬇️ Yeni sürüm indiriliyor..."),
    "📦 Yangi kutubxonalar o'rnatilmoqda...": ("📦 Устанавливаются новые библиотеки...", "📦 Yeni kütüphaneler kuruluyor..."),
    "Kompyuterda git o'rnatilmagan.": ("На компьютере не установлен git.", "Bilgisayarda git kurulu değil."),
    'Ilova papkasi git repozitoriy emas (README: "GitHub\'ga joylash").': (
        "Папка приложения не является git-репозиторием (README: «GitHub'ga joylash»).",
        "Uygulama klasörü bir git deposu değil (README: \"GitHub'ga joylash\")."),
    'Ilova hali GitHub\'ga ulanmagan.\nREADME\'dagi "GitHub\'ga joylash" bo\'limidagi 3 ta buyruqni bajaring.': (
        "Приложение ещё не подключено к GitHub.\nВыполните 3 команды из раздела README «GitHub'ga joylash».",
        "Uygulama henüz GitHub'a bağlı değil.\nREADME'deki \"GitHub'ga joylash\" bölümündeki 3 komutu çalıştırın."),
    "GitHub javob bermadi. Internetni tekshiring.": (
        "GitHub не отвечает. Проверьте интернет.",
        "GitHub yanıt vermedi. İnterneti kontrol edin."),
    "GitHub bilan bog'lanib bo'lmadi:": ("Не удалось связаться с GitHub:", "GitHub'a bağlanılamadı:"),
    "Ilova fayllarida o'zingiz qilgan o'zgarishlar bor, yangilash ularni bosib ketishi mumkin.\n"
    "Ularni saqlab qo'yish uchun terminalda:  git stash\n(keyin qaytarish:  git stash pop)": (
        "В файлах приложения есть ваши изменения — обновление может их перезаписать.\n"
        "Чтобы сохранить их, в терминале:  git stash\n(вернуть потом:  git stash pop)",
        "Uygulama dosyalarında kendi değişiklikleriniz var, güncelleme bunların üzerine yazabilir.\n"
        "Saklamak için terminalde:  git stash\n(sonra geri almak için:  git stash pop)"),
    "Kod yangilandi, lekin kutubxonalarni o'rnatib bo'lmadi:": (
        "Код обновлён, но не удалось установить библиотеки:",
        "Kod güncellendi ancak kütüphaneler kurulamadı:"),

    # ---------- Oflayn tarjimon ----------
    "Tarjima usuli": ("Способ перевода", "Çeviri yöntemi"),
    "Avtomatik (tavsiya)": ("Автоматически (рекомендуется)", "Otomatik (önerilir)"),
    "Google bilan tarjima qiladi. Google to'xtasa yoki internet uzilsa — o'zi oflayn tarjimonga o'tib, ishni oxirigacha yetkazadi.": (
        "Переводит через Google. Если Google остановится или пропадёт интернет — сам перейдёт на офлайн-переводчик и доведёт работу до конца.",
        "Google ile çevirir. Google durursa veya internet kesilirse kendiliğinden çevrimdışı çevirmene geçer ve işi sonuna kadar tamamlar."),
    "Doim oflayn": ("Всегда офлайн", "Her zaman çevrimdışı"),
    "Google ishlatilmaydi, matn kompyuterdan chiqmaydi. Sifati biroz soddaroq.": (
        "Google не используется, текст не покидает компьютер. Качество немного проще.",
        "Google kullanılmaz, metin bilgisayardan çıkmaz. Kalitesi biraz daha basittir."),
    "Sozlamalar": ("Настройки", "Ayarlar"),
    "Bu dublyajning ovozi eski usulda yasalgan: ba'zi atamalar noto'g'ri o'qilishi yoki ovoz tezroq gapirishi mumkin.\nOvoz sur'ati ⚙ Sozlamalardagi \"Tarjima ovozi\" bo'limida tanlanadi.\n\nYangidan yasalsinmi? (tarjima matni o'zgarmaydi)": (
        "Эта озвучка сделана старым способом: некоторые термины могут читаться неверно, а голос — говорить быстрее.\nСкорость голоса выбирается в настройках, раздел «Озвучка».\n\nСделать заново? (текст перевода не изменится)",
        "Bu dublajın sesi eski yöntemle yapılmış: bazı terimler yanlış okunabilir veya ses daha hızlı konuşabilir.\nSes hızı Ayarlar'daki “Çeviri sesi” bölümünden seçilir.\n\nYeniden yapılsın mı? (çeviri metni değişmez)"),
    "🌐 Sahifa yuklanmoqda...": ("🌐 Загрузка страницы...", "🌐 Sayfa indiriliyor..."),
    "Sahifa tarjima qilinmoqda...": ("Страница переводится...", "Sayfa çevriliyor..."),
    "Brauzerda o'qish": ("Читать в браузере", "Tarayıcıda oku"),
    "Veb-sayt": ("Веб-сайт", "Web sitesi"),
    "Bu YouTube havolasi. Uni \"Yangi YouTube dars\" tugmasi bilan oching.": ("Это ссылка YouTube. Откройте её кнопкой «Новый урок с YouTube».", "Bu bir YouTube bağlantısı. Onu yeni YouTube dersi düğmesiyle açın."),
    "Ilova boshqa ish bilan band. Tugashi bilan sahifa tarjima qilinadi.": ("Приложение занято. Страница переведётся, как только закончится текущая работа.", "Uygulama meşgul. Mevcut iş bitince sayfa çevrilecek."),
    "Sayt havolasi": ("Ссылка на сайт", "Site bağlantısı"),
    "Masalan: ardupilot.org yoki learncpp.com dagi dars. Sahifa rasmlari va kod namunalari bilan tanlangan tilda brauzerda ochiladi, ichidagi havolalarni bossangiz, ular ham tarjima bilan ochiladi. Dastur kodi tarjima qilinmaydi.": ("Например: урок с ardupilot.org или learncpp.com. Страница откроется в браузере на выбранном языке, с картинками и примерами кода; ссылки внутри тоже откроются с переводом. Программный код не переводится.", "Örneğin: ardupilot.org veya learncpp.com'daki bir ders. Sayfa, resimleri ve kod örnekleriyle seçilen dilde tarayıcıda açılır; içindeki bağlantılar da çeviriyle açılır. Program kodu çevrilmez."),
    "Saqlangan sahifa": ("Сохранённая страница", "Kayıtlı sayfa"),
    "O'qish": ("Читать", "Oku"),
    "Bu sayt havolasiga o'xshamaydi. Masalan: ardupilot.org": ("Это не похоже на ссылку сайта. Например: ardupilot.org", "Bu bir site bağlantısına benzemiyor. Örneğin: ardupilot.org"),
    "Bu sahifada o'qiladigan matn topilmadi. Sahifani brauzeringizda oching, Ctrl+S bilan saqlang va \"Saqlangan sahifa\" tugmasi orqali shu faylni tanlang.": ("На странице не найден текст для чтения. Откройте её в браузере, сохраните (Ctrl+S) и выберите файл кнопкой «Сохранённая страница».", "Bu sayfada okunacak metin bulunamadı. Sayfayı tarayıcınızda açın, Ctrl+S ile kaydedin ve \"Kayıtlı sayfa\" düğmesiyle dosyayı seçin."),
    "Saytga ulanib bo'lmadi. Havola va internetni tekshiring.": ("Не удалось подключиться к сайту. Проверьте ссылку и интернет.", "Siteye bağlanılamadı. Bağlantıyı ve interneti kontrol edin."),
    "Bu sayt ilovaga sahifani bermadi ({kod}). Sahifani brauzeringizda oching, Ctrl+S bilan saqlang va \"Saqlangan sahifa\" tugmasi orqali shu faylni tanlang.": ("Сайт не отдал страницу приложению ({kod}). Откройте её в браузере, сохраните (Ctrl+S) и выберите файл кнопкой «Сохранённая страница».", "Site sayfayı uygulamaya vermedi ({kod}). Sayfayı tarayıcınızda açın, Ctrl+S ile kaydedin ve \"Kayıtlı sayfa\" düğmesiyle dosyayı seçin."),
    "Bunday sahifa topilmadi. Havolani tekshiring.": ("Страница не найдена. Проверьте ссылку.", "Sayfa bulunamadı. Bağlantıyı kontrol edin."),
    "Bu havola PDF fayl. Uni yuklab oling va \"PDF kitob\" tugmasi bilan qo'shing.": ("Это ссылка на PDF. Скачайте файл и добавьте кнопкой «PDF-книга».", "Bu bağlantı bir PDF dosyası. İndirip \"PDF kitap\" düğmesiyle ekleyin."),
    "Bu havolada o'qiladigan sahifa yo'q.": ("По этой ссылке нет страницы для чтения.", "Bu bağlantıda okunacak bir sayfa yok."),
    "Sahifa juda katta.": ("Страница слишком большая.", "Sayfa çok büyük."),
    "Oldingi sahifa": ("Предыдущая страница", "Önceki sayfa"),
    "Keyingi sahifa": ("Следующая страница", "Sonraki sayfa"),
    "Asl sahifa": ("Оригинал", "Asıl sayfa"),
    "Kutubxonaga qo'shish": ("Добавить в библиотеку", "Kitaplığa ekle"),
    "✓ Kutubxonada": ("✓ В библиотеке", "✓ Kitaplıkta"),
    "Audio Tarjimon yopilgan. Ilovani oching va sahifani kutubxonadan qayta oching.": ("Audio Tarjimon закрыт. Откройте приложение и страницу из библиотеки снова.", "Audio Tarjimon kapalı. Uygulamayı açın ve sayfayı kitaplıktan yeniden açın."),
    "Yopish": ("Закрыть", "Kapat"),
    "Boblar": ("Главы", "Bölümler"),
    "Boblardan qidirish": ("Поиск по главам", "Bölümlerde ara"),
    "📑 Sayt mundarijasi olinmoqda...": ("📑 Загружается оглавление сайта...", "📑 Site içindekiler tablosu alınıyor..."),
    "📑 Boblar nomi tarjima qilinmoqda...": ("📑 Переводятся названия глав...", "📑 Bölüm adları çevriliyor..."),
    "Sekin": ("Медленно", "Yavaş"),
    "Xotirjam": ("Спокойно", "Sakin"),
    "Oddiy tezlik": ("Обычная скорость", "Normal hız"),
    "Eski ovozlar ochilganda tanlangan tezlikda qayta yasaladi.": ("Старая озвучка при открытии будет переделана с выбранной скоростью.", "Eski sesler açıldığında seçilen hızda yeniden yapılır."),
    "Bekor qilish": ("Отменить", "İptal et"),
    "Bekor qilindi": ("Отменено", "İptal edildi"),
    "Bekor qilinmoqda... (boshlangan qadam tugashi bilan to'xtaydi)": (
        "Отмена... (остановится после текущего шага)", "İptal ediliyor... (mevcut adım bitince durur)"),
    "Tarjima bekor qilindi. Davom ettirish uchun \"Qayta tarjima\" ni bosing — tayyor bo'lgan qismi saqlangan.": (
        "Перевод отменён. Чтобы продолжить, нажмите «Перевести заново» — готовая часть сохранена.",
        "Çeviri iptal edildi. Devam etmek için yeniden çeviri düğmesine basın — hazır kısım kaydedildi."),
    "Tarjima bekor qilindi. Tarjima qilish uchun sahifani qayta oching.": (
        "Перевод отменён. Чтобы перевести, откройте страницу снова.", "Çeviri iptal edildi. Çevirmek için sayfayı yeniden açın."),
    "Sun'iy intellekt uchun API kalit kiritilmagan.": ("Не введён API-ключ для искусственного интеллекта.", "Yapay zekâ için API anahtarı girilmedi."),
    "API kalit noto'g'ri. Sozlamalarda kalitni tekshiring.": ("Неверный API-ключ. Проверьте ключ в настройках.", "API anahtarı hatalı. Ayarlardan anahtarı kontrol edin."),
    "✨ Sun'iy intellekt tarjimasi: {i}/{jami}...": ("✨ Перевод ИИ: {i}/{jami}...", "✨ Yapay zekâ çevirisi: {i}/{jami}..."),
    "Sun'iy intellektga ulanib bo'lmadi: {x}": ("Не удалось подключиться к ИИ: {x}", "Yapay zekâya bağlanılamadı: {x}"),
    "Tez tarjima": ("Быстрый перевод", "Hızlı çeviri"),
    "Sun'iy intellekt — adabiy tarjima": ("Искусственный интеллект — литературный перевод", "Yapay zekâ — edebî çeviri"),
    "Claude matnni haqiqiy kitoblardagidek ravon, imlosi to'g'ri o'zbek tiliga tarjima qiladi. Anthropic API kaliti kerak (pullik). Ishlamasa — o'zi Google'ga qaytadi.": ("Claude переводит текст плавно и грамотно, как в настоящих книгах. Нужен API-ключ Anthropic (платно). Если не работает — сам вернётся к Google.", "Claude metni gerçek kitaplardaki gibi akıcı ve imlası doğru çevirir. Anthropic API anahtarı gerekir (ücretli). Çalışmazsa kendiliğinden Google'a döner."),
    "Eng sifatli": ("Лучшее качество", "En kaliteli"),
    "Tez va arzon": ("Быстро и дёшево", "Hızlı ve ucuz"),
    "Tekshirilmoqda...": ("Проверка...", "Kontrol ediliyor..."),
    "Matnni yozing yoki joylang — tarjima o'zi chiqadi (Ctrl+Enter)": ("Введите или вставьте текст — перевод появится сам (Ctrl+Enter)", "Metni yazın veya yapıştırın — çeviri kendiliğinden çıkar (Ctrl+Enter)"),
    "Nusxa olish": ("Копировать", "Kopyala"),
    "Tarjima qilish": ("Перевести", "Çevir"),
    "Tarjima qilinmoqda...": ("Перевод...", "Çevriliyor..."),
    "✓ Nusxa olindi": ("✓ Скопировано", "✓ Kopyalandı"),
    "✓ Kalit ishlayapti": ("✓ Ключ работает", "✓ Anahtar çalışıyor"),
    "API kalit (console.anthropic.com):": ("API-ключ (console.anthropic.com):", "API anahtarı (console.anthropic.com):"),
    "Tekshirish": ("Проверить", "Kontrol et"),
    "Tozalash": ("Очистить", "Temizle"),
    "sun'iy intellekt": ("ИИ", "yapay zekâ"),
    "✓ Tarjima qilindi ({usul})": ("✓ Переведено ({usul})", "✓ Çevrildi ({usul})"),
    "Tarjima qilib bo'lmadi: {x}": ("Не удалось перевести: {x}", "Çevrilemedi: {x}"),
    "oflayn tarjimon": ("офлайн-переводчик", "çevrimdışı çevirmen"),
    "⚠️ Sun'iy intellekt ishlamadi ({sabab}) — Google bilan davom etamiz": ("⚠️ ИИ не сработал ({sabab}) — продолжаем с Google", "⚠️ Yapay zekâ çalışmadı ({sabab}) — Google ile devam ediyoruz"),
    "🎧 Nutq tinglanmoqda ({til}), bu biroz uzoqroq davom etadi...": ("🎧 Распознавание речи ({til}), это займёт немного больше времени...", "🎧 Konuşma dinleniyor ({til}), bu biraz daha uzun sürer..."),
    "🌍 Til: {til}. Aniqroq tanish uchun kattaroq model yuklanmoqda (bir marta ~480 MB)...": ("🌍 Язык: {til}. Для точного распознавания загружается модель побольше (один раз ~480 МБ)...", "🌍 Dil: {til}. Daha doğru tanıma için daha büyük model indiriliyor (bir kez ~480 MB)..."),
    "Tilni aniqlash": ("Определить язык", "Dili algıla"),
    "Inglizcha": ("Английский", "İngilizce"),
    "Arabcha": ("Арабский", "Arapça"),
    "Ruscha": ("Русский", "Rusça"),
    "Turkcha": ("Турецкий", "Türkçe"),
    "O'zbekcha": ("Узбекский", "Özbekçe"),
    "Yuklab olganlar": ("Скачивания", "İndirmeler"),
    "Ilova jami {n} marta yuklab olingan": ("Всего скачиваний приложения: {n}", "Uygulama toplam {n} kez indirildi"),
    "Windows: {w}   Linux: {l}": ("Windows: {w}   Linux: {l}", "Windows: {w}   Linux: {l}"),
    "Son GitHub'dan olinadi: yuklab olish sahifasidagi o'rnatuvchi har safar yuklanganda GitHub uni sanaydi. Foydalanuvchilar haqida hech qanday ma'lumot yig'ilmaydi. Bu son faqat sizda — repozitoriy egasida ko'rinadi.": (
        "Число берётся с GitHub: каждое скачивание установщика со страницы загрузки GitHub засчитывает. Никакие данные о пользователях не собираются. Это число видно только вам — владельцу репозитория.",
        "Sayı GitHub'dan alınır: indirme sayfasındaki yükleyici her indirildiğinde GitHub bunu sayar. Kullanıcılar hakkında hiçbir veri toplanmaz. Bu sayıyı yalnızca siz — depo sahibi — görürsünüz."),
    "⬇️ {n} kishi yukladi": ("⬇️ {n} скачиваний", "⬇️ {n} kişi indirdi"),
    "Ko'rinish": ("Внешний вид", "Görünüm"),
    "Qorong'i mavzu": ("Тёмная тема", "Koyu tema"),
    "Boshqa": ("Прочее", "Diğer"),
    "✓ Oflayn tarjimon o'rnatilgan": ("✓ Офлайн-переводчик установлен", "✓ Çevrimdışı çevirmen kurulu"),
    "Oflayn tarjimon hali yuklanmagan (~600 MB, kerak bo'lganda o'zi yuklanadi)": (
        "Офлайн-переводчик ещё не загружен (~600 МБ, загрузится сам, когда понадобится)",
        "Çevrimdışı çevirmen henüz indirilmedi (~600 MB, gerektiğinde kendisi indirilir)"),
    "Oflayn tarjimonni hozir yuklab olish": ("Скачать офлайн-переводчик сейчас", "Çevrimdışı çevirmeni şimdi indir"),
    "⬇️ Oflayn tarjimon yuklanmoqda (bir marta): {foiz}%": (
        "⬇️ Загрузка офлайн-переводчика (один раз): {foiz}%",
        "⬇️ Çevrimdışı çevirmen indiriliyor (bir kez): %{foiz}"),
    "⏳ Oflayn tarjimon ishga tushirilmoqda...": ("⏳ Запуск офлайн-переводчика...", "⏳ Çevrimdışı çevirmen başlatılıyor..."),
    "🔄 Oflayn tarjima: {i}/{jami} gap...": ("🔄 Офлайн-перевод: {i}/{jami} предложений...", "🔄 Çevrimdışı çeviri: {i}/{jami} cümle..."),
    "⚠️ Google javob bermayapti — oflayn tarjimon bilan davom etamiz": (
        "⚠️ Google не отвечает — продолжаем офлайн-переводчиком",
        "⚠️ Google yanıt vermiyor — çevrimdışı çevirmenle devam ediliyor"),
    "⚠️ Internet uzildi — {n} soniyadan keyin davom etamiz...": (
        "⚠️ Интернет прервался — продолжим через {n} секунд...",
        "⚠️ İnternet kesildi — {n} saniye sonra devam edeceğiz..."),
    "Oflayn tarjimonni yuklab bo'lmadi. Internetni tekshirib, qayta urining.": (
        "Не удалось загрузить офлайн-переводчик. Проверьте интернет и попробуйте снова.",
        "Çevrimdışı çevirmen indirilemedi. İnterneti kontrol edip tekrar deneyin."),
    "Oflayn tarjimon uchun kutubxona yetishmayapti: {nom}. Terminalda: pip install -r requirements.txt": (
        "Для офлайн-переводчика не хватает библиотеки: {nom}. В терминале: pip install -r requirements.txt",
        "Çevrimdışı çevirmen için kütüphane eksik: {nom}. Terminalde: pip install -r requirements.txt"),

    # ---------- Jarayon xabarlari ----------
    "♻️ Oldingi versiyadan {n} ta dars kutubxonaga qo'shildi": (
        "♻️ Из предыдущей версии в библиотеку добавлено уроков: {n}",
        "♻️ Önceki sürümden kütüphaneye {n} ders eklendi"),
    '🔎 "{soz}" qidirilmoqda...': ("🔎 Поиск «{soz}»...", "🔎 \"{soz}\" aranıyor..."),
    "🔎 {n} ta natija topildi": ("🔎 Найдено результатов: {n}", "🔎 {n} sonuç bulundu"),
    "✅ Tayyor!": ("✅ Готово!", "✅ Hazır!"),
    "♻️ Bu dars kutubxonada bor, tayyor matndan foydalanamiz.": (
        "♻️ Этот урок уже в библиотеке, используем готовый текст.",
        "♻️ Bu ders kütüphanede var, hazır metin kullanılıyor."),
    "♻️ Bu fayl kutubxonada bor, tayyor matndan foydalanamiz.": (
        "♻️ Этот файл уже в библиотеке, используем готовый текст.",
        "♻️ Bu dosya kütüphanede var, hazır metin kullanılıyor."),
    "♻️ Bu kitob kutubxonada bor.": ("♻️ Эта книга уже в библиотеке.", "♻️ Bu kitap kütüphanede var."),
    "📁 Fayl tekshirilmoqda...": ("📁 Проверка файла...", "📁 Dosya kontrol ediliyor..."),
    "📁 Fayl kutubxonaga nusxalanmoqda...": ("📁 Файл копируется в библиотеку...", "📁 Dosya kütüphaneye kopyalanıyor..."),
    "📄 Kitob qo'shilmoqda...": ("📄 Добавление книги...", "📄 Kitap ekleniyor..."),
    "✅ Kitob qo'shildi: {n} sahifa": ("✅ Книга добавлена: {n} стр.", "✅ Kitap eklendi: {n} sayfa"),
    "🔄 Tarjima qilinmoqda...": ("🔄 Перевод...", "🔄 Çevriliyor..."),
    "🔄 {n}-sahifa tarjima qilinmoqda...": ("🔄 Перевод страницы {n}...", "🔄 {n}. sayfa çevriliyor..."),
    "🔄 Tarjima: {i}/{jami}-bo'lak...": ("🔄 Перевод: часть {i}/{jami}...", "🔄 Çeviri: {i}/{jami}. bölüm..."),
    "⚠️ Google band. {n} soniya kutamiz ({i}/{jami})...": (
        "⚠️ Google занят. Ждём {n} с ({i}/{jami})...",
        "⚠️ Google meşgul. {n} saniye bekleniyor ({i}/{jami})..."),
    "🎚 Ovoz videodagi nutq vaqtiga moslanmoqda...": (
        "🎚 Озвучка подгоняется под время речи в видео...",
        "🎚 Ses, videodaki konuşma zamanlamasına uyarlanıyor..."),
    "🎬 Dublyaj video yig'ilmoqda...": ("🎬 Сборка видео с дубляжом...", "🎬 Dublajlı video oluşturuluyor..."),
    "🔊 Ovoz yozilmoqda: {nom}...": ("🔊 Запись озвучки: {nom}...", "🔊 Ses kaydediliyor: {nom}..."),
    "Oflayn tarjimon noto'g'ri natija bermoqda (model buzilgan bo'lishi mumkin). Sozlamalarda \"Avtomatik\" ni tanlang va xatolar jurnalini menga yuboring.": (
        "Офлайн-переводчик выдаёт неверный результат (возможно, модель повреждена). Выберите в настройках «Автоматически» и отправьте журнал ошибок.",
        "Çevrimdışı çevirmen hatalı sonuç veriyor (model bozulmuş olabilir). Ayarlarda \"Otomatik\" seçin ve hata günlüğünü gönderin."),
    "🔊 Ovoz yozilmoqda: {nom} — {foiz}%": ("🔊 Запись озвучки: {nom} — {foiz}%", "🔊 Ses kaydediliyor: {nom} — %{foiz}"),
    "⚠️ {nom} ishlamadi, keyingisiga o'tamiz.": ("⚠️ {nom} не сработал, пробуем следующий.", "⚠️ {nom} çalışmadı, sonrakine geçiliyor."),
    "Piper, oflayn ({nom})": ("Piper, офлайн ({nom})", "Piper, çevrimdışı ({nom})"),
    "⬇️ YouTube'dan ovoz yuklanmoqda...": ("⬇️ Загрузка звука с YouTube...", "⬇️ YouTube'dan ses indiriliyor..."),
    "⬇️ Videoning tasviri yuklanmoqda (bu biroz vaqt oladi)...": (
        "⬇️ Загрузка изображения видео (это займёт немного времени)...",
        "⬇️ Video görüntüsü indiriliyor (biraz zaman alır)..."),
    "⏳ YouTube'ni ortiqcha bezovta qilmaslik uchun {n} soniya kutamiz...": (
        "⏳ Ждём {n} с, чтобы не перегружать YouTube...",
        "⏳ YouTube'u fazla yormamak için {n} saniye bekleniyor..."),
    "⏳ Nutqni tanish modeli yuklanmoqda (birinchi marta ~140 MB)...": (
        "⏳ Загрузка модели распознавания речи (в первый раз ~140 МБ)...",
        "⏳ Konuşma tanıma modeli indiriliyor (ilk sefer ~140 MB)..."),
    "🎧 Nutq tinglanmoqda, bu bir necha daqiqa olishi mumkin...": (
        "🎧 Распознавание речи, это может занять несколько минут...",
        "🎧 Konuşma dinleniyor, bu birkaç dakika sürebilir..."),
    "🎧 Tinglanmoqda: {vaqt}": ("🎧 Распознано: {vaqt}", "🎧 Dinleniyor: {vaqt}"),

    # ---------- Xatolar ----------
    "Bu faylda nutq topilmadi (faqat musiqa yoki jimlik bo'lishi mumkin).": (
        "В файле не найдена речь (возможно, только музыка или тишина).",
        "Bu dosyada konuşma bulunamadı (yalnızca müzik veya sessizlik olabilir)."),
    "Bu faylda ovoz topilmadi yoki fayl video emas.": (
        "В файле нет звука, или это не видео.",
        "Bu dosyada ses bulunamadı veya dosya video değil."),
    "Bu darsning matni topilmadi. Darsni o'chirib, qayta qo'shing.": (
        "Текст урока не найден. Удалите урок и добавьте заново.",
        "Bu dersin metni bulunamadı. Dersi silip yeniden ekleyin."),
    "Bu dars YouTube'dan emas.": ("Этот урок не с YouTube.", "Bu ders YouTube'dan değil."),
    "Bu faylda tasvir yo'q, dublyaj video yaratib bo'lmaydi. Tarjima ovozini eshitishingiz mumkin.": (
        "В файле нет изображения — видео с дубляжом создать нельзя. Можно прослушать озвучку перевода.",
        "Bu dosyada görüntü yok, dublajlı video oluşturulamaz. Çeviri sesini dinleyebilirsiniz."),
    "Bu sahifada o'qiladigan matn yo'q.": ("На этой странице нет текста для чтения.", "Bu sayfada okunacak metin yok."),
    "Videoning tasvirini yuklab bo'lmadi.": ("Не удалось загрузить изображение видео.", "Video görüntüsü indirilemedi."),
    "Ovoz yaratib bo'lmadi. Internetni tekshirib, keyinroq urinib ko'ring.": (
        "Не удалось создать озвучку. Проверьте интернет и попробуйте позже.",
        "Ses oluşturulamadı. İnterneti kontrol edip daha sonra tekrar deneyin."),
    'YouTube bu internet manzilidan yuklashga vaqtincha ruxsat bermayapti ("bot emasligingizni tasdiqlang").\n\n'
    "Nima qilish kerak:\n"
    "• VPN yoqilgan bo'lsa, o'chiring yoki boshqa serverga o'ting\n"
    "• yoki telefon internetiga (hotspot) ulanib ko'ring\n"
    "• yoki 1-2 soat kutib, qayta urining": (
        "YouTube временно не разрешает загрузку с этого интернет-адреса («подтвердите, что вы не бот»).\n\n"
        "Что делать:\n"
        "• если включён VPN — выключите его или смените сервер\n"
        "• или подключитесь к интернету телефона (точка доступа)\n"
        "• или подождите 1–2 часа и попробуйте снова",
        "YouTube bu internet adresinden indirmeye geçici olarak izin vermiyor (\"bot olmadığınızı doğrulayın\").\n\n"
        "Ne yapmalı:\n"
        "• VPN açıksa kapatın veya başka bir sunucuya geçin\n"
        "• ya da telefonun internetine (hotspot) bağlanın\n"
        "• ya da 1-2 saat bekleyip tekrar deneyin"),

    # ---------- Pleyer sahifasi ----------
    "▶ Tarjima ovozi bilan ko'rish": ("▶ Смотреть с озвучкой", "▶ Çeviri sesiyle izle"),
    "Tarjima ovozi": ("Озвучка", "Çeviri sesi"),
    "Asl inglizcha ovozni ham past eshitish": (
        "Тихо слышать и оригинальный английский звук",
        "Orijinal İngilizce sesi de kısık duy"),
    "Subtitr": ("Субтитры", "Altyazı"),
    "Bu video egasi uni boshqa saytlarda ko'rsatishni taqiqlagan. Ilovaga qayting va "
    '"Internetsiz ko\'rish uchun yuklash" tugmasini bosing: video yuklanib, tarjima ovozi '
    'bilan pleyerda ochiladi. Yoki "Faqat ovoz" bilan tarjimani eshiting.': (
        "Владелец этого видео запретил показ на других сайтах. Вернитесь в приложение и нажмите "
        "«Скачать для офлайна»: видео скачается и откроется в плеере с озвучкой. "
        "Или прослушайте перевод кнопкой «Только звук».",
        "Bu videonun sahibi başka sitelerde gösterimi yasaklamış. Uygulamaya dönüp "
        "\"Çevrimdışı izlemek için indir\" düğmesine basın: video indirilip çeviri sesiyle oynatıcıda açılır. "
        "Ya da \"Yalnızca ses\" ile çeviriyi dinleyin."),
    "YouTube videoni ocha olmadi (xato kodi {kod}).": (
        "YouTube не смог открыть видео (код ошибки {kod}).",
        "YouTube videoyu açamadı (hata kodu {kod})."),
}
