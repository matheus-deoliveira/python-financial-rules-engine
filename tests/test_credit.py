from decimal import Decimal
from uuid import uuid4

import pytest
from httpx import AsyncClient, ASGITransport

from src.main import app
from src.api.dependencies import get_idempotency_service
from src.domain.schemas import CreditRequest

class MockRedisCache:
    async def get_cached_result(self, payload_dict):
        return None

    async def set_cached_result(self, payload, result):
        pass

app.dependency_overrides[get_idempotency_service] = lambda: MockRedisCache()

@pytest.fixture
def base_credit_payload():
    return {
        "user_id": str(uuid4()),
        "requested_amount": 5000.0,
        "installments": 10,
        "monthly_income": 3000.0,
        "credit_score": 600
    }

@pytest.mark.asyncio
async def test_credit_analysis_approved(base_credit_payload):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/v1/credit/analyze", json=base_credit_payload)
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "APROVADO"
    assert data["reason"] is None


@pytest.mark.asyncio
async def test_credit_analysis_rejected_low_score(base_credit_payload):
    payload = base_credit_payload.copy()
    payload["credit_score"] = 250
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/v1/credit/analyze", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "REJEITADO"
    assert data["reason"] == "Score muito baixo"


@pytest.mark.asyncio
async def test_credit_analysis_rejected_income_commitment(base_credit_payload):
    payload = base_credit_payload.copy()
    payload["requested_amount"] = 8000.0
    payload["installments"] = 2  # Installment = 4000, above 30% of the 3000 income (900)
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/v1/credit/analyze", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "REJEITADO"
    assert data["reason"] == "Comprometimento de renda excessivo"
