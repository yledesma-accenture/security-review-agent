from openai import AsyncOpenAI


class OpenAIReviewer:
    """Optional reviewer that returns supplementary, non-deterministic notes."""

    def __init__(self, api_key: str, model: str) -> None:
        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    async def review(self, code: str) -> str:
        response = await self._client.chat.completions.create(
            model=self._model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Eres un revisor de seguridad de código Java. "
                        "Devuelve observaciones breves en español, solo si "
                        "identificas riesgos que no dependan de suposiciones. "
                        "No afirmes que el código es seguro."
                    ),
                },
                {"role": "user", "content": code},
            ],
            max_tokens=500,
        )
        content = response.choices[0].message.content
        return content.strip() if content else "Sin observaciones adicionales."
