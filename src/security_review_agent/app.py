import os

from starlette.applications import Starlette

from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill

from security_review_agent.executor import SecurityReviewAgentExecutor
from security_review_agent.review_service import ReviewService


def create_agent_card(host: str = "localhost", port: int = 8083) -> AgentCard:
    skill = AgentSkill(
        id="java_security_review",
        name="Java Security Review",
        description=(
            "Identifica riesgos de seguridad en fragmentos de código Java "
            "mediante reglas deterministas."
        ),
        tags=["java", "security", "code-review"],
        examples=["Revisar este fragmento Java en busca de riesgos de seguridad."],
    )
    return AgentCard(
        name="Security Review Agent",
        description="Agente A2A para revisión de seguridad de código Java.",
        version="0.2.0",
        supported_interfaces=[
            AgentInterface(
                url=f"http://{host}:{port}/a2a",
                protocol_binding="JSONRPC",
                protocol_version="1.0",
            )
        ],
        capabilities=AgentCapabilities(streaming=False),
        default_input_modes=["text"],
        default_output_modes=["text"],
        skills=[skill],
    )


def create_app():
    llm_reviewer = None
    if os.getenv("SECURITY_REVIEW_LLM_ENABLED", "").lower() == "true":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is required when SECURITY_REVIEW_LLM_ENABLED=true."
            )
        from security_review_agent.llm import OpenAIReviewer

        llm_reviewer = OpenAIReviewer(
            api_key=api_key,
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        )

    card = create_agent_card()
    request_handler = DefaultRequestHandler(
        agent_executor=SecurityReviewAgentExecutor(
            ReviewService(llm_reviewer=llm_reviewer)
        ),
        task_store=InMemoryTaskStore(),
        agent_card=card,
    )
    routes = create_agent_card_routes(card, card_url="/a2a/card") + create_jsonrpc_routes(
        request_handler, rpc_url="/a2a"
    )
    return Starlette(routes=routes)
