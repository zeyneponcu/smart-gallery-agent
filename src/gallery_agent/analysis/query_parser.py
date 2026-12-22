
"""
Qwen3 doğal dil arama yanıtlarını ayrıştırır ve doğrular.
"""

import json
import re
from datetime import date


ALLOWED_CATEGORIES = {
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
}


class QueryParserError(Exception):
    """Doğal dil arama yanıtı doğrulanamadığında oluşur."""


def _extract_json(response: str) -> dict:
    """Model yanıtından JSON nesnesini çıkarır."""

    if not isinstance(response, str) or not response.strip():
        raise QueryParserError("Model yanıtı boş.")

    text = response.strip()

    # Model JSON'u kod bloğu içinde döndürmüşse temizle.
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise QueryParserError(
            f"Model geçerli JSON üretmedi: {error}"
        ) from error

    if not isinstance(data, dict):
        raise QueryParserError("JSON yanıtı bir nesne olmalıdır.")

    return data


def _validate_date(value, field_name: str):
    """Tarih alanını YYYY-MM-DD biçiminde doğrular."""

    if value is None:
        return None

    if not isinstance(value, str):
        raise QueryParserError(
            f"{field_name} bir metin veya null olmalıdır."
        )

    try:
        parsed_date = date.fromisoformat(value)
    except ValueError as error:
        raise QueryParserError(
            f"{field_name} geçerli bir tarih değil: {value}"
        ) from error

    # ISO biçiminin tam olarak YYYY-MM-DD olmasını sağla.
    if parsed_date.isoformat() != value:
        raise QueryParserError(
            f"{field_name} YYYY-MM-DD biçiminde olmalıdır."
        )

    return value


def parse_query_response(response: str) -> dict:
    """
    Qwen3 yanıtını ayrıştırır ve arama filtrelerini doğrular.

    Returns:
        dict: Doğrulanmış arama filtreleri.
    """

    data = _extract_json(response)

    if set(data.keys()) != {"filters"}:
        raise QueryParserError(
            "JSON yalnızca filters alanını içermelidir."
        )

    filters = data["filters"]

    if not isinstance(filters, dict):
        raise QueryParserError(
            "filters alanı bir nesne olmalıdır."
        )

    expected_fields = {
        "category",
        "tags",
        "date_from",
        "date_to",
    }

    if set(filters.keys()) != expected_fields:
        raise QueryParserError(
            "Filtre alanları eksik veya beklenmeyen alan içeriyor."
        )

    # Kategori kontrolü
    category = filters["category"]

    if category is not None:
        if (
            not isinstance(category, str)
            or category not in ALLOWED_CATEGORIES
        ):
            raise QueryParserError(
                f"Geçersiz kategori: {category}"
            )

    # Etiket kontrolü
    tags = filters["tags"]

    if not isinstance(tags, list):
        raise QueryParserError(
            "tags alanı bir liste olmalıdır."
        )

    normalized_tags = []

    for tag in tags:
        if not isinstance(tag, str) or not tag.strip():
            raise QueryParserError(
                "Etiketler boş olmayan metinlerden oluşmalıdır."
            )

        normalized_tag = tag.strip().casefold()

        if normalized_tag not in normalized_tags:
            normalized_tags.append(normalized_tag)

    # Tarih kontrolü
    date_from = _validate_date(
        filters["date_from"],
        "date_from",
    )

    date_to = _validate_date(
        filters["date_to"],
        "date_to",
    )

    if date_from and date_to and date_from > date_to:
        raise QueryParserError(
            "Başlangıç tarihi bitiş tarihinden sonra olamaz."
        )

    return {
        "category": category,
        "tags": normalized_tags,
        "date_from": date_from,
        "date_to": date_to,
    }
