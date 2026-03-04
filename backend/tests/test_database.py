"""Tests for database layer with mocked Supabase client."""
from datetime import date, datetime
from unittest.mock import MagicMock, patch

import pytest

import backend.database as db_module
from backend.database import (
    Deal,
    DealCreate,
    DealUpdate,
    compute_fingerprint,
    delete_deal,
    get_deal_by_id,
    get_deals,
    update_deal,
    upsert_deal,
    _deal_to_row,
    _row_to_deal,
)


def test_get_supabase_client_creates_client_on_first_call():
    """Cover get_supabase_client() when _supabase_client is None."""
    orig = db_module._supabase_client
    db_module._supabase_client = None
    try:
        with patch.object(db_module, "get_settings") as mock_settings:
            mock_settings.return_value.supabase_url = "https://x.supabase.co"
            mock_settings.return_value.supabase_api_key = "secret"
            with patch.object(db_module, "create_client") as mock_create:
                mock_create.return_value = MagicMock()
                result = db_module.get_supabase_client()
                assert result is mock_create.return_value
                mock_create.assert_called_once_with("https://x.supabase.co", "secret")
    finally:
        db_module._supabase_client = orig


def test_sample_deal_fixture(sample_deal):
    """Use sample_deal fixture so conftest coverage is complete."""
    assert sample_deal.id == 1
    assert sample_deal.contact_name == "Jane Doe"


def test_compute_fingerprint():
    assert compute_fingerprint("hello") == "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    assert compute_fingerprint("hello") == compute_fingerprint("hello")
    assert compute_fingerprint("world") != compute_fingerprint("hello")


def test_row_to_deal(sample_deal_row):
    sample_deal_row["created_at"] = "2025-03-01T12:00:00+00:00"
    sample_deal_row["next_meeting_date"] = "2025-04-15"
    deal = _row_to_deal(sample_deal_row)
    assert deal.id == 1
    assert deal.contact_name == "Jane Doe"
    assert deal.next_meeting_date == date(2025, 4, 15)


def test_deal_to_row(sample_deal_create):
    row = _deal_to_row(sample_deal_create)
    assert row["fingerprint"] == "a" * 64
    assert row["next_meeting_date"] == "2025-04-15"
    assert "contact_name" in row


@patch("backend.database.get_supabase_client")
def test_upsert_deal(mock_get_client, sample_deal_create, sample_deal_row):
    mock_response = MagicMock()
    sample_deal_row["created_at"] = "2025-03-01T12:00:00+00:00"
    sample_deal_row["next_meeting_date"] = "2025-04-15"
    mock_response.data = [sample_deal_row]
    mock_table = MagicMock()
    mock_table.upsert.return_value.execute.return_value = mock_response
    mock_client = MagicMock()
    mock_client.table.return_value = mock_table
    mock_get_client.return_value = mock_client

    result = upsert_deal(sample_deal_create)
    assert result.id == 1
    assert result.contact_name == sample_deal_create.contact_name
    mock_table.upsert.assert_called_once()
    call_args = mock_table.upsert.call_args[0][0]
    assert call_args["fingerprint"] == sample_deal_create.fingerprint
    assert call_args["next_meeting_date"] == "2025-04-15"


@patch("backend.database.get_supabase_client")
def test_upsert_deal_empty_response_raises(mock_get_client, sample_deal_create):
    mock_response = MagicMock()
    mock_response.data = []
    mock_response.get = lambda key: None  # so "or response.get('data')" is falsy
    mock_table = MagicMock()
    mock_table.upsert.return_value.execute.return_value = mock_response
    mock_client = MagicMock()
    mock_client.table.return_value = mock_table
    mock_get_client.return_value = mock_client

    with pytest.raises(RuntimeError, match="Failed to upsert"):
        upsert_deal(sample_deal_create)


@patch("backend.database.get_supabase_client")
def test_get_deals(mock_get_client, sample_deal_row):
    sample_deal_row["created_at"] = "2025-03-01T12:00:00+00:00"
    sample_deal_row["next_meeting_date"] = "2025-04-15"
    mock_response = MagicMock()
    mock_response.data = [sample_deal_row]
    mock_table = MagicMock()
    mock_chain = MagicMock()
    mock_chain.execute.return_value = mock_response
    mock_table.select.return_value.order.return_value = mock_chain
    mock_client = MagicMock()
    mock_client.table.return_value = mock_table
    mock_get_client.return_value = mock_client

    deals = get_deals()
    assert len(deals) == 1
    assert deals[0].id == 1


