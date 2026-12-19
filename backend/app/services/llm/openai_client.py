from openai import OpenAI

from app.core.config import get_settings
from app.core.exceptions import ProcessingError


def get_openai_client() -> OpenAI:
    settings = get_settings()
    if not settings.openai_api_key or settings.openai_api_key.startswith("sk-your"):
        raise ProcessingError("OpenAI API key is not configured")
    return OpenAI(api_key=settings.openai_api_key)


def chat_json(*, model: str, system: str, user: str) -> str:
    """Call chat completions and return the raw JSON string from the model."""
    client = get_openai_client()
    try:
        response = client.chat.completions.create(
            model=model,
            response_format={"type": "json_object"},
            temperature=0,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
    except Exception as exc:
        raise ProcessingError(
            "OpenAI request failed",
            details={"reason": str(exc)},
        ) from exc

    content = response.choices[0].message.content
    if not content:
        raise ProcessingError("OpenAI returned an empty response")
    return content
