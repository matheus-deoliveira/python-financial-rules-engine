from fastapi import APIRouter, Depends

from src.api.dependencies import get_idempotency_service
from src.domain.rules_engine import build_analise_credito_chain
from src.domain.schemas import CreditRequest, CreditResponse
from src.infrastructure.redis_cache import RedisIdempotencyService

router = APIRouter(prefix="/api/v1/credit", tags=["Análise de Crédito"])


@router.post("/analyze", response_model=CreditResponse)
async def analyze_credit(
    request: CreditRequest,
    cache_service: RedisIdempotencyService = Depends(get_idempotency_service),
) -> CreditResponse:
    request_dict = request.model_dump()
    
    # 1. Tentar pegar do cache
    cached_value = await cache_service.get_cached_result(request_dict)
    if cached_value:
        return CreditResponse(**cached_value)

    # 2. Processar Regras de Negócio (Chain of Responsibility)
    chain = build_analise_credito_chain()
    is_approved, reason = chain.validate(request)
    
    status = "APROVADO" if is_approved else "REJEITADO"
    
    response = CreditResponse(status=status, reason=reason)
    
    # 3. Salvar no cache (idempotência 10 minutos)
    await cache_service.set_cached_result(request_dict, response.model_dump())
    
    return response
