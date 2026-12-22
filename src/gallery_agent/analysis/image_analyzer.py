
"""
Görsellerin yapay zekâ ile analiz edilmesini ve sonuçların
SQLite veritabanına kaydedilmesini yönetir.
"""

import json
from pathlib import Path

from gallery_agent.analysis.ollama_client import OllamaClient
from gallery_agent.analysis.prompt import ANALYSIS_PROMPT
from gallery_agent.analysis.response_parser import parse_analysis_response
from gallery_agent.database import repository


def analyze_image(
    connection,
    image_id: int,
    image_path: str | Path,
    client: OllamaClient | None = None,
) -> dict:
    """
    Bir görseli analiz eder ve sonuçlarını veritabanına kaydeder.

    Args:
        connection: Açık SQLite bağlantısı.
        image_id: Veritabanındaki görselin ID değeri.
        image_path: Analiz edilecek görselin dosya yolu.
        client: İsteğe bağlı Ollama istemcisi.

    Returns:
        dict: Ayrıştırılmış ve doğrulanmış analiz sonucu.
    """

    # İstemci dışarıdan verilmediyse varsayılan istemciyi oluştur.
    if client is None:
        client = OllamaClient()

    image_path = Path(image_path)

    # 1. Görseli modele gönder ve ham yanıtı al.
    raw_response = client.generate(
        image_path=image_path,
        prompt=ANALYSIS_PROMPT
    )

    # 2. Model yanıtını ayrıştır ve doğrula.
    analysis = parse_analysis_response(raw_response)

    # 3. Liste alanlarını JSON metnine dönüştür.
    objects_json = json.dumps(
        analysis["objects"],
        ensure_ascii=False
    )

    activities_json = json.dumps(
        analysis["activities"],
        ensure_ascii=False
    )

    colors_json = json.dumps(
        analysis["colors"],
        ensure_ascii=False
    )

    # 4. Ana analiz bilgilerini veritabanına kaydet.
    repository.save_image_analysis(
        connection=connection,
        image_id=image_id,
        description=analysis["description"],
        scene=analysis["scene"],
        objects_json=objects_json,
        activities_json=activities_json,
        colors_json=colors_json,
        category_code=analysis["category_code"],
        model_name=client.model
    )

    # 5. Modelin ürettiği etiketleri oluştur veya mevcutları bul.
    ai_tag_ids = []

    for tag in analysis["tags"]:
        tag_id = repository.add_tag(
            connection=connection,
            name=tag["name"],
            category=tag["category"]
        )

        ai_tag_ids.append(tag_id)

    # 6. Fotoğrafın AI etiketlerini güncelle.
    repository.replace_ai_tags_for_image(
        connection=connection,
        image_id=image_id,
        tag_ids=ai_tag_ids
    )

    return analysis
