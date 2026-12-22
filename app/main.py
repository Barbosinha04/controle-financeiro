from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse

from app.erros import ErroDaApi
from app.routes import categorias, saldo, transacoes, usuarios

app = FastAPI(title="Controle Financeiro")
app.include_router(usuarios.router)
app.include_router(categorias.router)
app.include_router(transacoes.router)
app.include_router(saldo.router)


@app.get("/", include_in_schema=False)
def inicio() -> RedirectResponse:
    """Quem abre o endereço principal cai direto na documentação."""
    return RedirectResponse("/docs")


@app.get("/saude", tags=["Servidor"])
def saude() -> dict[str, str]:
    """Usado pelo servidor para saber se a API está no ar."""
    return {"status": "ok"}


@app.exception_handler(ErroDaApi)
def erro_da_api(_: Request, erro: ErroDaApi) -> JSONResponse:
    return JSONResponse(status_code=erro.status_code, content={"detail": erro.detail})
