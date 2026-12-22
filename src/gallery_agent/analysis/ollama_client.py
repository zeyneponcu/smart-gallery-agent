
"""
Ollama yerel API'si ile iletişim kurar.
Görsel ve prompt bilgilerini modele gönderir.
"""

import base64
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class OllamaClientError(Exception):
    """Ollama iletişimi veya model yanıtı sırasında oluşan hatalar."""


class OllamaClient:
    def __init__(
        self,
        model="gemma3:4b",
        base_url="http://localhost:11434",
        timeout=180,
        num_ctx=4096,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.num_ctx = num_ctx

    def generate(self, image_path: str | Path, prompt: str) -> str:
        """
        Görseli ve prompt'u Ollama'ya gönderir.

        Returns:
            str: Modelin ürettiği ham metin yanıtı.
        """

        image_path = Path(image_path)

        if not image_path.is_file():
            raise FileNotFoundError(
                f"Görsel dosyası bulunamadı: {image_path}"
            )

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt boş olamaz.")

        try:
            image_bytes = image_path.read_bytes()
        except OSError as error:
            raise OllamaClientError(
                f"Görsel okunamadı: {error}"
            ) from error

        image_base64 = base64.b64encode(
            image_bytes
        ).decode("utf-8")

        payload = {
            "model": self.model,
            "prompt": prompt,
            "images": [image_base64],
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.1,
                "num_ctx": self.num_ctx,
            },
        }

        request = Request(
            url=f"{self.base_url}/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            },
            method="POST",
        )

        try:
            with urlopen(
                request,
                timeout=self.timeout
            ) as response:
                response_data = json.loads(
                    response.read().decode("utf-8")
                )

        except HTTPError as error:
            detail = error.read().decode(
                "utf-8",
                errors="replace"
            )

            raise OllamaClientError(
                f"Ollama API HTTP hatası ({error.code}): {detail}"
            ) from error

        except URLError as error:
            raise OllamaClientError(
                "Ollama sunucusuna bağlanılamadı. "
                "Ollama'nın çalıştığını kontrol edin. "
                f"Detay: {error.reason}"
            ) from error

        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise OllamaClientError(
                "Ollama geçerli bir API yanıtı döndürmedi."
            ) from error

        model_response = response_data.get("response")

        if not isinstance(model_response, str) or not model_response.strip():
            raise OllamaClientError(
                "Model boş veya geçersiz bir yanıt döndürdü."
            )

        return model_response
