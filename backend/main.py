from __future__ import annotations

from datetime import date
import json
import time
from typing import List, Optional

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from . import agent
from .database import Deal, DealCreate, DealUpdate, delete_deal, get_deal_by_id, get_deals, update_deal, upsert_deal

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


class AnalyzeRequest(BaseModel):
    transcript: str


class DealUpdateRequest(BaseModel):
    customer_id: Optional[str] = None
    contact_name: Optional[str] = None
    contact_title: Optional[str] = None
    company_name: Optional[str] = None
    deal_stage: Optional[str] = None
    deal_amount: Optional[float] = None
    currency: Optional[str] = None
    client_concerns: Optional[List[str]] = None
    action_items: Optional[List[str]] = None
    sentiment: Optional[str] = None
    next_meeting_date: Optional[str] = None


def get_app() -> FastAPI:
    app = FastAPI(title="Sales Agent Demo", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health() -> dict:
        """Return server status for load balancers and monitoring."""
        return {"status": "ok"}

    @app.post("/analyze", response_model=Deal)
    def analyze(request: AnalyzeRequest) -> Deal:
        if not request.transcript.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Transcript must not be empty.",
            )

        # region agent log
        _debug_log(
            run_id="pre",
            hypothesis_id="H2",
            location="backend/main.py:/analyze",
            message="Analyze request received",
            data={
                "transcript_len": len(request.transcript),
                "transcript_stripped_len": len(request.transcript.strip()),
                "has_leading_ws": request.transcript[:1].isspace() if request.transcript else None,
                "has_trailing_ws": request.transcript[-1:].isspace() if request.transcript else None,
            },
        )
        # endregion
        deal_create: DealCreate = agent.analyze_transcript(request.transcript)
        stored = upsert_deal(deal_create)
        # region agent log
        _debug_log(
            run_id="post",
            hypothesis_id="H2",
            location="backend/main.py:/analyze",
            message="Analyze stored deal",
            data={
                "stored_id": stored.id,
                "fingerprint": stored.fingerprint,
                "created_at": stored.created_at.isoformat() if getattr(stored, "created_at", None) else None,
            },
        )
        # endregion
        return stored

    @app.get("/deals", response_model=List[Deal])
    def list_deals() -> List[Deal]:
        return get_deals()

    @app.get("/deals/{deal_id}", response_model=Deal)
    def get_deal(deal_id: int) -> Deal:
        deal = get_deal_by_id(deal_id)
        if deal is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deal not found")
        return deal

    @app.delete("/deals/{deal_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete(deal_id: int) -> None:
        success = delete_deal(deal_id)
        if not success:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deal not found")

    @app.put("/deals/{deal_id}", response_model=Deal)
    def update(deal_id: int, payload: DealUpdateRequest) -> Deal:
        next_date = None
        if payload.next_meeting_date is not None:
            try:
                next_date = date.fromisoformat(payload.next_meeting_date)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="next_meeting_date must be YYYY-MM-DD",
                )
        update_model = DealUpdate(
            customer_id=payload.customer_id,
            contact_name=payload.contact_name,
            contact_title=payload.contact_title,
            company_name=payload.company_name,
            deal_stage=payload.deal_stage,
            deal_amount=payload.deal_amount,
            currency=payload.currency,
            client_concerns=payload.client_concerns,
            action_items=payload.action_items,
            sentiment=payload.sentiment,
            next_meeting_date=next_date,
        )
        updated = update_deal(deal_id, update_model)
        if updated is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deal not found")
        return updated

    return app


app = get_app()

