"""API tests for FastAPI app with mocked agent and database."""
from datetime import date, datetime
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from backend.database import Deal, DealCreate
from backend.main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def sample_deal_dict():
    return {
        "id": 1,
        "customer_id": "cust-1",
        "contact_name": "Jane Doe",
        "contact_title": "VP Eng",
        "company_name": "Acme",
        "deal_stage": "proposal",
        "deal_amount": 50000.0,
        "currency": "USD",
        "client_concerns": ["Budget"],
        "action_items": ["Send proposal"],
        "sentiment": "positive",
        "next_meeting_date": date(2025, 4, 15),
        "transcript": None,
        "fingerprint": "abc",
        "created_at": datetime(2025, 3, 1, 12, 0, 0),
    }


@patch("backend.main.upsert_deal")
@patch("backend.main.agent.analyze_transcript")
def test_post_analyze_success(mock_analyze, mock_upsert, client, sample_deal_dict):
    mock_analyze.return_value = DealCreate(
        customer_id="cust-1",
        contact_name="Jane Doe",
        contact_title="VP Eng",
        company_name="Acme",
        deal_stage="proposal",
        deal_amount=50000.0,
        currency="USD",
        client_concerns=["Budget"],
        action_items=["Send proposal"],
        sentiment="positive",
        next_meeting_date=date(2025, 4, 15),
        transcript="Call transcript",
        fingerprint="abc",
    )
    mock_upsert.return_value = Deal(**sample_deal_dict)

    response = client.post("/analyze", json={"transcript": "Hello, sales call here."})
    assert response.status_code == 200
    data = response.json()
    assert data["contact_name"] == "Jane Doe"
    assert data["deal_stage"] == "proposal"


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_post_analyze_empty_transcript(client):
    response = client.post("/analyze", json={"transcript": "   \n  "})
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


@patch("backend.main.get_deals")
def test_get_deals(mock_get_deals, client, sample_deal_dict):
    mock_get_deals.return_value = [Deal(**sample_deal_dict)]
    response = client.get("/deals")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == 1


@patch("backend.main.get_deal_by_id")
def test_get_deal_by_id_found(mock_get_by_id, client, sample_deal_dict):
    mock_get_by_id.return_value = Deal(**sample_deal_dict)
    response = client.get("/deals/1")
    assert response.status_code == 200
    assert response.json()["id"] == 1


@patch("backend.main.get_deal_by_id")
def test_get_deal_by_id_not_found(mock_get_by_id, client):
    mock_get_by_id.return_value = None
    response = client.get("/deals/999")
    assert response.status_code == 404


@patch("backend.main.delete_deal")
def test_delete_deal_success(mock_delete, client):
    mock_delete.return_value = True
    response = client.delete("/deals/1")
    assert response.status_code == 204


@patch("backend.main.delete_deal")
def test_delete_deal_not_found(mock_delete, client):
    mock_delete.return_value = False
    response = client.delete("/deals/999")
    assert response.status_code == 404


@patch("backend.main.update_deal")
def test_put_deal_success(mock_update, client, sample_deal_dict):
    mock_update.return_value = Deal(**sample_deal_dict)
    response = client.put(
        "/deals/1",
        json={
            "contact_name": "Updated Name",
            "next_meeting_date": "2025-05-20",
        },
    )
    assert response.status_code == 200
    mock_update.assert_called_once()


@patch("backend.main.update_deal")
def test_put_deal_not_found(mock_update, client):
    mock_update.return_value = None
    response = client.put("/deals/999", json={"contact_name": "X"})
    assert response.status_code == 404


def test_put_deal_invalid_date(client):
    response = client.put(
        "/deals/1",
        json={"next_meeting_date": "not-a-date"},
    )
    assert response.status_code == 400
    assert "YYYY-MM-DD" in response.json()["detail"]
