
"""
Doğal dil arama istekleri için Qwen3 prompt'unu oluşturur.
"""

from datetime import date


ALLOWED_CATEGORIES = [
    "people",
    "nature",
    "architecture",
    "food",
    "documents",
    "animals",
    "objects",
    "selfie",
    "screenshots",
    "other",
]


def build_query_prompt(user_query: str, today: date | None = None) -> str:
    """Kullanıcı isteğini arama filtrelerine dönüştürmek için prompt oluşturur."""

    today = today or date.today()

    return f"""
Sen bir fotoğraf galerisi arama asistanısın.
Kullanıcının isteğini analiz et ve uygun arama filtrelerini JSON olarak üret.

BUGÜNÜN TARİHİ: {today.isoformat()}

Uyacağın kurallar:

1. category
Fotoğrafın ana kategorisini belirler.
Yalnızca şu değerlerden birini kullan:
{", ".join(ALLOWED_CATEGORIES)}

- Listede olan bir kategori açıkça isteniyorsa kullan.
- Kategori belirtilmemişse null kullan.
- Örneğin doğa = nature, insanlar = people, yemek = food.

2. tags
Fotoğraflarda aranacak etiketleri içerir.
- Kullanıcının belirttiği nesne, yer, konu veya kavramları etiket olarak yaz.
- Birden fazla etiket istenirse hepsini listeye ekle.
- Etiket belirtilmemişse boş liste kullan.
- Örneğin deniz fotoğrafları = ["deniz"].

3. date_from ve date_to
Fotoğrafların çekim tarihine göre filtreleme yapar.
- Tarihleri YYYY-MM-DD biçiminde yaz.
- date_from başlangıç, date_to bitiş tarihidir. Her iki tarih de dahildir.
- Belirli bir yıl istenirse yılın tamamını kapsa.
- Belirli bir ay ve yıl istenirse o ayın ilk ve son gününü kullan.
- Belirli bir gün istenirse iki alana da aynı tarihi yaz.
- Geçen yıl, bu yıl ifadelerini bugünün tarihine göre hesapla.
- "Bu ay": Ayın ilk günü - bugünün tarihi.
- "Geçen ay": Geçen ayın ilk günü - geçen ayın son günü.
Örnekler:
- "2019 yılında" = 2019-01-01 / 2019-12-31
- "2019 Haziran ayında" = 2019-06-01 / 2019-06-30
- "2019 Haziran'da" = 2019-06-01 / 2019-06-30
- "Bu ay" = 2026-12-01 / 2026-12-25

Önemli:
- Her filtreyi birbirinden bağımsız değerlendir.
- Belirtilmeyen filtreleri kendin tahmin etme.

Yalnızca aşağıdaki JSON yapısını üret. Açıklama veya Markdown ekleme:

{{
    "filters": {{
        "category": null,
        "tags": [],
        "date_from": null,
        "date_to": null
    }}
}}

Kullanıcı isteği: {user_query}
"""
