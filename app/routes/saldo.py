import datetime as dt
from typing import Annotated

from fastapi import APIRouter, Query

from app.dependencias import Db, UsuarioAtual
from app.schemas.saldo import Saldo, SaldoMensal
from app.services import saldo as servico

router = APIRouter(prefix="/saldo", tags=["Saldo"])


@router.get("")
def geral(db: Db, usuario: UsuarioAtual) -> Saldo:
    """Receitas, despesas e saldo de todo o período."""
    return servico.geral(db, usuario.id)


@router.get("/mensal")
def mensal(
    db: Db,
    usuario: UsuarioAtual,
    ano: Annotated[int | None, Query(ge=1, le=9999)] = None,
    mes: Annotated[int | None, Query(ge=1, le=12)] = None,
) -> SaldoMensal:
    """Saldo de um mês e o gasto de cada categoria. Sem ano ou mês, usa o atual."""
    hoje = dt.date.today()
    return servico.mensal(db, usuario.id, ano or hoje.year, mes or hoje.month)
