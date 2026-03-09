"""Browser AI Agent — CLI entry point."""

from __future__ import annotations

import asyncio
import sys

from agent.controller import AgentController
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
        print(f"\nError: {exc}", file=sys.stderr)


async def _main_loop() -> None:
    config = Config()
    config.validate()

    controller = AgentController(config)

    try:
        while True:
            try:
                task = input('\nEnter task (or "quit" to exit):\n> ').strip()
            except (KeyboardInterrupt, EOFError):
                print("\nBye!")
                break

            if not task:
                continue
            if task.lower() == "quit":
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
