"""Custom tools for browser-use agent (confirmation, human handoff)."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

from pydantic import BaseModel, Field

from browser_use import Controller

if TYPE_CHECKING:
    from config import Config


class ConfirmActionParams(BaseModel):
    action_type: str = Field(description="Type of action requiring confirmation (e.g. 'Add to cart', 'Submit order')")
    item: str = Field(description="Description of the target item or object")
    price: str | None = Field(default=None, description="Price if applicable (e.g. '2,890 ₽')")


class HumanHandoffParams(BaseModel):
    reason: str = Field(description="Why human intervention is needed (e.g. 'Login page detected', 'CAPTCHA encountered')")


def create_controller(config: "Config") -> Controller:
    """Build a browser-use Controller with custom confirmation and
    human-in-the-loop tools registered."""
    controller = Controller()

    @controller.registry.action(
        "Request user confirmation before performing a significant action "
        "(adding to cart, submitting forms, payments, deletions). "
        "Returns 'confirmed' or 'rejected'.",
        param_model=ConfirmActionParams,
    )
    def confirm_action(params: ConfirmActionParams) -> str:
        from cli.input import get_confirmation

        approved = get_confirmation(
            action_type=params.action_type,
            item=params.item,
            price=params.price,
        )
        return "confirmed" if approved else "rejected"

    @controller.registry.action(
        "Pause execution and ask the user to perform an action in the browser "
        "(login, CAPTCHA, 2FA, or any situation the agent cannot handle). "
        "Returns 'resumed' after the user signals they are done.",
        param_model=HumanHandoffParams,
    )
    def human_handoff(params: HumanHandoffParams) -> str:
        from cli.input import wait_for_continue

        wait_for_continue(reason=params.reason)
        return "resumed"

    return controller
