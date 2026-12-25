
"""
Qwen3 yerel API'si ile iletişim kurar.
Doğal dil arama isteklerini modele gönderir.
"""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class QueryInterpreterError(Exception):
    """Qwen3 iletişimi veya model yanıtı sırasında oluşan hatalar."""


class QueryInterpreter:

    def __init__(
        self,
        model="qwen3:4b",
        base_url="http://localhost:11434",
        timeout=120,
        num_ctx=2048,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.num_ctx = num_ctx

    def generate(self, prompt: str) -> str:
        """
        Prompt'u Qwen3 modeline gönderir.

        Returns:
            str: Modelin ürettiği ham metin yanıtı.
        """

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt boş olamaz.")

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "think": False,
            "options": {
            "temperature": 0.6,
            "top_p": 0.95,
            "top_k": 20,
            "repeat_penalty": 1.0,
            "num_ctx": 2048,
            "num_predict": 1024,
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

            raise QueryInterpreterError(
                f"Ollama API HTTP hatası ({error.code}): {detail}"
            ) from error

        except URLError as error:
            raise QueryInterpreterError(
                "Ollama sunucusuna bağlanılamadı. "
                "Ollama'nın çalıştığını kontrol edin. "
                f"Detay: {error.reason}"
            ) from error

        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise QueryInterpreterError(
                "Ollama geçerli bir API yanıtı döndürmedi."
            ) from error

        model_response = response_data.get("response")

        if (
            not isinstance(model_response, str)
            or not model_response.strip()
        ):
            raise QueryInterpreterError(
                "Model boş veya geçersiz bir yanıt döndürdü."
            )

        return model_response
