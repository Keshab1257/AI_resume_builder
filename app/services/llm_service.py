import requests
import os

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434/api/generate"
)


def query_model(prompt: str, retries: int = 3, timeout: int = 120) -> str:
    """
    Sends prompt to local Ollama server and returns generated text.
    """

    payload = {
        "model": "mistral",# change to "phi" if ram is low
        "prompt": prompt,
        "stream": False
    }

    for attempt in range(retries):
        try:
            response = requests.post(
                OLLAMA_URL,
                json=payload,
                timeout=timeout
            )

            response.raise_for_status()
            result = response.json()

            return result.get("response", "").strip()

        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                "Cannot connect to Ollama. Make sure Ollama is installed and running."
            )

        except requests.exceptions.Timeout:
            print("Request timed out. Retrying...")

        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            break

    raise RuntimeError("Failed to get response from Ollama after retries.")
