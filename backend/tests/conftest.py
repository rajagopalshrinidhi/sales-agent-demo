"""Pytest fixtures and configuration."""
from datetime import date, datetime
from unittest.mock import MagicMock

import pytest

from backend.database import Deal, DealCreate


@pytest.fixture
def sample_deal_create():
    return DealCreate(
        customer_id="cust-1",
        contact_name="Jane Doe",
        contact_title="VP Engineering",
        company_name="Acme Inc",
        deal_stage="discovery",
        deal_amount=50000.0,
        currency="USD",
        client_concerns=["Budget timeline", "Integration with legacy"],
        action_items=["Send proposal by Friday", "Schedule technical call"],
        sentiment="positive",
        next_meeting_date=date(2025, 4, 15),
        transcript="Hello, this is a test transcript.",
        fingerprint="a" * 64,
    )


@pytest.fixture
def sample_deal_row(sample_deal_create):
    return {
        "id": 1,
        "customer_id": sample_deal_create.customer_id,
        "contact_name": sample_deal_create.contact_name,
        "contact_title": sample_deal_create.contact_title,
        "company_name": sample_deal_create.company_name,
        "deal_stage": sample_deal_create.deal_stage,
        "deal_amount": sample_deal_create.deal_amount,
        "currency": sample_deal_create.currency,
        "client_concerns": sample_deal_create.client_concerns,
        "action_items": sample_deal_create.action_items,
        "sentiment": sample_deal_create.sentiment,
        "next_meeting_date": sample_deal_create.next_meeting_date.isoformat()
        if sample_deal_create.next_meeting_date
        else None,
        "transcript": sample_deal_create.transcript,
        "fingerprint": sample_deal_create.fingerprint,
        "created_at": datetime.utcnow().isoformat(),
    }


@pytest.fixture
def sample_deal(sample_deal_row):
    return Deal(
        id=sample_deal_row["id"],
        customer_id=sample_deal_row["customer_id"],
        contact_name=sample_deal_row["contact_name"],
        contact_title=sample_deal_row["contact_title"],
        company_name=sample_deal_row["company_name"],
        deal_stage=sample_deal_row["deal_stage"],
        deal_amount=sample_deal_row["deal_amount"],
        currency=sample_deal_row["currency"],
        client_concerns=sample_deal_row["client_concerns"],
        action_items=sample_deal_row["action_items"],
        sentiment=sample_deal_row["sentiment"],
        next_meeting_date=(
            date.fromisoformat(sample_deal_row["next_meeting_date"])
            if sample_deal_row.get("next_meeting_date")
            else None
        ),
        transcript=sample_deal_row["transcript"],
        fingerprint=sample_deal_row["fingerprint"],
        created_at=datetime.fromisoformat(sample_deal_row["created_at"].replace("Z", "+00:00")),
    )
