"""Shared Ollama access for every agent.

Keeping the LLM calls in one place means the model name, error handling
and JSON parsing behave identically across all five agents, and the
workflow can be unit-tested by mocking a single function.
"""

import json
import os
import re

try:  # The package is only needed when a workflow actually runs.
    import ollama
except ImportError:  # pragma: no cover - exercised only without the package
    ollama = None


DEFAULT_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:7b")
OLLAMA_HOST = os.environ.get("OLLAMA_HOST")  # e.g. http://localhost:11434


class LLMError(RuntimeError):
    """Raised with a user-readable message when the LLM cannot be used."""


def _client():
    if ollama is None:
        raise LLMError(
            "The 'ollama' Python package is not installed. "
            "Run: pip install -r requirements.txt"
        )
    if OLLAMA_HOST:
        return ollama.Client(host=OLLAMA_HOST)
    return ollama


def _content(response):
    """Extract message text from dict-style and object-style responses."""
    if isinstance(response, dict):
        message = response.get("message") or {}
        if isinstance(message, dict):
            return message.get("content", "") or ""
        return getattr(message, "content", "") or ""
    message = getattr(response, "message", None)
    return getattr(message, "content", "") or ""


def chat(prompt, model=None, json_mode=False, max_tokens=900, temperature=0.3):
    """Send one prompt to Ollama and return the reply text.

    max_tokens caps generation length and num_ctx keeps the context window
    small; together they are the difference between a ~5 minute run and a
    ~30 minute run on a laptop CPU/GPU.
    """
    model = model or DEFAULT_MODEL
    kwargs = {
        "options": {
            "num_predict": max_tokens,
            "num_ctx": 4096,
            "temperature": temperature,
        }
    }
    if json_mode:
        kwargs["format"] = "json"
    try:
        response = _client().chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            **kwargs,
        )
    except LLMError:
        raise
    except Exception as exc:  # connection refused, model missing, timeout...
        raise LLMError(
            f"Could not reach Ollama model '{model}'. Make sure Ollama is "
            f"running and the model is downloaded "
            f"(ollama pull {model}). Original error: {exc}"
        ) from exc
    text = _content(response).strip()
    if not text:
        raise LLMError(f"Ollama model '{model}' returned an empty response.")
    return text


def extract_json(text):
    """Parse JSON from an LLM reply, tolerating code fences and prose."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start, end = cleaned.find("{"), cleaned.rfind("}")
        if start != -1 and end > start:
            return json.loads(cleaned[start:end + 1])
        raise


def chat_json(prompt, model=None, max_tokens=700):
    """Ask for JSON, retrying once with a repair prompt if parsing fails."""
    text = chat(prompt, model=model, json_mode=True,
                max_tokens=max_tokens, temperature=0.1)
    try:
        result = extract_json(text)
    except (json.JSONDecodeError, ValueError):
        repair = (
            "Convert the following text into a single valid JSON object. "
            "Return only JSON, with no explanation or code fences.\n\n"
            f"{text}"
        )
        try:
            result = extract_json(chat(repair, model=model, json_mode=True,
                                   max_tokens=max_tokens, temperature=0.1))
        except (json.JSONDecodeError, ValueError) as exc:
            raise LLMError(
                "The model did not return valid JSON, even after a retry. "
                "Please run the workflow again."
            ) from exc
    if not isinstance(result, dict):
        raise LLMError("The model returned JSON that was not an object.")
    return result


def check_ollama(model=None):
    """Return (ok, message) describing whether Ollama and the model are ready."""
    model = model or DEFAULT_MODEL
    if ollama is None:
        return False, "Ollama package not installed (pip install -r requirements.txt)"
    try:
        listing = _client().list()
    except Exception as exc:
        return False, f"Ollama is not reachable. Start Ollama and retry. ({exc})"
    models = listing.get("models", []) if isinstance(listing, dict) \
        else getattr(listing, "models", [])
    names = []
    for entry in models or []:
        if isinstance(entry, dict):
            names.append(entry.get("model") or entry.get("name") or "")
        else:
            names.append(getattr(entry, "model", "") or getattr(entry, "name", ""))
    if model in names or f"{model}:latest" in names:
        return True, f"Ollama ready - model '{model}' available"
    return False, f"Model '{model}' not downloaded yet. Run: ollama pull {model}"


def as_list(value):
    """Normalise an LLM field that should be a list of strings."""
    if value is None:
        return []
    if isinstance(value, list):
        return [item if isinstance(item, str) else json.dumps(item)
                for item in value]
    return [str(value)]


def as_bool(value):
    """Normalise an LLM boolean that may arrive as a string."""
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "passed", "pass"}
    return bool(value)
