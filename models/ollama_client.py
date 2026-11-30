import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


class OllamaClient:

    def __init__(self, base_url, model):
        self.base_url = base_url.rstrip("/")
        self.model = model

    def chat(self, messages, think=False):
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "think": think
        }

        request = Request(
            url=f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        try:
            with urlopen(request, timeout=120) as response:
                result = json.load(response)

            return result["message"]["content"]

        except HTTPError as error:
            raise RuntimeError(
                f"Ollama devolvio un error HTTP: {error.code}"
            ) from error

        except (URLError, TimeoutError) as error:
            raise RuntimeError(
                "No se pudo completar la comunicacion con Ollama."
            ) from error

        except (KeyError, ValueError) as error:
            raise RuntimeError(
                "Respuesta inesperada del modelo."
            ) from error
