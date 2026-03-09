"""Browser AI Agent — CLI entry point."""

from __future__ import annotations

import asyncio
import signal
import sys

from agent.controller import AgentController
from agent.models import StepRecord
from cli.display import (
    banner,
    error,
    step,
    success,
    task_complete,
    task_failed,
    warning,
)
from cli.input import get_task
from config import Config


def _on_step(record: StepRecord) -> None:
    step(record.step_number, record.description)
    for a in record.actions:
        from cli.display import action

        action(a)


async def _run_task(controller: AgentController, task: str) -> None:
    try:
        result, execution = await controller.run(task, on_step=_on_step)
        task_complete(execution.total_duration, len(execution.steps))
        if result:
            print(f"\n{result}")
    except KeyboardInterrupt:
        warning("Interrupted — stopping agent…")
    except Exception as exc:
        task_failed(str(exc))


async def _main_loop() -> None:
    config = Config()
    config.validate()

    banner(config.browser_data_dir, config.model)

    controller = AgentController(config)

    loop = asyncio.get_event_loop()
    _shutting_down = False

    def _handle_sigint():
        nonlocal _shutting_down
        if _shutting_down:
            sys.exit(1)
        _shutting_down = True
        warning("Shutting down…")
        for t in asyncio.all_tasks(loop):
            t.cancel()

    loop.add_signal_handler(signal.SIGINT, _handle_sigint)

    try:
        while True:
            task = get_task()
            if task is None:
                print("Bye!")
                break
            await _run_task(controller, task)
    except asyncio.CancelledError:
        pass
    finally:
        await controller.close()


def main() -> None:
    try:
        asyncio.run(_main_loop())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
