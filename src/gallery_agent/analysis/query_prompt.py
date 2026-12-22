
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

Kullanabileceğin filtreler:

1. category
Fotoğrafın ana kategorisini belirler.
Yalnızca şu değerlerden birini kullan:
{", ".join(ALLOWED_CATEGORIES)}

- Belirli bir kategori açıkça isteniyorsa uygun kodu yaz.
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

Kurallar:
- Tarihleri YYYY-MM-DD biçiminde yaz.
- Belirli bir yıl istenirse yılın tamamını kapsa.
  Örnek: 2019 yılında = 2019-01-01 / 2019-12-31
- Belirli bir ay ve yıl istenirse o ayın ilk ve son gününü kullan.
  Örnek: Haziran 2024 = 2024-06-01 / 2024-06-30
- Belirli bir gün istenirse iki alana da aynı tarihi yaz.
- Geçen yıl, bu yıl ve gelecek yıl ifadelerini bugünün tarihine göre hesapla.
- Geçen ay, bu ay ve gelecek ay ifadelerini bugünün tarihine göre hesapla.
- Son 7 gün gibi ifadelerde bugünün tarihini bitiş tarihi kabul et.
- Tarih belirtilmemişse her iki alana da null yaz.
- Tarih aralığı istenmişse başlangıç ve bitiş tarihlerini ayrı ayrı belirle.
- date_from başlangıç, date_to bitiş tarihidir. Her iki tarih de dahildir.

Önemli:
- Her filtreyi birbirinden bağımsız değerlendir.
- Kullanıcı yalnızca tarih belirtmişse category null ve tags [] olmalıdır.
- Kullanıcı yalnızca kategori veya etiket belirtmişse tarih alanları null olmalıdır.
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
