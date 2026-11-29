
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"


def generate_explanation(prompt: str) -> str:
    """
    Generate an explanation using the local Ollama model.
    """

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        return result.get("response", "")

    except requests.exceptions.Timeout:
        return "AI service timed out."

    except requests.exceptions.ConnectionError:
        return "Could not connect to local Ollama."

    except requests.exceptions.RequestException as error:
        return f"Ollama request failed: {error}"
