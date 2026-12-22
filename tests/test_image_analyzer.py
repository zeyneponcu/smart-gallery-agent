
import json

import pytest

from gallery_agent.analysis.image_analyzer import analyze_image
from gallery_agent.analysis.response_parser import AnalysisParseError
from gallery_agent.database import repository


class FakeOllamaClient:
    """Gerçek Ollama bağlantısı kurmadan model yanıtını taklit eder."""

    model = "fake-gemma3:4b"

    def __init__(self, response):
        self.response = response
        self.call_count = 0
        self.received_image_path = None
        self.received_prompt = None

    def generate(self, image_path, prompt):
        self.call_count += 1
        self.received_image_path = image_path
        self.received_prompt = prompt

        return self.response


@pytest.fixture
def image_id(db_connection):
    """Test veritabanına örnek bir fotoğraf ekler."""

    return repository.add_image(
        connection=db_connection,
        file_path="C:/test/photo.jpg",
        file_name="photo.jpg",
        file_size=500000,
        extension=".jpg",
        width=1920,
        height=1080
    )


def create_analysis_response():
    """Modelin döndüreceği örnek analiz yanıtını oluşturur."""

    return {
        "category_code": "nature",
        "description": "Göl kenarında doğal manzara.",
        "scene": "Göl",
        "objects": ["ağaç", "göl", "dağ"],
        "activities": ["yürüyüş"],
        "colors": ["mavi", "yeşil"],
        "tags": [
            {"name": "doğa gezisi", "category": "activity"},
            {"name": "göl", "category": "scene"},
            {"name": "ağaç", "category": "object"}
        ]
    }


def test_analyze_image_saves_analysis(db_connection, image_id):
    """Analiz bilgilerinin veritabanına kaydedilmesini kontrol eder."""

    response = json.dumps(
        create_analysis_response(),
        ensure_ascii=False
    )

    client = FakeOllamaClient(response)

    result = analyze_image(
        connection=db_connection,
        image_id=image_id,
        image_path="C:/test/photo.jpg",
        client=client
    )

    saved_analysis = repository.get_image_analysis(
        db_connection,
        image_id
    )

    assert saved_analysis is not None
    assert saved_analysis["category_code"] == "nature"
    assert saved_analysis["description"] == "Göl kenarında doğal manzara."
    assert saved_analysis["scene"] == "Göl"
    assert saved_analysis["model_name"] == "fake-gemma3:4b"

    assert json.loads(saved_analysis["objects_json"]) == [
        "ağaç", "göl", "dağ"
    ]

    assert json.loads(saved_analysis["activities_json"]) == ["yürüyüş"]
    assert json.loads(saved_analysis["colors_json"]) == ["mavi", "yeşil"]

    assert result["category_code"] == "nature"
    assert client.call_count == 1


def test_analyze_image_saves_ai_tags(db_connection, image_id):
    """AI etiketlerinin oluşturulup fotoğrafa bağlanmasını kontrol eder."""

    response = json.dumps(
        create_analysis_response(),
        ensure_ascii=False
    )

    client = FakeOllamaClient(response)

    analyze_image(
        db_connection,
        image_id,
        "C:/test/photo.jpg",
        client
    )

    tags = repository.get_image_tags(
        db_connection,
        image_id
    )

    assert len(tags) == 3
    assert all(tag["source"] == "ai" for tag in tags)

    tag_names = {tag["name"] for tag in tags}

    assert tag_names == {"doğa gezisi", "göl", "ağaç"}


def test_analyze_image_preserves_user_tags(db_connection, image_id):
    """Yeni analiz sırasında kullanıcı etiketlerinin korunduğunu kontrol eder."""

    user_tag_id = repository.add_tag(
        db_connection,
        name="favorilerim",
        category="topic"
    )

    repository.add_tag_to_image(
        db_connection,
        image_id,
        user_tag_id,
        source="user"
    )

    response = json.dumps(
        create_analysis_response(),
        ensure_ascii=False
    )

    client = FakeOllamaClient(response)

    analyze_image(
        db_connection,
        image_id,
        "C:/test/photo.jpg",
        client
    )

    tags = repository.get_image_tags(
        db_connection,
        image_id
    )

    user_tags = [
        tag for tag in tags
        if tag["source"] == "user"
    ]

    ai_tags = [
        tag for tag in tags
        if tag["source"] == "ai"
    ]

    assert len(user_tags) == 1
    assert user_tags[0]["name"] == "favorilerim"
    assert len(ai_tags) == 3


def test_reanalysis_replaces_old_ai_tags(db_connection, image_id):
    """Tekrar analizde eski AI etiketlerinin yenileriyle değişmesini kontrol eder."""

    first_response = json.dumps(
        create_analysis_response(),
        ensure_ascii=False
    )

    first_client = FakeOllamaClient(first_response)

    analyze_image(
        db_connection,
        image_id,
        "C:/test/photo.jpg",
        first_client
    )

    second_data = create_analysis_response()
    second_data["tags"] = [
        {"name": "orman", "category": "scene"}
    ]

    second_response = json.dumps(
        second_data,
        ensure_ascii=False
    )

    second_client = FakeOllamaClient(second_response)

    analyze_image(
        db_connection,
        image_id,
        "C:/test/photo.jpg",
        second_client
    )

    tags = repository.get_image_tags(
        db_connection,
        image_id
    )

    ai_tag_names = {
        tag["name"]
        for tag in tags
        if tag["source"] == "ai"
    }

    assert ai_tag_names == {"orman"}


def test_invalid_response_does_not_save_analysis(db_connection, image_id):
    """Geçersiz model yanıtının analiz kaydı oluşturmamasını kontrol eder."""

    client = FakeOllamaClient("Bu geçerli bir JSON yanıtı değil.")

    with pytest.raises(AnalysisParseError):
        analyze_image(
            db_connection,
            image_id,
            "C:/test/photo.jpg",
            client
        )

    saved_analysis = repository.get_image_analysis(
        db_connection,
        image_id
    )

    assert saved_analysis is None


def test_existing_tags_are_reused(db_connection, image_id):
    """Mevcut etiketlerin tekrar oluşturulmadığını kontrol eder."""

    tag_id = repository.add_tag(
        db_connection,
        name="doğa gezisi",
        category="activity"
    )

    response = json.dumps(
        create_analysis_response(),
        ensure_ascii=False
    )

    client = FakeOllamaClient(response)

    analyze_image(
        db_connection,
        image_id,
        "C:/test/photo.jpg",
        client
    )

    saved_tag = db_connection.execute(
        """
        SELECT id FROM tags
        WHERE name = ? AND category = ?
        """,
        ("doğa gezisi", "activity")
    ).fetchone()

    assert saved_tag["id"] == tag_id

    count = db_connection.execute(
        """
        SELECT COUNT(*) FROM tags
        WHERE name = ? AND category = ?
        """,
        ("doğa gezisi", "activity")
    ).fetchone()[0]

    assert count == 1