@patch("backend.database.get_supabase_client")
def test_get_deals_with_limit(mock_get_client, sample_deal_row):
    sample_deal_row["created_at"] = "2025-03-01T12:00:00+00:00"
    sample_deal_row["next_meeting_date"] = None
    mock_response = MagicMock()
    mock_response.data = []
    mock_limit_chain = MagicMock()
    mock_limit_chain.execute.return_value = mock_response
    mock_order_chain = MagicMock()
    mock_order_chain.limit.return_value = mock_limit_chain
    mock_table = MagicMock()
    mock_table.select.return_value.order.return_value = mock_order_chain
    mock_client = MagicMock()
    mock_client.table.return_value = mock_table
    mock_get_client.return_value = mock_client

    deals = get_deals(limit=5)
    assert deals == []
    mock_order_chain.limit.assert_called_once_with(5)


@patch("backend.database.get_supabase_client")
def test_get_deal_by_id_found(mock_get_client, sample_deal_row):
    sample_deal_row["created_at"] = "2025-03-01T12:00:00+00:00"
    sample_deal_row["next_meeting_date"] = "2025-04-15"
    mock_response = MagicMock()
    mock_response.data = [sample_deal_row]
    mock_chain = MagicMock()
    mock_chain.limit.return_value.execute.return_value = mock_response
    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value = mock_chain
    mock_client = MagicMock()
    mock_client.table.return_value = mock_table
    mock_get_client.return_value = mock_client

    deal = get_deal_by_id(1)
    assert deal is not None
    assert deal.id == 1


@patch("backend.database.get_supabase_client")
def test_get_deal_by_id_not_found(mock_get_client):
    mock_response = MagicMock()
    mock_response.data = []
    mock_response.get = lambda key: None
    mock_chain = MagicMock()
    mock_chain.limit.return_value.execute.return_value = mock_response
    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value = mock_chain
    mock_client = MagicMock()
    mock_client.table.return_value = mock_table
    mock_get_client.return_value = mock_client

    assert get_deal_by_id(999) is None


@patch("backend.database.get_supabase_client")
def test_delete_deal(mock_get_client):
    mock_response = MagicMock()
    mock_response.data = [{"id": 1}]
    mock_chain = MagicMock()
    mock_chain.execute.return_value = mock_response
    mock_table = MagicMock()
    mock_table.delete.return_value.eq.return_value = mock_chain
    mock_client = MagicMock()
    mock_client.table.return_value = mock_table
    mock_get_client.return_value = mock_client

    assert delete_deal(1) is True


@patch("backend.database.get_supabase_client")
def test_delete_deal_not_found(mock_get_client):
    mock_response = MagicMock()
    mock_response.data = []
    mock_response.get = lambda key: None
    mock_chain = MagicMock()
    mock_chain.execute.return_value = mock_response
    mock_table = MagicMock()
    mock_table.delete.return_value.eq.return_value = mock_chain
    mock_client = MagicMock()
    mock_client.table.return_value = mock_table
    mock_get_client.return_value = mock_client

    assert delete_deal(999) is False


@patch("backend.database.get_supabase_client")
def test_update_deal(mock_get_client, sample_deal_row):
    sample_deal_row["created_at"] = "2025-03-01T12:00:00+00:00"
    sample_deal_row["next_meeting_date"] = None
    sample_deal_row["contact_name"] = "Updated Name"
    mock_response = MagicMock()
    mock_response.data = [sample_deal_row]
    mock_chain = MagicMock()
    mock_chain.execute.return_value = mock_response
    mock_table = MagicMock()
    mock_table.update.return_value.eq.return_value = mock_chain
    mock_client = MagicMock()
    mock_client.table.return_value = mock_table
    mock_get_client.return_value = mock_client

    payload = DealUpdate(contact_name="Updated Name")
    result = update_deal(1, payload)
    assert result is not None
    assert result.contact_name == "Updated Name"


@patch("backend.database.get_supabase_client")
def test_update_deal_empty_payload_returns_existing(mock_get_client, sample_deal_row):
    sample_deal_row["created_at"] = "2025-03-01T12:00:00+00:00"
    sample_deal_row["next_meeting_date"] = None
    mock_response = MagicMock()
    mock_response.data = [sample_deal_row]
    mock_chain = MagicMock()
    mock_chain.limit.return_value.execute.return_value = mock_response
    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value = mock_chain
    mock_client = MagicMock()
    mock_client.table.return_value = mock_table
    mock_get_client.return_value = mock_client

    payload = DealUpdate()
    result = update_deal(1, payload)
    assert result is not None
    mock_table.update.assert_not_called()


@patch("backend.database.get_supabase_client")
def test_update_deal_not_found(mock_get_client):
    mock_response = MagicMock()
    mock_response.data = []
    mock_response.get = lambda key: None
    mock_chain = MagicMock()
    mock_chain.execute.return_value = mock_response
    mock_table = MagicMock()
    mock_table.update.return_value.eq.return_value = mock_chain
    mock_client = MagicMock()
    mock_client.table.return_value = mock_table
    mock_get_client.return_value = mock_client

    result = update_deal(999, DealUpdate(contact_name="X"))
    assert result is None
