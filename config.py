"""Configuration loading from .env with sensible defaults."""

from __future__ import annotations

import os
import sys
import warnings
from dataclasses import dataclass

from dotenv import load_dotenv


_PLACEHOLDER = "your-api-key-here"


@dataclass
class Config:
    openai_api_key: str = ""
    model: str = "gpt-4.1-mini"
    browser_data_dir: str = "./browser_data/"
    headless: bool = False
    max_retries: int = 3
    human_intervention_timeout: int = 300
    max_steps: int = 25
    use_vision: bool = False
    flash_mode: bool = False
    max_actions_per_step: int = 1

    def __post_init__(self) -> None:
        load_dotenv()

        self.openai_api_key = os.getenv("OPENAI_API_KEY", self.openai_api_key)
        self.model = os.getenv("MODEL", self.model)
        self.browser_data_dir = os.getenv("BROWSER_DATA_DIR", self.browser_data_dir)
        self.headless = os.getenv("HEADLESS", str(self.headless)).lower() in ("true", "1", "yes")
        self.max_retries = int(os.getenv("MAX_RETRIES", str(self.max_retries)))
        self.human_intervention_timeout = int(
            os.getenv("HUMAN_INTERVENTION_TIMEOUT", str(self.human_intervention_timeout))
        )
        self.max_steps = int(os.getenv("MAX_STEPS", str(self.max_steps)))
        self.use_vision = os.getenv("USE_VISION", str(self.use_vision)).lower() in ("true", "1", "yes")
        self.flash_mode = os.getenv("FLASH_MODE", str(self.flash_mode)).lower() in ("true", "1", "yes")
        self.max_actions_per_step = int(os.getenv("MAX_ACTIONS_PER_STEP", str(self.max_actions_per_step)))

    @property
    def is_valid(self) -> bool:
        return bool(self.openai_api_key) and self.openai_api_key != _PLACEHOLDER

    def validate(self) -> None:
        """Raise or warn on configuration problems."""
        if not self.openai_api_key:
            print(
                "Error: OPENAI_API_KEY is not set.\n"
                "Create a .env file (see .env.example) and add your key:\n"
                "  OPENAI_API_KEY=sk-...",
                file=sys.stderr,
            )
            sys.exit(1)

        if self.openai_api_key == _PLACEHOLDER:
            warnings.warn(
                "OPENAI_API_KEY is still set to the placeholder value. "
                "Replace it with a real key in your .env file.",
                stacklevel=2,
            )
