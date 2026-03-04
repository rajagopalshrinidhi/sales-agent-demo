from __future__ import annotations

from datetime import date
from typing import List, Literal, Optional

import anthropic
from pydantic import BaseModel, Field, ValidationError

from .database import DealCreate, compute_fingerprint
from .settings import get_settings


class DealExtraction(BaseModel):
    customer_id: Optional[str] = None
    contact_name: Optional[str] = None
    contact_title: Optional[str] = None
    company_name: Optional[str] = None
    deal_stage: Optional[
        Literal[
            "prospecting",
            "discovery",
            "demo",
            "proposal",
            "negotiation",
            "closed_won",
            "closed_lost",
        ]
    ] = None
    deal_amount: Optional[float] = None
    currency: Optional[str] = None
    client_concerns: List[str] = Field(default_factory=list)
    action_items: List[str] = Field(default_factory=list)
    sentiment: Optional[Literal["positive", "neutral", "negative"]] = None
    next_meeting_date: Optional[date] = None


SYSTEM_PROMPT = """
You are a meticulous sales operations assistant.

Your job is to read noisy, real-world sales call transcripts and extract a single structured \"deal\" object.

Follow these rules:
- Only use information that is explicitly present or clearly implied in the transcript.
- If a field is not stated or cannot be reasonably inferred, set it to null.
- Choose `deal_stage` from: prospecting, discovery, demo, proposal, negotiation, closed_won, closed_lost.
- Use `sentiment` of positive, neutral, or negative to describe the buyer's overall attitude toward moving forward.
- Represent dates in ISO format YYYY-MM-DD.
- Capture the buyer's key pain points in `client_concerns` as short bullet-style phrases.
- Capture concrete next steps in `action_items` as imperative phrases.

Return exactly one tool call with the extracted deal.
""".strip()


def _build_client() -> anthropic.Anthropic:
    settings = get_settings()
    return anthropic.Anthropic(api_key=settings.anthropic_api_key)


def _extract_deal_from_response(message: anthropic.types.Message) -> DealExtraction:
    # Tool calls are surfaced as tool_use content blocks.
    for block in message.content:
        if getattr(block, "type", None) == "tool_use" and getattr(block, "name", "") == "extract_deal":
            raw_args = getattr(block, "input", {})
            try:
                return DealExtraction(**raw_args)
            except ValidationError as exc:
                raise RuntimeError(f"Invalid tool payload from Anthropic: {exc}") from exc
    raise RuntimeError("Anthropic response did not contain extract_deal tool_use")


def analyze_transcript(transcript: str) -> DealCreate:
    """Call Anthropic Messages API with a tool schema and build a DealCreate."""

    settings = get_settings()
    client = _build_client()

    tools = [
        {
            "name": "extract_deal",
            "description": "Extract a single structured sales deal from a sales call transcript.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": ["string", "null"],
                        "description": "Existing CRM customer identifier if mentioned, else null.",
                    },
                    "contact_name": {
                        "type": ["string", "null"],
                        "description": "Primary buyer or decision maker's full name.",
                    },
                    "contact_title": {
                        "type": ["string", "null"],
                        "description": "Job title or role of the primary contact.",
                    },
                    "company_name": {
                        "type": ["string", "null"],
                        "description": "Customer company name.",
                    },
                    "deal_stage": {
                        "type": ["string", "null"],
                        "enum": [
                            "prospecting",
                            "discovery",
                            "demo",
                            "proposal",
                            "negotiation",
                            "closed_won",
                            "closed_lost",
                            None,
                        ],
                        "description": "The current stage of the deal.",
                    },
                    "deal_amount": {
                        "type": ["number", "null"],
                        "description": "Estimated deal value if discussed.",
                    },
                    "currency": {
                        "type": ["string", "null"],
                        "description": "Currency code such as USD, EUR if known.",
                    },
                    "client_concerns": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of key pain points or objections expressed by the customer.",
                    },
                    "action_items": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of concrete follow-up actions discussed.",
                    },
                    "sentiment": {
                        "type": ["string", "null"],
                        "enum": ["positive", "neutral", "negative", None],
                        "description": "Customer's overall attitude toward moving forward.",
                    },
                    "next_meeting_date": {
                        "type": ["string", "null"],
                        "description": "Date of any explicitly scheduled next meeting in YYYY-MM-DD format.",
                    },
                },
                "required": ["client_concerns", "action_items"],
                "additionalProperties": False,
            },
        }
    ]

    message = client.messages.create(
        model=settings.anthropic_model,
        max_tokens=512,
        system=SYSTEM_PROMPT,
        tools=tools,
        tool_choice={"type": "tool", "name": "extract_deal"},
        messages=[
            {
                "role": "user",
                "content": transcript,
            }
        ],
    )

    extraction = _extract_deal_from_response(message)

    # Normalize currency to uppercase for consistency.
    currency = extraction.currency.upper() if extraction.currency else None

    return DealCreate(
        customer_id=extraction.customer_id,
        contact_name=extraction.contact_name,
        contact_title=extraction.contact_title,
        company_name=extraction.company_name,
        deal_stage=extraction.deal_stage,
        deal_amount=extraction.deal_amount,
        currency=currency,
        client_concerns=extraction.client_concerns,
        action_items=extraction.action_items,
        sentiment=extraction.sentiment,
        next_meeting_date=extraction.next_meeting_date,
        transcript=transcript,
        fingerprint=compute_fingerprint(transcript),
    )

