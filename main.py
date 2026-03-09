"""Browser AI Agent — CLI entry point."""

from __future__ import annotations

import asyncio
import sys

from agent.controller import AgentController
from cli.display import banner, task_failed
from cli.input import get_task
from config import Config


async def _run_task(controller: AgentController, task: str) -> None:
    try:
        result = await controller.run(task)
        if result:
            print(f"\n{result}")
        else:
            print("\nTask completed (no textual result).")
    except KeyboardInterrupt:
        print("\nInterrupted — stopping agent…")
    except Exception as exc:
        task_failed(str(exc))


async def _main_loop() -> None:
    config = Config()
    config.validate()

    banner(config.browser_data_dir, config.model)

    controller = AgentController(config)

    try:
        while True:
            task = get_task()
            if task is None:
                print("Bye!")
                break
            await _run_task(controller, task)
    finally:
        await controller.close()


def main() -> None:
    try:
        asyncio.run(_main_loop())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
