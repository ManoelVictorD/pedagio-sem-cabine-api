"""API HTTP da pedagio-sem-cabine-api.

Superfície pequena e auditável: consulta de prazo do pedágio free
flow, regra com fonte, mudanças para polling, webhook assinado de
lembrete, cache com ETag e auditoria só com contagens. Sem placa, sem
banco e sem dado pessoal persistido.
"""

from __future__ import annotations

import hashlib
import json
import logging
import time
import uuid
from collections import Counter, defaultdict, deque
from typing import Any

from fastapi import FastAPI, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

from .config import Config
from .core.cache import CacheTTL
from .core.dados import carregar_frescor, carregar_regra
from .core.prazo import (
    RODOVIAS,
    VERSAO_DADOS,
    ErroDeEntrada,
    consultar,
    entrada_de_dict,
    mudancas_desde,
)
from .core.webhook import EVENTOS, RegistroWebhooks, entregar, montar_evento

logger = logging.getLogger("pedagio_sem_cabine_api.auditoria")

DESCRICAO = (
    "Recebe rodovia, data da passagem e se tem tag e devolve vencimento "
    "do pedágio free flow, dias restantes, valor de referência com fonte "
    "e data, multa depois do prazo e lembretes sugeridos, com webhook "
    "assinado de lembrete, OpenAPI, cache com ETag e auditoria sem dado "
    "pessoal. Sem placa e sem consulta a base de terceiro."
)


class ConsultaEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rodovia: str = Field(
        examples=["anchieta-imigrantes"], description=f"Uma de: {', '.join(RODOVIAS)}"
    )
    data_passagem: str = Field(examples=["2026-12-26"], description="Data ISO da passagem")
    tem_tag: bool = Field(examples=[False], description="Se o veículo tem tag ativa")
    sentidos: int = Field(default=1, examples=[2], description="Sentidos cobrados, de 1 a 4")
    data_referencia: str | None = Field(
        default=None, examples=["2026-12-31"], description="Data ISO de referência"
    )

    @field_validator("sentidos", mode="before")
    @classmethod
    def _sentidos_sem_booleano(cls, valor: object) -> object:
        # true viraria 1 na coerção e passaria como um sentido.
        if isinstance(valor, bool):
            raise ValueError("sentidos: inteiro obrigatório")
        return valor


class WebhookEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")
    url: str = Field(examples=["https://exemplo.com.br/hooks/pedagio"])
    eventos: list[str] = Field(
        examples=[["prazo.lembrete"]], description=f"Valores entre: {', '.join(EVENTOS)}"
    )
    segredo: str = Field(description="Segredo de 16 a 200 caracteres, nunca devolvido")


def _erro(status: int, codigo: str, mensagem: str) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={"erro": {"codigo": codigo, "mensagem": mensagem}},
    )


