import httpx
from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.settings import settings


def complete(prompt: str, *, system: str = "", temperature: float = 0) -> str:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    if settings.GEMINI_API_KEY:
        model = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash", api_key=settings.GEMINI_API_KEY, temperature=temperature
        )
        return model.invoke(messages).text

    if not settings.OPENROUTER_API_KEY:
        raise RuntimeError("Set GEMINI_API_KEY or OPENROUTER_API_KEY to generate questions.")
    response = httpx.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {settings.OPENROUTER_API_KEY}"},
        json={"model": settings.OPENROUTER_MODEL, "messages": messages, "temperature": temperature},
        timeout=90,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    if not content:
        raise ValueError("OpenRouter returned no text.")
    return content
