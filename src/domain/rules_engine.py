from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Optional, Tuple

from src.domain.schemas import CreditRequest


class AnaliseCreditoRule(ABC):
    """Base interface for Chain of Responsibility"""
    
    def __init__(self):
        self._next_rule: Optional["AnaliseCreditoRule"] = None

    def set_next(self, rule: "AnaliseCreditoRule") -> "AnaliseCreditoRule":
        self._next_rule = rule
        return rule

    @abstractmethod
    def validate(self, request: CreditRequest) -> Tuple[bool, Optional[str]]:
        if self._next_rule is not None:
            return self._next_rule.validate(request)
        return True, None


class RegraScore(AnaliseCreditoRule):
    """
    Reject when the credit score is below 300.
    """
    def validate(self, request: CreditRequest) -> Tuple[bool, Optional[str]]:
        if request.credit_score < 300:
            return False, "Score muito baixo"
        return super().validate(request)


class RegraComprometimentoRenda(AnaliseCreditoRule):
    """
    The installment must not exceed 30% of monthly income.
    """
    def validate(self, request: CreditRequest) -> Tuple[bool, Optional[str]]:
        valor_parcela = request.requested_amount / request.installments
        if valor_parcela > (request.monthly_income * Decimal("0.3")):
            return False, "Comprometimento de renda excessivo"
        return super().validate(request)


class RegraValorMaximo(AnaliseCreditoRule):
    """
    With a credit score below 500, the requested amount must not exceed R$ 10,000.00.
    """
    def validate(self, request: CreditRequest) -> Tuple[bool, Optional[str]]:
        if request.credit_score < 500 and request.requested_amount > Decimal("10000"):
            return False, "Valor solicitado excede o limite para o score de crédito"
        return super().validate(request)


def build_analise_credito_chain() -> AnaliseCreditoRule:
    """Build and return the credit validation chain"""
    regra_score = RegraScore()
    regra_renda = RegraComprometimentoRenda()
    regra_valor = RegraValorMaximo()

    regra_score.set_next(regra_renda).set_next(regra_valor)
    return regra_score
