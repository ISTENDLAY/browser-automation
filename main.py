"""Browser AI Agent — CLI entry point."""

from __future__ import annotations

from config import Config


def main() -> None:
    config = Config()
    config.validate()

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

        # TODO(TASK-009): replace stub with AgentController.run(task)
        print(f"[stub] Received task: {task}")


if __name__ == "__main__":
    main()
