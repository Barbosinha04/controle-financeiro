from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.dependencias import Db, UsuarioAtual
from app.models import Transacao
from app.schemas.comum import MAIOR_ID
from app.schemas.transacao import (
    FiltroTransacoes,
    PaginaDeTransacoes,
    TransacaoEntrada,
    TransacaoSaida,
)
from app.services import transacoes as servico

router = APIRouter(prefix="/transacoes", tags=["Transações"])

TransacaoId = Annotated[int, Path(ge=1, le=MAIOR_ID)]


@router.post("", response_model=TransacaoSaida, status_code=status.HTTP_201_CREATED)
def criar(dados: TransacaoEntrada, db: Db, usuario: UsuarioAtual) -> Transacao:
    return servico.criar(db, usuario.id, dados)


@router.get("")
def listar(
    filtro: Annotated[FiltroTransacoes, Query()], db: Db, usuario: UsuarioAtual
) -> PaginaDeTransacoes:
    return servico.listar(db, usuario.id, filtro)


@router.get("/{transacao_id}", response_model=TransacaoSaida)
def buscar(transacao_id: TransacaoId, db: Db, usuario: UsuarioAtual) -> Transacao:
    return servico.buscar(db, usuario.id, transacao_id)


@router.put("/{transacao_id}", response_model=TransacaoSaida)
def atualizar(
    transacao_id: TransacaoId, dados: TransacaoEntrada, db: Db, usuario: UsuarioAtual
) -> Transacao:
    return servico.atualizar(db, usuario.id, transacao_id, dados)


@router.delete("/{transacao_id}", status_code=status.HTTP_204_NO_CONTENT)
def apagar(transacao_id: TransacaoId, db: Db, usuario: UsuarioAtual) -> None:
    servico.apagar(db, usuario.id, transacao_id)
