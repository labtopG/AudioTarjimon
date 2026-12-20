"""Ovoz talaffuzini sinash: g' harfi va atamalar qanday o'qilishini eshitib ko'ring.

Ishga tushirish (dastur papkasida):  python talaffuz_sinovi.py
Natija: malumotlar/talaffuz_sinovi/ papkasida bir nechta mp3 fayl. Qaysi biri to'g'ri
eshitilsa, menga ayting (yoki atamalar.py dagi uz_imlo() ni shunga moslang).
"""
from atamalar import talaffuz
from ovoz_xizmati import EdgeOvoz
from umumiy import MALUMOTLAR, faylni_och

papka = MALUMOTLAR / "talaffuz_sinovi"
papka.mkdir(parents=True, exist_ok=True)
ovoz = EdgeOvoz("uz-UZ-SardorNeural")

GAP = "Bog'da o'g'il bola tog'ga qarab yo'l oldi. Ma'lumot to'g'ri."
sinovlar = {
    "1_oddiy_apostrof": GAP,                                   # g'  (klaviaturadagi ')
    "2_tutuq_belgisi": GAP.replace("'", "ʻ"),                  # gʻ  (rasmiy o'zbek imlosi)
    "3_qoshtirnoq": GAP.replace("'", "‘"),                     # g‘  (ko'p saytlarda shunday)
    "4_ilova_ishlatadigani": talaffuz(GAP, "uz"),
    "5_atamalar_eski": "Men C++, Rust va Linux haqida gapiraman. Linus Torvalds Linuxni yaratgan.",
    "6_atamalar_yangi": talaffuz("Men C++, Rust va Linux haqida gapiraman. Linus Torvalds Linuxni yaratgan.", "uz"),
}
for nom, matn in sinovlar.items():
    # talaffuz() ikkinchi marta qo'llanmasligi uchun to'g'ridan-to'g'ri Microsoft'ga yuboramiz
    import asyncio
    baytlar, _ = asyncio.run(ovoz._oqim(matn))
    (papka / f"{nom}.mp3").write_bytes(baytlar)
    print(f"✅ {nom}.mp3  ←  {matn}")
faylni_och(papka)
