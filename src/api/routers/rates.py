from fastapi import APIRouter

from src.domain.rate_strategies import RateStrategySelector
from src.domain.schemas import RateRequest, RateResponse

router = APIRouter(prefix="/api/v1/rates", tags=["Cálculo de Taxas"])


@router.post("/calculate", response_model=RateResponse)
async def calculate_rates(request: RateRequest) -> RateResponse:
    # 1. Select the strategy from the score
    strategy = RateStrategySelector.select_strategy(request.credit_score)
    
    # 2. Calculate the final rate
    final_rate = strategy.calculate(request)
    
    return RateResponse(
        final_rate=final_rate,
        strategy_used=strategy.name
    )
