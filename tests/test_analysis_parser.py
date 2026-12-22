
import json

import pytest

from gallery_agent.analysis.response_parser import (
    AnalysisParseError,
    parse_analysis_response,
)


def create_valid_response():
    """Testlerde kullanılacak geçerli örnek yanıtı oluşturur."""
    return {
        "category_code": "nature",
        "description": "Göl manzarası",
        "scene": "Göl kenarı",
        "objects": ["ağaç", "göl"],
        "activities": ["yürüyüş"],
        "colors": ["mavi", "yeşil"],
        "tags": [
            {"name": "doğa gezisi", "category": "activity"},
            {"name": "göl", "category": "scene"},
        ],
    }


def test_parse_valid_json():
    """Geçerli JSON yanıtının doğru ayrıştırıldığını kontrol eder."""
    response = json.dumps(create_valid_response(), ensure_ascii=False)

    result = parse_analysis_response(response)

    assert result["category_code"] == "nature"
    assert result["description"] == "Göl manzarası"
    assert result["objects"] == ["ağaç", "göl"]
    assert len(result["tags"]) == 2


def test_parse_markdown_json():
    """Markdown kod bloğu içindeki JSON'un ayrıştırılmasını kontrol eder."""
    data = create_valid_response()
    response = f"```json\n{json.dumps(data, ensure_ascii=False)}\n```"

    result = parse_analysis_response(response)

    assert result["category_code"] == "nature"


def test_parse_json_with_extra_text():
    """JSON öncesinde ve sonrasında açıklama bulunmasını kontrol eder."""
    data = create_valid_response()
    response = (
        "İşte analiz sonucu:\n"
        + json.dumps(data, ensure_ascii=False)
        + "\nAnaliz tamamlandı."
    )

    result = parse_analysis_response(response)

    assert result["description"] == "Göl manzarası"


def test_invalid_json_raises_error():
    """Bozuk JSON içeriğinin hata oluşturmasını kontrol eder."""
    response = '{"category_code": "nature", "description": }'

    with pytest.raises(AnalysisParseError):
        parse_analysis_response(response)


def test_missing_json_raises_error():
    """JSON içermeyen yanıtın hata oluşturmasını kontrol eder."""
    with pytest.raises(AnalysisParseError):
        parse_analysis_response("Bu bir JSON yanıtı değildir.")


def test_invalid_category_defaults_to_other():
    """Geçersiz kategori kodunun other olarak değiştirilmesini kontrol eder."""
    data = create_valid_response()
    data["category_code"] = "unknown_category"

    response = json.dumps(data, ensure_ascii=False)
    result = parse_analysis_response(response)

    assert result["category_code"] == "other"


def test_invalid_field_types_are_normalized():
    """Hatalı alan türlerinin güvenli varsayılanlara dönüştürülmesini kontrol eder."""
    data = create_valid_response()
    data["description"] = 123
    data["scene"] = None
    data["objects"] = "ağaç"
    data["activities"] = None
    data["colors"] = 123
    data["tags"] = "etiket"

    response = json.dumps(data, ensure_ascii=False)
    result = parse_analysis_response(response)

    assert result["description"] == ""
    assert result["scene"] == ""
    assert result["objects"] == []
    assert result["activities"] == []
    assert result["colors"] == []
    assert result["tags"] == []


def test_duplicate_list_items_are_removed():
    """Tekrarlanan nesne, aktivite ve renklerin temizlenmesini kontrol eder."""
    data = create_valid_response()
    data["objects"] = ["ağaç", "AĞAÇ", "göl", "ağaç"]

    response = json.dumps(data, ensure_ascii=False)
    result = parse_analysis_response(response)

    assert result["objects"] == ["ağaç", "göl"]


def test_invalid_tag_categories_are_removed():
    """İzin verilmeyen etiket kategorilerinin silinmesini kontrol eder."""
    data = create_valid_response()
    data["tags"] = [
        {"name": "göl", "category": "scene"},
        {"name": "bilinmeyen", "category": "invalid"},
        {"name": "ağaç", "category": "object"},
    ]

    response = json.dumps(data, ensure_ascii=False)
    result = parse_analysis_response(response)

    assert len(result["tags"]) == 2
    assert all(
        tag["category"] in {"object", "scene", "activity", "topic"}
        for tag in result["tags"]
    )


def test_duplicate_tags_are_removed():
    """Aynı isim ve kategorideki etiketlerin tekilleştirilmesini kontrol eder."""
    data = create_valid_response()
    data["tags"] = [
        {"name": "Doğa gezisi", "category": "activity"},
        {"name": "doğa gezisi", "category": "activity"},
        {"name": "Göl", "category": "scene"},
    ]

    response = json.dumps(data, ensure_ascii=False)
    result = parse_analysis_response(response)

    assert len(result["tags"]) == 2


def test_tag_and_color_limits_are_applied():
    """Etiket sayısının 8, renk sayısının 5 ile sınırlandırıldığını kontrol eder."""
    data = create_valid_response()
    data["colors"] = [
        "mavi", "yeşil", "beyaz", "siyah", "kahverengi", "kırmızı"
    ]
    data["tags"] = [
        {"name": f"etiket {i}", "category": "topic"}
        for i in range(10)
    ]

    response = json.dumps(data, ensure_ascii=False)
    result = parse_analysis_response(response)

    assert len(result["colors"]) == 5
    assert len(result["tags"]) == 8
