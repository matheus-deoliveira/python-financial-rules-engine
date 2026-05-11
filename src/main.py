import logging

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.requests import Request
from pydantic import ValidationError

from src.api.dependencies import lifespan
from src.api.routers import credit, rates

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Motor de Regras Financeiras API",
    description="API com padrões DDD, Chain of Responsibility e Strategy.",
    version="1.0.0",
    lifespan=lifespan
)

# Exception handlers globais
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logging.error(f"Erro inesperado: {exc}")
    return JSONResponse(
        status_code=500,
        content={"message": "Erro interno no servidor."},
    )

@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    return JSONResponse(
        status_code=422,
        content={"message": "Erro de validação de dados.", "details": exc.errors()},
    )


# Registrando roteadores
app.include_router(credit.router)
app.include_router(rates.router)


@app.get("/health", tags=["Geral"])
async def health_check():
    return {"status": "ok"}
