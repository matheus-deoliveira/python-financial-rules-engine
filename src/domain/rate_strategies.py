from abc import ABC, abstractmethod
from decimal import Decimal

from src.domain.schemas import RateRequest


class RateStrategy(ABC):
    """Base interface for Strategy Pattern"""
    
    @property
    @abstractmethod
    def base_rate(self) -> Decimal:
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    def calculate(self, request: RateRequest) -> Decimal:
        # Calcular agravo (additional rate)
        agravo = Decimal("0")
        if request.requested_amount > Decimal("10000"):
            excesso = request.requested_amount - Decimal("10000")
            steps = int(excesso / Decimal("5000"))
            agravo = Decimal("0.1") * Decimal(steps)
        
        return self.base_rate + agravo


class PrimeClientStrategy(RateStrategy):
    """Credit Score > 800"""
    @property
    def base_rate(self) -> Decimal:
        return Decimal("1.5")
    
    @property
    def name(self) -> str:
        return "PrimeClientStrategy"


class StandardClientStrategy(RateStrategy):
    """Credit Score entre 500 e 800"""
    @property
    def base_rate(self) -> Decimal:
        return Decimal("2.5")
    
    @property
    def name(self) -> str:
        return "StandardClientStrategy"


class HighRiskStrategy(RateStrategy):
    """Credit Score < 500"""
    @property
    def base_rate(self) -> Decimal:
        return Decimal("4.0")
    
    @property
    def name(self) -> str:
        return "HighRiskStrategy"


class RateStrategySelector:
    """Seleciona dinamicamente a estratégia correta"""
    
    @staticmethod
    def select_strategy(score: int) -> RateStrategy:
        if score > 800:
            return PrimeClientStrategy()
        elif 500 <= score <= 800:
            return StandardClientStrategy()
        else:
            return HighRiskStrategy()
