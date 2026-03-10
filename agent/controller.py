"""Agent Controller — configures and runs the browser-use agent."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from pathlib import Path

from browser_use import Agent, BrowserSession, ChatOpenAI
from browser_use.agent.views import AgentHistoryList

from agent.models import StepRecord, StepStatus, TaskExecution, TaskStatus
from agent.prompts import SYSTEM_PROMPT
from agent.tools import create_controller
from config import Config

logger = logging.getLogger(__name__)


class AgentController:
    """Thin wrapper around browser-use Agent that wires up config, browser
    session, and LLM into a single ``run`` call."""

    def __init__(self, config: Config) -> None:
        self._config = config
        self._llm = ChatOpenAI(
            model=config.model,
            api_key=config.openai_api_key,
        )
        self._controller = create_controller(config)
        self._browser_session: BrowserSession | None = None
        self._session_owner = True

    def _create_browser_session(self) -> BrowserSession:
        data_dir = Path(self._config.browser_data_dir)
        data_dir.mkdir(parents=True, exist_ok=True)
        return BrowserSession(
            user_data_dir=str(data_dir),
            headless=self._config.headless,
            keep_alive=True,
        )

    async def run(
        self,
        task: str,
        on_step: Callable[[StepRecord], None] | None = None,
    ) -> tuple[str, TaskExecution]:
        """Execute *task* with retry logic. Returns ``(result_text, execution)``."""
        execution = TaskExecution(task=task, status=TaskStatus.EXECUTING)
        step_counter = 0

        def _step_callback(state, agent_output, step_number):
            nonlocal step_counter
            step_counter += 1
            desc = ""
            actions: list[str] = []
            if agent_output and agent_output.action:
                for act in agent_output.action:
                    actions.append(str(act))
                desc = actions[0] if actions else "step"
            if agent_output and agent_output.current_state:
                thought = getattr(agent_output.current_state, "next_goal", None)
                if thought:
                    desc = str(thought)
            record = StepRecord(
                step_number=step_counter,
                description=desc,
                actions=actions,
                status=StepStatus.SUCCESS,
            )
            execution.steps.append(record)
            if on_step:
                on_step(record)

        last_error: Exception | None = None
        for attempt in range(1, self._config.max_retries + 1):
            try:
                if self._browser_session is None:
                    self._browser_session = self._create_browser_session()
                agent = Agent(
                    task=task,
                    llm=self._llm,
                    browser_session=self._browser_session,
                    controller=self._controller,
                    extend_system_message=SYSTEM_PROMPT,
                    register_new_step_callback=_step_callback,
                    use_vision=self._config.use_vision,
                    flash_mode=self._config.flash_mode,
                    max_actions_per_step=self._config.max_actions_per_step,
                )
                history: AgentHistoryList = await agent.run(
                    max_steps=self._config.max_steps,
                )
                execution.complete()
                return history.final_result() or "", execution
            except KeyboardInterrupt:
                raise
            except Exception as exc:
                last_error = exc
                if attempt < self._config.max_retries:
                    logger.warning(
                        "Attempt %d/%d failed: %s — retrying…",
                        attempt, self._config.max_retries, exc,
                    )
                    continue
        execution.fail()
        raise last_error  # type: ignore[misc]

    async def close(self) -> None:
        if self._browser_session is not None:
            await self._browser_session.stop()
            self._browser_session = None

    def run_sync(self, task: str) -> tuple[str, TaskExecution]:
        """Synchronous convenience wrapper around :meth:`run`."""
        return asyncio.run(self._run_and_close(task))

    async def _run_and_close(self, task: str) -> tuple[str, TaskExecution]:
        try:
            return await self.run(task)
        finally:
            await self.close()
