from __future__ import annotations

from datetime import date, datetime
from hashlib import sha256
import json
import time
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field
from supabase import Client, create_client

from .settings import get_settings

_DEBUG_LOG_PATH = "/Users/shrinidhirajagopal/sales-agent-demo/.cursor/debug-b981b9.log"


def _debug_log(*, run_id: str, hypothesis_id: str, location: str, message: str, data: dict) -> None:
    # region agent log
    try:
        payload = {
            "sessionId": "b981b9",
            "runId": run_id,
            "hypothesisId": hypothesis_id,
            "location": location,
            "message": message,
            "data": data,
            "timestamp": int(time.time() * 1000),
        }
        with open(_DEBUG_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")
    except Exception:
        pass
    # endregion


class DealBase(BaseModel):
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


class DealCreate(DealBase):
    transcript: Optional[str] = None
    fingerprint: str


class Deal(DealBase):
    id: int
    transcript: Optional[str] = None
    fingerprint: str
    created_at: datetime


class DealUpdate(BaseModel):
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
    client_concerns: Optional[List[str]] = None
    action_items: Optional[List[str]] = None
    sentiment: Optional[Literal["positive", "neutral", "negative"]] = None
    next_meeting_date: Optional[date] = None

    model_config = ConfigDict(extra="forbid")


_supabase_client: Optional[Client] = None


def get_supabase_client() -> Client:
    global _supabase_client
    if _supabase_client is None:
        settings = get_settings()
        _supabase_client = create_client(settings.supabase_url, settings.supabase_api_key)
    return _supabase_client


def compute_fingerprint(transcript: str) -> str:
    return sha256(transcript.encode("utf-8")).hexdigest()


def _row_to_deal(row: dict) -> Deal:
    return Deal(**row)


def _deal_to_row(deal: DealCreate) -> dict:
    """Convert DealCreate to a JSON-serializable dict for Supabase (dates as ISO strings)."""
    data = deal.model_dump() if hasattr(deal, "model_dump") else deal.dict()
    if data.get("next_meeting_date") is not None:
        d = data["next_meeting_date"]
        data["next_meeting_date"] = d.isoformat() if hasattr(d, "isoformat") else d
    return data


def upsert_deal(deal: DealCreate) -> Deal:
    client = get_supabase_client()
    data = _deal_to_row(deal)
    # region agent log
    _debug_log(
        run_id="pre",
        hypothesis_id="H1",
        location="backend/database.py:upsert_deal",
        message="Upsert start (fingerprint + transcript stats)",
        data={
            "fingerprint": deal.fingerprint,
            "has_transcript": bool(deal.transcript),
            "transcript_len": len(deal.transcript) if deal.transcript is not None else None,
            "transcript_stripped_len": len(deal.transcript.strip()) if deal.transcript is not None else None,
        },
    )
    # endregion
    response = (
        client.table("deals")
        .upsert(data, on_conflict="fingerprint")
        .execute()
    )
    rows = getattr(response, "data", None)
    # region agent log
    _debug_log(
        run_id="post",
        hypothesis_id="H1",
        location="backend/database.py:upsert_deal",
        message="Upsert response",
        data={
            "response_type": type(response).__name__,
            "rows_type": type(rows).__name__ if rows is not None else None,
            "rows_len": len(rows) if isinstance(rows, list) else None,
            "returned_id": (rows[0].get("id") if isinstance(rows, list) and rows and isinstance(rows[0], dict) else None),
            "returned_fingerprint": (
                rows[0].get("fingerprint") if isinstance(rows, list) and rows and isinstance(rows[0], dict) else None
            ),
        },
    )
    # endregion
    if not rows:
        raise RuntimeError("Failed to upsert deal in Supabase")
    # region agent log
    try:
        resp2 = client.table("deals").select("id,fingerprint,created_at").eq("fingerprint", deal.fingerprint).execute()
        rows2 = getattr(resp2, "data", None)
        _debug_log(
            run_id="post",
            hypothesis_id="H1",
            location="backend/database.py:upsert_deal",
            message="Post-upsert rows with fingerprint",
            data={
                "match_count": len(rows2) if isinstance(rows2, list) else None,
                "match_ids": [r.get("id") for r in rows2] if isinstance(rows2, list) else None,
            },
        )
    except Exception:
        pass
    # endregion
    return _row_to_deal(rows[0])


def get_deals(limit: Optional[int] = None) -> List[Deal]:
    client = get_supabase_client()
    query = client.table("deals").select("*").order("created_at", desc=True)
    if limit is not None:
        query = query.limit(limit)
    response = query.execute()
    rows = getattr(response, "data", None)
    return [_row_to_deal(row) for row in rows or []]


def get_deal_by_id(deal_id: int) -> Optional[Deal]:
    client = get_supabase_client()
    response = client.table("deals").select("*").eq("id", deal_id).limit(1).execute()
    rows = getattr(response, "data", None)
    if not rows:
        return None
    return _row_to_deal(rows[0])


def delete_deal(deal_id: int) -> bool:
    client = get_supabase_client()
    response = client.table("deals").delete().eq("id", deal_id).execute()
    rows = getattr(response, "data", None)
    return bool(rows)


def update_deal(deal_id: int, payload: DealUpdate) -> Optional[Deal]:
    client = get_supabase_client()
    update_data = payload.model_dump(exclude_unset=True) if hasattr(payload, "model_dump") else payload.dict(exclude_unset=True)
    if not update_data:
        existing = get_deal_by_id(deal_id)
        return existing
    response = (
        client.table("deals")
        .update(update_data)
        .eq("id", deal_id)
        .execute()
    )
    rows = getattr(response, "data", None)
    if not rows:
        return None
    return _row_to_deal(rows[0])