def criar_app(config: Config | None = None) -> FastAPI:
    config = config or Config.do_ambiente()
    regra_dados = carregar_regra()
    frescor = carregar_frescor()
    cache = CacheTTL()
    webhooks = RegistroWebhooks()
    contagens: Counter[str] = Counter()

    app = FastAPI(
        title="pedagio-sem-cabine-api",
        description=DESCRICAO,
        version="1.0.0",
        docs_url="/docs",
        redoc_url=None,
    )
    historico: dict[str, deque[float]] = defaultdict(deque)

    @app.middleware("http")
    async def proteções(request: Request, call_next: Any) -> Any:
        início = time.monotonic()
        request_id = uuid.uuid4().hex
        cliente = request.client.host if request.client else "desconhecido"
        agora = time.monotonic()
        fila = historico[cliente]
        while fila and agora - fila[0] > 60:
            fila.popleft()
        if len(fila) >= config.limite_requisicoes_minuto:
            resposta = _erro(429, "limite_de_requisicoes", "Muitas requisições; tente em 1 minuto.")
            resposta.headers["Retry-After"] = "60"
            return resposta
        fila.append(agora)
        tamanho = request.headers.get("content-length")
        if tamanho and tamanho.isdigit() and int(tamanho) > config.tamanho_maximo_corpo_bytes:
            return _erro(413, "corpo_muito_grande", "Corpo acima do tamanho máximo aceito.")
        resposta = await call_next(request)
        resposta.headers["X-Request-Id"] = request_id
        resposta.headers["X-Content-Type-Options"] = "nosniff"
        resposta.headers["X-Frame-Options"] = "DENY"
        resposta.headers["Referrer-Policy"] = "no-referrer"
        if "cache-control" not in resposta.headers:
            resposta.headers["Cache-Control"] = "no-store"
        resposta.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        contagens[f"{request.method} {request.url.path} {resposta.status_code}"] += 1
        logger.info(
            "auditoria rota=%s método=%s status=%s duracao_ms=%.1f request_id=%s",
            request.url.path,
            request.method,
            resposta.status_code,
            (time.monotonic() - início) * 1000,
            request_id,
        )
        return resposta

    @app.exception_handler(ErroDeEntrada)
    async def tratar_erro_entrada(_request: Request, exc: ErroDeEntrada) -> JSONResponse:
        return _erro(422, "entrada_invalida", str(exc))

    @app.exception_handler(RequestValidationError)
    async def tratar_validacao(_request: Request, _exc: RequestValidationError) -> JSONResponse:
        return _erro(422, "entrada_invalida", "Parametros inválidos; confira a documentação.")

    @app.exception_handler(404)
    async def tratar_404(_request: Request, _exc: Exception) -> JSONResponse:
        return _erro(404, "nao_encontrado", "Rota não encontrada.")

    @app.exception_handler(405)
    async def tratar_405(_request: Request, _exc: Exception) -> JSONResponse:
        return _erro(405, "metodo_nao_permitido", "Método não permitido nesta rota.")

    def com_etag(request: Request, corpo: dict[str, Any]) -> JSONResponse:
        bruto = json.dumps(corpo, ensure_ascii=False, sort_keys=True).encode("utf-8")
        etag = '"' + hashlib.sha256(bruto).hexdigest()[:32] + '"'
        cabeçalhos = {"ETag": etag, "Cache-Control": "public, max-age=300"}
        if request.headers.get("if-none-match") == etag:
            return JSONResponse(status_code=304, content=None, headers=cabeçalhos)
        return JSONResponse(content=corpo, headers=cabeçalhos)

    @app.get("/health", tags=["operacao"])
    async def health() -> dict[str, Any]:
        return {"status": "ok", "servico": "pedagio-sem-cabine-api", "versao": "1.0.0"}

    @app.get("/v1/regra", tags=["regra"])
    async def regra(request: Request) -> JSONResponse:
        corpo = cache.obter_ou_calcular(
            "regra",
            lambda: {
                "regra": regra_dados["regra"],
                "metodologia_resumo": regra_dados["metodologia_resumo"],
                "versao_dados": VERSAO_DADOS,
                "frescor": frescor,
            },
        )
        return com_etag(request, corpo)

    @app.get("/v1/fontes", tags=["regra"])
    async def fontes(request: Request) -> JSONResponse:
        corpo = cache.obter_ou_calcular(
            "fontes", lambda: {"fontes": regra_dados["fontes"], "frescor": frescor}
        )
        return com_etag(request, corpo)

    @app.get("/v1/metodologia", tags=["regra"])
    async def metodologia() -> dict[str, Any]:
        return {
            "resumo": regra_dados["metodologia_resumo"],
            "modelo_declarado": [
                "Vencimento é a data da passagem mais 30 dias corridos para quem não tem tag.",
                "Valor de referência só onde a fonte publica: Anchieta-Imigrantes, "
                "R$ 20,30 por sentido desde 01/12/2026.",
                "Outra rodovia free flow devolve valor null com aviso, nunca zero inventado.",
                "Com tag, a cobrança vai para a fatura da tag; com cabine, paga na passagem.",
                "Multa depois do prazo: R$ 195,23 e cinco pontos, na fonte declarada.",
                "Sem placa, sem CPF e sem consulta a base de terceiro.",
            ],
            "limites": [
                "Não consulta placa, não emite boleto e não paga o pedágio por você.",
                "Não cobre desconto de usuário frequente nem tarifa por categoria fora do recorte.",
                "Webhook local em memória: reiniciar o serviço apaga assinaturas; "
                "para produção, persista no seu sistema e use /v1/mudancas.",
            ],
            "frescor": frescor,
        }

    @app.get("/v1/mudancas", tags=["regra"])
    async def mudancas(
        request: Request,
        desde: str | None = Query(default=None, examples=["2026.12.31"]),
    ) -> JSONResponse:
        corpo = mudancas_desde(desde)
        corpo["frescor"] = frescor
        return com_etag(request, corpo)

    def _consultar(dados: dict[str, Any]) -> dict[str, Any]:
        resultado = consultar(entrada_de_dict(dados))
        resultado["frescor"] = frescor
        return resultado

    @app.post("/v1/prazo", tags=["consulta"])
    async def post_prazo(entrada: ConsultaEntrada) -> dict[str, Any]:
        return _consultar(entrada.model_dump(exclude_none=True))

    @app.get("/v1/prazo", tags=["consulta"])
    async def get_prazo(
        rodovia: str = Query(examples=["anchieta-imigrantes"]),
        data_passagem: str = Query(examples=["2026-12-26"]),
        tem_tag: bool = Query(examples=[False]),
        sentidos: int = Query(default=1, examples=[2]),
        data_referencia: str | None = Query(default=None, examples=["2026-12-31"]),
    ) -> dict[str, Any]:
        dados: dict[str, Any] = {
            "rodovia": rodovia,
            "data_passagem": data_passagem,
            "tem_tag": tem_tag,
            "sentidos": sentidos,
        }
        if data_referencia is not None:
            dados["data_referencia"] = data_referencia
        return _consultar(dados)

    @app.post("/v1/webhooks", tags=["webhook"], status_code=201)
    async def registrar_webhook(entrada: WebhookEntrada) -> dict[str, Any]:
        assinatura = webhooks.registrar(entrada.url, entrada.eventos, entrada.segredo)
        return {
            "assinatura": assinatura.publica(),
            "assinatura_cabecalho": (
                "X-Pedagio-Assinatura: sha256=<hmac do corpo com o seu segredo>"
            ),
            "observacao": "Assinatura local em memória; o segredo não e devolvido.",
        }

    @app.get("/v1/webhooks", tags=["webhook"])
    async def listar_webhooks() -> dict[str, Any]:
        return {"assinaturas": webhooks.listar()}

    @app.post("/v1/webhooks/{assinatura_id}/disparar-teste", tags=["webhook"])
    async def disparar_teste(assinatura_id: str) -> JSONResponse:
        assinatura = webhooks.obter(assinatura_id)
        if assinatura is None:
            return _erro(404, "nao_encontrado", "Assinatura não encontrada.")
        evento = montar_evento("regra.teste")
        # Entrega é rede síncrona com retry limitado: fora do event loop.
        resultado = await run_in_threadpool(entregar, assinatura, evento)
        return JSONResponse(content={"evento": evento["tipo"], **resultado})

    @app.post("/v1/webhooks/{assinatura_id}/disparar-mudancas", tags=["webhook"])
    async def disparar_mudancas(
        assinatura_id: str, desde: str | None = Query(default=None)
    ) -> JSONResponse:
        assinatura = webhooks.obter(assinatura_id)
        if assinatura is None:
            return _erro(404, "nao_encontrado", "Assinatura não encontrada.")
        evento = montar_evento("regra.atualizada", desde)
        # Entrega é rede síncrona com retry limitado: fora do event loop.
        resultado = await run_in_threadpool(entregar, assinatura, evento)
        return JSONResponse(content={"evento": evento["tipo"], **resultado})

    @app.get("/v1/auditoria/resumo", tags=["operacao"])
    async def auditoria_resumo() -> dict[str, Any]:
        return {
            "contagens": dict(sorted(contagens.items())),
            "cache": cache.resumo(),
            "observacao": "Somente contagens por rota e status; sem IP, sem corpo, sem segredo.",
        }

    return app


app = criar_app()
