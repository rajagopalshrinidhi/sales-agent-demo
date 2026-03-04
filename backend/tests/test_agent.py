"""Tests for agent module with mocked Anthropic client."""
from datetime import date
from unittest.mock import MagicMock, patch

import pytest

from backend.agent import (
    DealExtraction,
    SYSTEM_PROMPT,
    _extract_deal_from_response,
    analyze_transcript,
)
from backend.database import DealCreate, compute_fingerprint


def test_system_prompt_contains_instructions():
    assert "deal_stage" in SYSTEM_PROMPT
    assert "prospecting" in SYSTEM_PROMPT
    assert "extract" in SYSTEM_PROMPT.lower()


def test_extract_deal_from_response():
    mock_block = MagicMock()
    mock_block.type = "tool_use"
    mock_block.name = "extract_deal"
    mock_block.input = {
        "customer_id": "c1",
        "contact_name": "Alice",
        "contact_title": None,
        "company_name": "Corp",
        "deal_stage": "demo",
        "deal_amount": 10000.0,
        "currency": "usd",
        "client_concerns": ["cost"],
        "action_items": ["Send quote"],
        "sentiment": "positive",
        "next_meeting_date": "2025-05-01",
    }
    mock_message = MagicMock()
    mock_message.content = [mock_block]

    result = _extract_deal_from_response(mock_message)
    assert isinstance(result, DealExtraction)
    assert result.contact_name == "Alice"
    assert result.deal_stage == "demo"
    assert result.next_meeting_date == date(2025, 5, 1)


def test_extract_deal_from_response_no_tool_use_raises():
    mock_block = MagicMock()
    mock_block.type = "text"
    mock_message = MagicMock()
    mock_message.content = [mock_block]

    with pytest.raises(RuntimeError, match="did not contain extract_deal"):
        _extract_deal_from_response(mock_message)


def test_extract_deal_from_response_wrong_tool_name_raises():
    mock_block = MagicMock()
    mock_block.type = "tool_use"
    mock_block.name = "other_tool"
    mock_message = MagicMock()
    mock_message.content = [mock_block]

    with pytest.raises(RuntimeError, match="did not contain extract_deal"):
        _extract_deal_from_response(mock_message)


def test_extract_deal_from_response_invalid_payload_raises():
    """Invalid tool payload (bad deal_stage) raises RuntimeError wrapping ValidationError."""
    from pydantic import ValidationError

    mock_block = MagicMock()
    mock_block.type = "tool_use"
    mock_block.name = "extract_deal"
    mock_block.input = {"deal_stage": "invalid_stage", "client_concerns": [], "action_items": []}
    mock_message = MagicMock()
    mock_message.content = [mock_block]

    with pytest.raises(RuntimeError, match="Invalid tool payload"):
        _extract_deal_from_response(mock_message)

    # Cover the except ValidationError branch by forcing DealExtraction to raise
    stored_error = None
    try:
        DealExtraction(deal_stage="invalid_stage", client_concerns=[], action_items=[])
    except ValidationError as e:
        stored_error = e
    assert stored_error is not None, "DealExtraction should raise ValidationError for invalid deal_stage"
    with patch("backend.agent.DealExtraction", side_effect=stored_error):
        with pytest.raises(RuntimeError, match="Invalid tool payload"):
            _extract_deal_from_response(mock_message)


@patch("backend.agent._build_client")
@patch("backend.agent.get_settings")
def test_analyze_transcript(mock_settings, mock_build_client):
    mock_settings.return_value.anthropic_model = "claude-haiku-4-5"
    mock_message = MagicMock()
    mock_block = MagicMock()
    mock_block.type = "tool_use"
    mock_block.name = "extract_deal"
    mock_block.input = {
        "customer_id": None,
        "contact_name": "Bob",
        "contact_title": "CTO",
        "company_name": "Startup Inc",
        "deal_stage": "discovery",
        "deal_amount": 25000.0,
        "currency": "eur",
        "client_concerns": ["Timeline"],
        "action_items": ["Demo next week"],
        "sentiment": "neutral",
        "next_meeting_date": "2025-06-10",
    }
    mock_message.content = [mock_block]

    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_message
    mock_build_client.return_value = mock_client

    transcript = "Sales call with Bob from Startup Inc."
    result = analyze_transcript(transcript)

    assert isinstance(result, DealCreate)
    assert result.contact_name == "Bob"
    assert result.company_name == "Startup Inc"
    assert result.currency == "EUR"
    assert result.fingerprint == compute_fingerprint(transcript)
    assert result.transcript == transcript
    mock_client.messages.create.assert_called_once()
    call_kw = mock_client.messages.create.call_args[1]
    assert call_kw["model"] == "claude-haiku-4-5"
    assert call_kw["messages"][0]["content"] == transcript
    assert "extract_deal" in str(call_kw["tools"])
