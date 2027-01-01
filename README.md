# Motor de Regras Financeiras (Credit & Rate Engine API)

![Python Version](https://img.shields.io/badge/python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-green)
![Redis](https://img.shields.io/badge/Redis-Cache-red)
[![CI](https://github.com/matheus-deoliveira/python-financial-rules-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/matheus-deoliveira/python-financial-rules-engine/actions)

**In short (English):** an API that runs credit rules in a chain (each rule can reject or pass to the next one) and picks the interest rate by customer risk. Credit analysis responses are cached in Redis for 10 minutes. Python, FastAPI and pytest. The rules are examples, for study.

## Descrição do Projeto

Este é um projeto construído e planejado para atuar como uma **API Assíncrona de Validação de Crédito e Cálculo de Taxas Financeiras**. A análise de crédito guarda cada resposta no Redis por 10 minutos, e uma solicitação idêntica nesse período recebe a resposta guardada. A arquitetura empregada isola os domínios seguindo princípios táticos modulares.

## Por que os Padrões Foram Escolhidos?

Este projeto tira vantagem de padrões de projeto de Engenharia de Software:
- **Domain-Driven Design (DDD):** A divisão base baseada em infraestrutura, domínio e roteamento web garante que nossa lógica pura não se amarre ao Framework API escolhido.
- **Chain of Responsibility Pattern:** Permite que regras para análise de aprovação de crédito sejam criadas e validadas escalonadamente. Em modelo tradicional, isso seria transformado em if/else de alta complexidade ciclomática. Aqui a manutenção (como colocar nova regra Blacklist) é isolada e linear (SOLID).
- **Strategy Pattern:** Para os cálculos dinâmicos de taxa: Cada grupo de clientes e risco (ex: Prime, Secundário, Alto Risco) tem uma representação polimórfica (através de Interface).

## Arquitetura Simplificada

```mermaid
graph TD;
    A[Credit Analyze API Request] ---> B{Possui Cache?};
    B -- Yes --> C[Return cached Approval/Rejection Response];
    B -- No --> D[Build Validation Chain];
    D --> E[1. Regra de Score]
    E --> F[2. Regra de Renda]
    F --> G[3. Regra de Valor Máx]
    G --> H[Response];
    H --> I[Save to Cache]
```

## Setup e Requisitos

### Pré-requisitos
- **Docker** e **Docker Compose**
- *(Opcional)* Python 3.11+ via `poetry` para dev local.

### Como Executar Múltiplos Testes Rápidos e Instanciar?

A forma mais recomendada de operar este serviço é via Docker Compose.

```bash
docker-compose build
docker-compose up -d
```
> A aplicação estará viva e disponível no seu localhost, porta 8000. \
> Experimente acessar à doc nativa em: `http://localhost:8000/docs`

Se deseja depuração ativa ou desenvolvimento unitário (através do Poetry ou fallback txt):
```bash
poetry install
poetry run uvicorn src.main:app --reload
```

## Como utilizar: cURL Requests

**1. Analisando uma solicitação de crédito viável:**
```bash
curl -X POST http://localhost:8000/api/v1/credit/analyze \
     -H "Content-Type: application/json" \
     -d '{
       "user_id": "a3b9090b-163f-4e08-9df2-5d97aa89dcba",
       "requested_amount": 5000,
       "installments": 12,
       "monthly_income": 4500,
       "credit_score": 700
     }'
```

**2. Calculando a taxa aplicável aos parâmetros de um cliente ("High Risk"):**
```bash
curl -X POST http://localhost:8000/api/v1/rates/calculate \
     -H "Content-Type: application/json" \
     -d '{
       "user_id": "a3b9090b-163f-4e08-9df2-5d97aa89dcba",
       "requested_amount": 18000,
       "credit_score": 480
     }'
```

## Testes Unitários e Integração Assíncronos

O projeto tem testes assíncronos com `pytest`. Para rodar:
```bash
poetry run pytest -v
# Ou em fallback environment
pytest -v
```
