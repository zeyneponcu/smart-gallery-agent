
import base64
from io import BytesIO
from pathlib import Path

import streamlit.components.v1 as components
from PIL import Image, ImageOps


_component = components.declare_component(
    "photo_grid",
    path=str(Path(__file__).parent)
)


def prepare_photo_payload(photos: list[dict]) -> list[dict]:
    """Fotoğrafları özel bileşene aktarılabilecek küçük önizlemelere dönüştürür."""

    photo_payload = []

    for photo in photos:
        image_path = Path(photo["file_path"])
        image_url = ""

        if image_path.is_file():
            try:
                with Image.open(image_path) as image:
                    image = ImageOps.exif_transpose(image)
                    image.thumbnail((360, 360))

                    if image.mode != "RGB":
                        image = image.convert("RGB")

                    buffer = BytesIO()
                    image.save(
                        buffer,
                        format="JPEG",
                        quality=75,
                        optimize=True
                    )

                    encoded_image = base64.b64encode(
                        buffer.getvalue()
                    ).decode("utf-8")

                    image_url = (
                        f"data:image/jpeg;base64,{encoded_image}"
                    )

            except (OSError, ValueError):
                pass

        photo_payload.append({
            "id": photo["id"],
            "name": photo["file_name"],
            "url": image_url
        })

    return photo_payload


def render_photo_grid(
    photos: list[dict],
    multi_select_mode: bool = False,
    selected_ids: list[int] | None = None,
    key: str | None = None
):
    """Fotoğraf gridini gösterir ve tıklama olaylarını döndürür."""

    photo_payload = prepare_photo_payload(photos)

    return _component(
        photos=photo_payload,
        multi_select_mode=multi_select_mode,
        selected_ids=selected_ids or [],
        default=None,
        key=key
    )
