import pytest

from security_review_agent.review_service import ReviewService


@pytest.mark.asyncio
async def test_formats_deterministic_findings() -> None:
    result = await ReviewService().review(
        'statement.executeQuery("SELECT * FROM users " + input);'
    )

    assert "[HIGH] JAVA-SQLI-001 (línea 1)" in result
    assert "PreparedStatement" in result


@pytest.mark.asyncio
async def test_reports_when_no_rules_match() -> None:
    result = await ReviewService().review("class Safe {}")

    assert result == "No se detectaron problemas de seguridad con las reglas actuales."


@pytest.mark.asyncio
async def test_appends_optional_llm_notes() -> None:
    class FakeReviewer:
        async def review(self, code: str) -> str:
            assert code == "class Safe {}"
            return "Revisar el límite de confianza."

    result = await ReviewService(llm_reviewer=FakeReviewer()).review("class Safe {}")

    assert "Observaciones complementarias (LLM)" in result
    assert "Revisar el límite de confianza." in result
