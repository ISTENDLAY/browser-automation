# Browser AI Agent

Autonomous browser agent that controls a real web browser to complete arbitrary tasks described in natural language.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager
- OpenAI API key

## Installation

```bash
# Clone and enter the project
git clone <repo-url> && cd browser-automation

# Install dependencies
uv sync

# Install Playwright browser
uv run playwright install chromium

# Configure API key
cp .env.example .env
# Edit .env and set your OPENAI_API_KEY
```

## Usage

```bash
uv run python main.py
```

The agent will show a startup banner and prompt for a task:

```
╭──────────────────────────────────────────╮
│ Browser AI Agent v1.0                    │
│                                          │
│   Session:  persistent (./browser_data/) │
│   Model:    gpt-4.1-mini                 │
│   Browser:  headed (Chromium)            │
╰──────────────────────────────────────────╯

Enter task (or "quit" to exit):
>
```

### Example tasks

```
Найди три лучших коворкинга в Берлине, собери их названия и рейтинги
```

```
Найди на Wildberries беспроводные наушники до 3000 рублей с рейтингом от 4.5 и добавь лучший вариант в корзину
```

```
Go to github.com and find the most popular Python web framework
```

The agent works with any website — no hardcoded selectors or site-specific logic.

## Configuration

All settings are optional (except `OPENAI_API_KEY`). Set them in `.env`:

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | — | **Required.** Your OpenAI API key |
| `MODEL` | `gpt-4.1-mini` | LLM model to use |
| `HEADLESS` | `false` | Run browser without UI |
| `MAX_RETRIES` | `3` | Retry attempts on agent failure |
| `MAX_STEPS` | `25` | Maximum agent steps per task |
| `HUMAN_INTERVENTION_TIMEOUT` | `300` | Seconds to wait for user action |

## Persistent Sessions

Browser state (cookies, localStorage, auth) is saved in `./browser_data/` between runs. Delete this directory for a clean start:

```bash
rm -rf browser_data/
```

## Controls

| Action | Input |
|---|---|
| Enter a task | Text + Enter |
| Confirm action | `y` + Enter |
| Reject action | `n` + Enter |
| Resume after pause | Enter |
| Quit | `quit` or Ctrl+C |

## Project Structure

```
browser-automation/
├── main.py              # CLI entry point
├── config.py            # Configuration (.env loading)
├── agent/
│   ├── controller.py    # Agent Controller (browser-use + LLM)
│   ├── tools.py         # Custom tools (confirmation, human handoff)
│   ├── prompts.py       # System prompt for the LLM
│   └── models.py        # Data models (TaskExecution, StepRecord)
├── cli/
│   ├── display.py       # Rich output formatting
│   └── input.py         # User input handling
├── browser_data/        # Persistent browser profile (gitignored)
├── .env                 # API keys (gitignored)
└── .env.example         # Template for .env
```
