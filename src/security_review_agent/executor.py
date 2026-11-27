import logging

from a2a.helpers import new_task_from_user_message, new_text_message, new_text_part
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks import TaskUpdater

from security_review_agent.review_service import ReviewService

logger = logging.getLogger(__name__)


class SecurityReviewAgentExecutor(AgentExecutor):
    def __init__(self, review_service: ReviewService) -> None:
        self._review_service = review_service

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        if context.current_task:
            task = context.current_task
        else:
            if context.message is None:
                raise ValueError("A2A request does not contain a message.")
            task = new_task_from_user_message(context.message)
            await event_queue.enqueue_event(task)

        updater = TaskUpdater(event_queue, task.id, task.context_id)
        await updater.start_work()

        try:
            code = context.get_user_input()
            if not code.strip():
                result = "No se recibió código Java para revisar."
            else:
                result = await self._review_service.review(code)

            await updater.add_artifact(parts=[new_text_part(result)])
            await updater.complete()
        except Exception as error:
            logger.exception("Security review task failed")
            await updater.failed(
                message=new_text_message(
                    f"No se pudo completar la revisión: {error}",
                    context_id=task.context_id,
                    task_id=task.id,
                )
            )

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        if context.current_task is None:
            raise ValueError("Cannot cancel a task that does not exist.")
        updater = TaskUpdater(
            event_queue, context.current_task.id, context.current_task.context_id
        )
        await updater.cancel()