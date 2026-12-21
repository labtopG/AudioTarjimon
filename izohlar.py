"""Atamalar izohi: tarjima matnidagi murakkab texnik so'zlarni topadi va sodda tilda tushuntiradi.

Matnda bunday so'zlar belgilanadi, sichqoncha ustiga borganda izoh chiqadi. Shunda tajribali
o'quvchi uchun matn toza qoladi, yangi boshlovchi esa tushunmagan so'zining ma'nosini ko'radi.

Har bir yozuv: {til: (so'z naqshi, izoh)}. Naqsh so'zning boshi — qo'shimchalari bilan ham topiladi
("kompilyator" -> "kompilyatorni", "kompilyatorlar"). Yangi atama qo'shish shu ro'yxatga bir qator.
"""
import re

O = "o[ʻ'’`]"   # o'zbekcha "o'" ning har xil yozilishi
G = "g[ʻ'’`]"

ATAMALAR = [
    {"uz": ("kompilyator", "Kodni kompyuter tushunadigan mashina tiliga bir yo'la o'girib beradigan dastur."),
     "ru": ("компилятор", "Программа, которая целиком переводит код на машинный язык, понятный компьютеру."),
     "tr": ("derleyici", "Kodu bilgisayarın anladığı makine diline bir kerede çeviren program.")},
    {"uz": ("interpretator", "Kodni qatorma-qator o'qib, darhol bajaradigan dastur (masalan, Python)."),
     "ru": ("интерпретатор", "Программа, которая читает код строка за строкой и сразу выполняет (например, Python)."),
     "tr": ("yorumlayıcı", "Kodu satır satır okuyup hemen çalıştıran program (örneğin Python).")},
    {"uz": (O + "zgaruvchi", "Dastur ichida biror qiymatni (son, matn) saqlab turadigan nomli \"quti\"."),
     "ru": ("переменн", "Именованная «коробка» в программе, где хранится значение (число, текст)."),
     "tr": ("değişken", "Programda bir değeri (sayı, metin) saklayan adlandırılmış \"kutu\".")},
    {"uz": ("funksiya", "Bitta ishni bajaradigan kod bo'lagi. Nomi bilan uni istalgancha qayta chaqirish mumkin."),
     "ru": ("функци(?!о)", "Кусок кода, выполняющий одну задачу. Его можно вызывать по имени сколько угодно раз."),
     "tr": ("fonksiyon", "Tek bir işi yapan kod parçası. Adıyla istediğiniz kadar tekrar çağrılabilir.")},
    {"uz": ("t?sikl", "Bir xil amalni bir necha marta takrorlash (masalan, ro'yxatdagi har bir element uchun)."),
     "ru": ("цикл", "Повторение одного и того же действия несколько раз (например, для каждого элемента списка)."),
     "tr": ("döngü", "Aynı işlemi birkaç kez tekrarlamak (örneğin listedeki her öğe için).")},
    {"uz": ("massiv", "Bir xil turdagi qiymatlarning tartiblangan ro'yxati; har biri raqami (indeksi) bilan olinadi."),
     "ru": ("массив", "Упорядоченный список однотипных значений; каждое берётся по номеру (индексу)."),
     "tr": ("dizi(?!n)", "Aynı türden değerlerin sıralı listesi; her biri numarasıyla (indeksiyle) alınır.")},
    {"uz": ("algoritm", "Masalani yechish uchun aniq qadamlar ketma-ketligi — xuddi ovqat retsepti kabi."),
     "ru": ("алгоритм", "Точная последовательность шагов для решения задачи — как рецепт блюда."),
     "tr": ("algoritma", "Bir sorunu çözmek için kesin adımlar dizisi — yemek tarifi gibi.")},
    {"uz": ("k" + O + "rsatkich", "Qiymatning o'zini emas, u xotirada turgan joy manzilini saqlaydigan o'zgaruvchi."),
     "ru": ("указател", "Переменная, которая хранит не само значение, а адрес места в памяти, где оно лежит."),
     "tr": ("işaretçi", "Değerin kendisini değil, bellekte durduğu yerin adresini saklayan değişken.")},
    {"uz": ("protsessor", "Kompyuterning \"miyasi\": barcha hisob-kitob va buyruqlarni bajaradigan qism (CPU)."),
     "ru": ("процессор", "«Мозг» компьютера: часть, которая выполняет все вычисления и команды (CPU)."),
     "tr": ("işlemci", "Bilgisayarın \"beyni\": tüm hesaplamaları ve komutları yürüten parça (CPU).")},
    {"uz": ("RAM", "Tezkor xotira: hozir ishlayotgan dasturlar shu yerda turadi. Kompyuter o'chsa, tozalanadi."),
     "ru": ("RAM", "Оперативная память: здесь находятся работающие программы. При выключении очищается."),
     "tr": ("RAM", "Hızlı bellek: çalışan programlar burada durur. Bilgisayar kapanınca silinir.")},
    {"uz": ("operatsion tizim", "Kompyuterni boshqaradigan asosiy dastur (Windows, Linux). Boshqa dasturlar uning ustida ishlaydi."),
     "ru": ("операционн\\w* систем", "Главная программа, управляющая компьютером (Windows, Linux). Остальные программы работают поверх неё."),
     "tr": ("işletim sistem", "Bilgisayarı yöneten ana program (Windows, Linux). Diğer programlar onun üzerinde çalışır.")},
    {"uz": ("yadro", "Operatsion tizimning markaziy qismi: qurilmalar, xotira va dasturlarni boshqaradi."),
     "ru": ("ядр", "Центральная часть операционной системы: управляет устройствами, памятью и программами."),
     "tr": ("çekirde[kğ]", "İşletim sisteminin merkezi: cihazları, belleği ve programları yönetir.")},
    {"uz": ("drayver", "Operatsion tizimga biror qurilma (printer, videokarta) bilan qanday ishlashni o'rgatadigan dastur."),
     "ru": ("драйвер", "Программа, которая «учит» систему работать с устройством (принтер, видеокарта)."),
     "tr": ("sürücü", "İşletim sistemine bir cihazla (yazıcı, ekran kartı) nasıl çalışacağını öğreten program.")},
    {"uz": ("server", "Boshqa kompyuterlarga xizmat ko'rsatadigan (sayt, fayl, ma'lumot beradigan) kompyuter yoki dastur."),
     "ru": ("сервер", "Компьютер или программа, которая обслуживает другие компьютеры (отдаёт сайты, файлы, данные)."),
     "tr": ("sunucu", "Diğer bilgisayarlara hizmet veren (site, dosya, veri sunan) bilgisayar veya program.")},
    {"uz": ("ma[ʼ'’`]lumotlar bazasi", "Ma'lumotlarni tartibli saqlaydigan va tez topib beradigan maxsus \"ombor\"."),
     "ru": ("баз\\w* данных", "Специальное «хранилище», где данные лежат упорядоченно и быстро находятся."),
     "tr": ("veritaban", "Verileri düzenli saklayan ve hızlıca bulan özel \"depo\".")},
    {"uz": ("brauzer", "Internet saytlarini ochadigan dastur: Firefox, Chrome."),
     "ru": ("браузер", "Программа для открытия сайтов: Firefox, Chrome."),
     "tr": ("tarayıcı", "İnternet sitelerini açan program: Firefox, Chrome.")},
    {"uz": ("terminal", "Kompyuterga sichqonchasiz, matnli buyruqlar yozib ishlatiladigan oyna."),
     "ru": ("терминал", "Окно, где компьютером управляют текстовыми командами, без мыши."),
     "tr": ("terminal", "Bilgisayarı fare olmadan, metin komutları yazarak kullandığınız pencere.")},
    {"uz": ("buyruq qator", "Matnli buyruqlar yoziladigan joy (terminal ichida)."),
     "ru": ("командн\\w* строк", "Место, где вводят текстовые команды (внутри терминала)."),
     "tr": ("komut satır", "Metin komutlarının yazıldığı yer (terminalin içinde).")},
    {"uz": ("fayl tizim", "Fayllar diskda qanday tartibda saqlanishi va topilishini belgilaydigan usul (masalan, ext4, NTFS)."),
     "ru": ("файлов\\w* систем", "Способ, которым файлы хранятся и находятся на диске (например, ext4, NTFS)."),
     "tr": ("dosya sistem", "Dosyaların diskte nasıl saklanıp bulunacağını belirleyen yöntem (örneğin ext4, NTFS).")},
    {"uz": ("BIOS", "Kompyuter yoqilganda birinchi ishga tushadigan kichik dastur: qurilmalarni tekshirib, tizimni yuklaydi."),
     "ru": ("BIOS", "Небольшая программа, которая запускается первой при включении: проверяет устройства и загружает систему."),
     "tr": ("BIOS", "Bilgisayar açılınca ilk çalışan küçük program: cihazları denetler ve sistemi başlatır.")},
    {"uz": ("UEFI", "BIOS'ning zamonaviy o'rinbosari: tezroq, katta disklar va xavfsiz yuklashni qo'llaydi."),
     "ru": ("UEFI", "Современная замена BIOS: быстрее, поддерживает большие диски и безопасную загрузку."),
     "tr": ("UEFI", "BIOS'un modern hali: daha hızlı, büyük diskleri ve güvenli önyüklemeyi destekler.")},
    {"uz": ("yuklovchi", "Kompyuter yoqilganda operatsion tizimni topib, ishga tushiradigan kichik dastur (masalan, GRUB)."),
     "ru": ("загрузчик", "Маленькая программа, которая при включении находит и запускает операционную систему (например, GRUB)."),
     "tr": ("önyükleyici", "Açılışta işletim sistemini bulup başlatan küçük program (örneğin GRUB).")},
    {"uz": ("proshivka", "Qurilmaning ichiga \"tikib qo'yilgan\" dastur; qurilma qanday ishlashini boshqaradi."),
     "ru": ("прошивк", "Программа, «зашитая» внутрь устройства; управляет тем, как оно работает."),
     "tr": ("donanım yazılım", "Cihazın içine gömülü program; cihazın nasıl çalışacağını yönetir.")},
    {"uz": ("periferi", "Kompyuterga tashqaridan ulanadigan qurilmalar: sichqoncha, klaviatura, printer."),
     "ru": ("периферийн", "Устройства, подключаемые к компьютеру снаружи: мышь, клавиатура, принтер."),
     "tr": ("çevre birim", "Bilgisayara dışarıdan bağlanan cihazlar: fare, klavye, yazıcı.")},
    {"uz": ("interfeys", "Ikki narsa (odam va dastur yoki ikki dastur) bir-biri bilan muloqot qiladigan \"chegara\"."),
     "ru": ("интерфейс", "«Граница», через которую общаются две стороны (человек и программа или две программы)."),
     "tr": ("arayüz", "İki tarafın (insan ile program veya iki program) iletişim kurduğu \"sınır\".")},
    {"uz": ("freymvork", "Tayyor qoliplar va vositalar to'plami: dasturni noldan emas, shu asosda tezroq yozasiz."),
     "ru": ("фреймворк", "Набор готовых шаблонов и инструментов: программу пишут не с нуля, а на этой основе."),
     "tr": ("framework", "Hazır kalıp ve araçlar seti: programı sıfırdan değil, bu temel üzerine yazarsınız.")},
    {"uz": ("repozitoriy", "Loyiha fayllari va ularning barcha o'zgarishlar tarixi saqlanadigan joy (masalan, GitHub'da)."),
     "ru": ("репозитори", "Место, где хранятся файлы проекта и вся история их изменений (например, на GitHub)."),
     "tr": ("repo", "Proje dosyalarının ve tüm değişiklik geçmişinin saklandığı yer (örneğin GitHub'da).")},
    {"uz": ("obyekt", "Dasturdagi \"narsa\": o'z ma'lumotlari va qila oladigan ishlari (usullari) bor."),
     "ru": ("объект", "«Вещь» в программе: у неё есть свои данные и действия, которые она умеет выполнять."),
     "tr": ("nesne", "Programdaki \"şey\": kendi verileri ve yapabildiği işleri (yöntemleri) vardır.")},
    {"uz": ("sintaksis", "Dasturlash tilining \"imlo qoidalari\": kod qanday yozilishi kerakligi."),
     "ru": ("синтаксис", "«Правила правописания» языка программирования: как правильно записывать код."),
     "tr": ("sözdizimi", "Programlama dilinin \"yazım kuralları\": kodun nasıl yazılması gerektiği.")},
    {"uz": ("shifrla", "Ma'lumotni maxsus kalit bilan boshqalar o'qiy olmaydigan holga keltirish."),
     "ru": ("шифр", "Превращение данных в вид, который без специального ключа никто не прочитает."),
     "tr": ("şifrele", "Veriyi özel bir anahtar olmadan kimsenin okuyamayacağı hale getirmek.")},
    {"uz": ("protokol", "Kompyuterlar bir-biri bilan qanday \"gaplashishi\" haqidagi kelishilgan qoidalar (masalan, HTTP)."),
     "ru": ("протокол", "Договорённые правила, по которым компьютеры «разговаривают» друг с другом (например, HTTP)."),
     "tr": ("protokol", "Bilgisayarların birbiriyle nasıl \"konuşacağına\" dair kurallar (örneğin HTTP).")},
    {"uz": ("IP manzil", "Internetdagi har bir qurilmaning raqamli \"uy manzili\" (masalan, 192.168.1.10)."),
     "ru": ("IP-адрес", "Цифровой «домашний адрес» каждого устройства в сети (например, 192.168.1.10)."),
     "tr": ("IP adres", "Ağdaki her cihazın sayısal \"ev adresi\" (örneğin 192.168.1.10).")},
    {"uz": ("virtual mashina", "Kompyuter ichidagi \"soxta kompyuter\": unda boshqa operatsion tizimni xavfsiz ishlatish mumkin."),
     "ru": ("виртуальн\\w* машин", "«Компьютер внутри компьютера»: в нём можно безопасно запустить другую систему."),
     "tr": ("sanal makine", "Bilgisayar içinde \"sahte bilgisayar\": içinde başka bir sistemi güvenle çalıştırabilirsiniz.")},
    {"uz": ("konteyner", "Dasturni kerakli hamma narsasi bilan birga o'rab, istalgan kompyuterda bir xil ishlatish usuli (Docker)."),
     "ru": ("контейнер", "Способ упаковать программу со всем необходимым, чтобы она одинаково работала везде (Docker)."),
     "tr": ("konteyner", "Programı gereken her şeyle paketleyip her bilgisayarda aynı çalıştırma yöntemi (Docker).")},
    {"uz": ("kesh", "Tez-tez kerak bo'ladigan ma'lumotning yaqin joyda saqlangan nusxasi — qayta olish tezroq bo'ladi."),
     "ru": ("к[эе]ш", "Копия часто нужных данных, сохранённая поблизости, — чтобы получать их быстрее."),
     "tr": ("önbelle[kğ]", "Sık gereken verinin yakında tutulan kopyası — tekrar almak daha hızlı olur.")},
    {"uz": ("manba kod", "Dasturchi yozgan, odam o'qiy oladigan dastur matni."),
     "ru": ("исходн\\w* код", "Текст программы, который написал программист и который может прочитать человек."),
     "tr": ("kaynak kod", "Programcının yazdığı, insanın okuyabildiği program metni.")},
    {"uz": ("ochiq manba", "Kodi hammaga ochiq dastur: uni ko'rish, o'zgartirish va tarqatish mumkin (masalan, Linux)."),
     "ru": ("открыт\\w* исходн\\w* код", "Программа с открытым кодом: его можно смотреть, менять и распространять (например, Linux)."),
     "tr": ("açık kaynak", "Kodu herkese açık program: incelenebilir, değiştirilebilir, dağıtılabilir (örneğin Linux).")},
    {"uz": ("distributiv", "Linux'ning tayyor yig'ilgan bir turi: Ubuntu, Fedora, Debian."),
     "ru": ("дистрибутив", "Готовая сборка Linux: Ubuntu, Fedora, Debian."),
     "tr": ("dağıtım", "Linux'un hazır bir paketi: Ubuntu, Fedora, Debian.")},
    {"uz": ("API", "Bir dastur boshqa dasturdan xizmat so'rashi uchun ochib qo'yilgan \"eshik\" — tayyor buyruqlar to'plami."),
     "ru": ("API", "«Дверь», через которую одна программа просит другую о чём-то: набор готовых команд."),
     "tr": ("API", "Bir programın başka bir programdan hizmet istemesi için açılmış \"kapı\": hazır komutlar seti.")},
    {"uz": ("IRQ", "Uzilish so'rovi: qurilma protsessorga \"menga e'tibor ber!\" deb yuboradigan signal."),
     "ru": ("IRQ", "Запрос прерывания: сигнал, которым устройство говорит процессору «обрати на меня внимание!»."),
     "tr": ("IRQ", "Kesme isteği: cihazın işlemciye \"bana dikkat et!\" diye gönderdiği sinyal.")},
    {"uz": ("DMA", "Qurilma ma'lumotni protsessorni band qilmasdan to'g'ridan-to'g'ri xotiraga yozishi."),
     "ru": ("DMA", "Прямой доступ к памяти: устройство пишет данные в память, не занимая процессор."),
     "tr": ("DMA", "Doğrudan bellek erişimi: cihaz veriyi işlemciyi meşgul etmeden belleğe yazar.")},
    {"uz": ("Git", "Kod o'zgarishlarini saqlab boradigan dastur: har bir versiyaga qaytish mumkin."),
     "ru": ("Git", "Программа, которая сохраняет историю изменений кода: можно вернуться к любой версии."),
     "tr": ("Git", "Kod değişikliklerini kaydeden program: her sürüme geri dönülebilir.")},
]

