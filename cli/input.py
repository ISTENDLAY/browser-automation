"""User input handling — task prompt, confirmation dialogs, resume."""

from __future__ import annotations

from cli.display import console, warning


def get_task() -> str | None:
    """Prompt for a task. Returns the task string, or ``None`` for quit."""
    try:
        task = console.input('\n[bold]Enter task (or "quit" to exit):[/]\n> ').strip()
    except (KeyboardInterrupt, EOFError):
        return None
    return None if task.lower() == "quit" else (task or get_task())


def get_confirmation(action_type: str, item: str, price: str | None = None) -> bool:
    """Show action details and ask the user to confirm (y/n)."""
    warning("Confirmation required")
    console.print(f"  Action: {action_type}")
    console.print(f"  Item:   {item}")
    if price:
        console.print(f"  Price:  {price}")
    try:
        answer = console.input("  Confirm? [bold][y/n][/]: ").strip().lower()
    except (KeyboardInterrupt, EOFError):
        return False
    return answer in ("y", "yes")


def wait_for_continue(reason: str) -> None:
    """Block until the user presses Enter after human-in-the-loop."""
    warning(f"Human intervention required\n  Reason: {reason}")
    console.print("  Please complete the action in the browser window.", style="dim")
    try:
        console.input("  Press [bold]Enter[/] when ready to continue...")
    except (KeyboardInterrupt, EOFError):
        pass
