from typing import Protocol

from security_review_agent.rules import scan_java_code


class LLMReviewer(Protocol):
    async def review(self, code: str) -> str: ...


class ReviewService:
    def __init__(self, llm_reviewer: LLMReviewer | None = None) -> None:
        self._llm_reviewer = llm_reviewer

    async def review(self, code: str) -> str:
        findings = scan_java_code(code)
        if findings:
            result = "\n".join(finding.format() for finding in findings)
        else:
            result = "No se detectaron problemas de seguridad con las reglas actuales."

        if self._llm_reviewer is not None:
            notes = await self._llm_reviewer.review(code)
            result += f"\n\nObservaciones complementarias (LLM):\n{notes}"
        return result
