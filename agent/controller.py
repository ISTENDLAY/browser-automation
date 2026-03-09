"""Agent Controller — configures and runs the browser-use agent."""

from __future__ import annotations

import asyncio
from pathlib import Path

from browser_use import Agent, BrowserSession, ChatOpenAI
from browser_use.agent.views import AgentHistoryList

from agent.prompts import SYSTEM_PROMPT
from agent.tools import create_controller
from config import Config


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

    async def _ensure_browser(self) -> BrowserSession:
        if self._browser_session is None:
            data_dir = Path(self._config.browser_data_dir)
            data_dir.mkdir(parents=True, exist_ok=True)
            self._browser_session = BrowserSession(
                user_data_dir=str(data_dir),
                headless=self._config.headless,
            )
        return self._browser_session

    async def run(self, task: str) -> str:
        """Execute *task* and return the final result text."""
        session = await self._ensure_browser()
        agent = Agent(
            task=task,
            llm=self._llm,
            browser_session=session,
            controller=self._controller,
            extend_system_message=SYSTEM_PROMPT,
        )
        history: AgentHistoryList = await agent.run(
            max_steps=self._config.max_steps,
        )
        return history.final_result() or ""

    async def close(self) -> None:
        if self._browser_session is not None:
            await self._browser_session.stop()
            self._browser_session = None

    def run_sync(self, task: str) -> str:
        """Synchronous convenience wrapper around :meth:`run`."""
        return asyncio.run(self._run_and_close(task))

    async def _run_and_close(self, task: str) -> str:
        try:
            return await self.run(task)
        finally:
            await self.close()
