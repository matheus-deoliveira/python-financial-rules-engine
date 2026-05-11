import hashlib
import json
import logging
from typing import Optional

from redis.asyncio import Redis

logger = logging.getLogger(__name__)


class RedisIdempotencyService:
    """Serviço de Cache para controle de Idempotência via Redis"""

    def __init__(self, redis_client: Redis):
        self.redis = redis_client

    def _generate_hash(self, payload_dict: dict) -> str:
        payload_str = json.dumps(payload_dict, sort_keys=True, default=str)
        return hashlib.md5(payload_str.encode("utf-8")).hexdigest()

    async def get_cached_result(self, payload_dict: dict) -> Optional[dict]:
        """Verifica se existe um resultado em cache"""
        request_hash = self._generate_hash(payload_dict)
        try:
            cached_data = await self.redis.get(f"idempotency:{request_hash}")
            if cached_data:
                logger.info("Retornando resultado do cache (idempotência).")
                return json.loads(cached_data)
        except Exception as e:
            logger.error(f"Erro ao acessar Redis: {e}")
        return None

    async def set_cached_result(self, payload_dict: dict, result: dict, ttl_seconds: int = 600) -> None:
        """Salva o resultado em cache por 10 minutos (600s) default"""
        request_hash = self._generate_hash(payload_dict)
        try:
            await self.redis.setex(
                f"idempotency:{request_hash}",
                ttl_seconds,
                json.dumps(result)
            )
        except Exception as e:
            logger.error(f"Erro ao salvar no Redis: {e}")
