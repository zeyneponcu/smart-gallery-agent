
"""
Gemma tarafından üretilen analiz yanıtlarını ayrıştırır ve doğrular.
"""

import json
import re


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
    "other"
}

ALLOWED_TAG_CATEGORIES = {
    "object",
    "scene",
    "activity",
    "topic"
}


class AnalysisParseError(Exception):
    """Model yanıtı geçerli bir analiz olarak ayrıştırılamadığında oluşur."""


def _extract_json(text: str) -> str:
    """
    Model yanıtından JSON nesnesini çıkarır.

    Markdown kod blokları veya JSON öncesi/sonrası açıklamalar
    bulunması durumunda ilk JSON nesnesini bulmaya çalışır.
    """

    if not isinstance(text, str) or not text.strip():
        raise AnalysisParseError("Model yanıtı boş.")

    # Markdown kod bloğu işaretlerini temizle
    cleaned_text = re.sub(
        r"```(?:json)?",
        "",
        text,
        flags=re.IGNORECASE
    ).replace("```", "").strip()

    # İlk JSON nesnesini bul
    start = cleaned_text.find("{")

    if start == -1:
        raise AnalysisParseError("Yanıtta JSON nesnesi bulunamadı.")

    # İç içe JSON nesnelerini ve string değerlerini dikkate al
    depth = 0
    in_string = False
    escaped = False

    for index in range(start, len(cleaned_text)):
        char = cleaned_text[index]

        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue

        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1

            if depth == 0:
                return cleaned_text[start:index + 1]

    raise AnalysisParseError("JSON nesnesi tamamlanmamış.")


def _normalize_string(value, default=""):
    """Metin değerlerini güvenli şekilde düzenler."""

    if not isinstance(value, str):
        return default

    return value.strip()


def _normalize_string_list(value, limit=None):
    """String listelerini doğrular ve düzenler."""

    if not isinstance(value, list):
        return []

    result = []
    seen = set()

    for item in value:
        if not isinstance(item, str):
            continue

        normalized = item.strip()

        if not normalized:
            continue

        key = normalized.casefold()

        if key in seen:
            continue

        seen.add(key)
        result.append(normalized)

        if limit is not None and len(result) >= limit:
            break

    return result


def _normalize_tags(value):
    """Etiket listesini doğrular ve standartlaştırır."""

    if not isinstance(value, list):
        return []

    result = []
    seen = set()

    for item in value:
        if not isinstance(item, dict):
            continue

        name = _normalize_string(item.get("name"))
        category = _normalize_string(item.get("category")).lower()

        if not name:
            continue

        if category not in ALLOWED_TAG_CATEGORIES:
            continue

        key = (name.casefold(), category)

        if key in seen:
            continue

        seen.add(key)

        result.append({
            "name": name,
            "category": category
        })

        if len(result) >= 8:
            break

    return result


def validate_analysis(data: dict) -> dict:
    """
    JSON sözlüğündeki alanları doğrular.

    Geçerli ve standartlaştırılmış analiz sözlüğünü döndürür.
    """

    if not isinstance(data, dict):
        raise AnalysisParseError("JSON içeriği bir nesne olmalıdır.")

    category_code = _normalize_string(
        data.get("category_code")
    ).lower()

    if category_code not in ALLOWED_CATEGORIES:
        category_code = "other"

    return {
        "category_code": category_code,
        "description": _normalize_string(
            data.get("description")
        ),
        "scene": _normalize_string(
            data.get("scene")
        ),
        "objects": _normalize_string_list(
            data.get("objects")
        ),
        "activities": _normalize_string_list(
            data.get("activities")
        ),
        "colors": _normalize_string_list(
            data.get("colors"),
            limit=5
        ),
        "tags": _normalize_tags(
            data.get("tags")
        )
    }


def parse_analysis_response(response_text: str) -> dict:
    """
    Modelin ham yanıtını ayrıştırır ve doğrular.

    Returns:
        dict: Standart analiz verisi.

    Raises:
        AnalysisParseError: Yanıt JSON olarak ayrıştırılamazsa.
    """

    json_text = _extract_json(response_text)

    try:
        data = json.loads(json_text)
    except json.JSONDecodeError as error:
        raise AnalysisParseError(
            f"JSON ayrıştırma hatası: {error}"
        ) from error

    return validate_analysis(data)
