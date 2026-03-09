"""Rich output formatting — steps, colors, banners, status indicators."""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()


def banner(session_path: str, model: str, browser: str = "Chromium") -> None:
    body = Text()
    body.append("Browser AI Agent v1.0\n\n", style="bold")
    body.append(f"  Session:  ", style="dim")
    body.append(f"persistent ({session_path})\n")
    body.append(f"  Model:    ", style="dim")
    body.append(f"{model}\n")
    body.append(f"  Browser:  ", style="dim")
    body.append(f"headed ({browser})")
    console.print(Panel(body, expand=False))


def step(number: int, description: str, duration: float | None = None) -> None:
    dur = f"  [{duration:.1f}s]" if duration is not None else ""
    console.print(f"[blue bold]▶ Step {number}[/] — {description}{dur}")


def action(text: str) -> None:
    console.print(f"  Action: {text}", style="dim")


def success(text: str) -> None:
    console.print(f"  [green]✓[/] {text}")


def warning(text: str) -> None:
    console.print(f"[yellow]⚠[/] {text}")


def error(text: str) -> None:
    console.print(f"[red]❌[/] {text}")


def task_complete(duration: float, steps: int) -> None:
    console.print(
        f"\n[green bold]✅ Task completed in {duration:.1f}s ({steps} steps)[/]"
    )


def task_failed(message: str) -> None:
    console.print(f"\n[red bold]❌ Task failed[/]: {message}")


def info(text: str) -> None:
    console.print(f"  {text}", style="dim")


def planning(actions: list[str] | None = None) -> None:
    console.print("[blue]🔍 Planning task...[/]")
    if actions:
        for a in actions:
            console.print(f"  [dim]→ {a}[/]")