_KESH = {}


def _naqshlar(til):
    if til not in _KESH:
        royxat = []
        for atama in ATAMALAR:
            if til in atama:
                soz, izoh = atama[til]
                if soz.isupper() or soz in ("Git",):          # qisqartmalar: aynan shunday yozilganda
                    naqsh = re.compile(r"(?<![\w-])" + soz + r"(?![\w])")
                else:                                         # so'z boshi + qo'shimchalar
                    naqsh = re.compile(r"(?<![\w])" + soz + r"[\w'ʻ’ʼ-]*", re.IGNORECASE)
                royxat.append((naqsh, izoh))
        _KESH[til] = royxat
    return _KESH[til]


def topish(matn, til):
    """Matndagi atamalar: [(boshi, oxiri, izoh)] — ustma-ust tushmaydigan, tartib bo'yicha."""
    topilgan = []
    for naqsh, izoh in _naqshlar(til):
        for m in naqsh.finditer(matn):
            topilgan.append((m.start(), m.end(), izoh))
    topilgan.sort(key=lambda t: (t[0], -(t[1] - t[0])))
    natija, oxirgi = [], -1
    for bosh, oxir, izoh in topilgan:
        if bosh >= oxirgi:
            natija.append((bosh, oxir, izoh))
            oxirgi = oxir
    return natija
