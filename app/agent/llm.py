
import httpx

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:1b"


def generate_response(prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0,
            "seed": 42,
            "num_predict": 500
        }
    }

    try:
        response = httpx.post(
            OLLAMA_URL,
            json=payload,
            timeout=180.0
        )

        response.raise_for_status()

        data = response.json()

        return data["response"].strip()

    except httpx.HTTPError as e:
        raise RuntimeError(
            f"Failed to communicate with Ollama: {e}"
        ) from e
