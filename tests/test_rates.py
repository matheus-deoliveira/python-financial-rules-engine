import pytest
from uuid import uuid4
from httpx import AsyncClient, ASGITransport

from src.main import app

@pytest.fixture
def base_rate_payload():
    return {
        "user_id": str(uuid4()),
        "requested_amount": 8000.0,
        "credit_score": 850
    }

@pytest.mark.asyncio
async def test_calculate_prime_rate(base_rate_payload):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/v1/rates/calculate", json=base_rate_payload)
    
    assert response.status_code == 200
    data = response.json()
    assert data["final_rate"] == "1.5"
    assert data["strategy_used"] == "PrimeClientStrategy"


@pytest.mark.asyncio
async def test_calculate_standard_rate_with_penalty(base_rate_payload):
    payload = base_rate_payload.copy()
    payload["credit_score"] = 600
    payload["requested_amount"] = 15000.0  # 1 step de excedente (R$ 5.000 acima dos 10.000)
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/v1/rates/calculate", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    # Padrão: 2.5 + Agravo (1 step de 5k: +0.1) = 2.6
    assert float(data["final_rate"]) == 2.6
    assert data["strategy_used"] == "StandardClientStrategy"

@pytest.mark.asyncio
async def test_calculate_high_risk_rate(base_rate_payload):
    payload = base_rate_payload.copy()
    payload["credit_score"] = 400
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/v1/rates/calculate", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert float(data["final_rate"]) == 4.0
    assert data["strategy_used"] == "HighRiskStrategy"
