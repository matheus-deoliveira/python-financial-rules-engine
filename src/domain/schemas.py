from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class CreditRequest(BaseModel):
    user_id: UUID = Field(..., description="Identificador único do usuário")
    requested_amount: Decimal = Field(..., gt=0, description="Valor solicitado em R$")
    installments: int = Field(..., ge=1, le=60, description="Número de parcelas")
    monthly_income: Decimal = Field(..., gt=0, description="Renda mensal em R$")
    credit_score: int = Field(..., ge=0, le=1000, description="Score de crédito (0 a 1000)")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "user_id": "a3b9090b-163f-4e08-9df2-5d97aa89dcba",
                    "requested_amount": 5000,
                    "installments": 12,
                    "monthly_income": 4500,
                    "credit_score": 700
                }
            ]
        }
    }


class CreditResponse(BaseModel):
    status: str = Field(..., description="Status da análise (APROVADO ou REJEITADO)")
    reason: Optional[str] = Field(None, description="Motivo em caso de rejeição")


class RateRequest(BaseModel):
    user_id: UUID = Field(..., description="Identificador único do usuário")
    requested_amount: Decimal = Field(..., gt=0, description="Valor solicitado em R$")
    credit_score: int = Field(..., ge=0, le=1000, description="Score de crédito (0 a 1000)")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "user_id": "a3b9090b-163f-4e08-9df2-5d97aa89dcba",
                    "requested_amount": 18000,
                    "credit_score": 480
                }
            ]
        }
    }


class RateResponse(BaseModel):
    final_rate: Decimal = Field(..., description="Taxa de juros final calculada (% a.m.)")
    strategy_used: str = Field(..., description="Estratégia de taxa aplicada")
