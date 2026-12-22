import calendar
import datetime as dt
from decimal import Decimal

from sqlalchemy import ColumnElement, func, select
from sqlalchemy.orm import Session

from app.models import Categoria, Transacao
from app.schemas.saldo import CategoriaNoMes, Saldo, SaldoMensal

CENTAVOS = Decimal("0.01")


def _dinheiro(valor: Decimal | None) -> Decimal:
    return (valor or Decimal(0)).quantize(CENTAVOS)


def _saldo(db: Session, filtros: list[ColumnElement[bool]]) -> Saldo:
    consulta = (
        select(Transacao.tipo, func.sum(Transacao.valor))
        .where(*filtros)
        .group_by(Transacao.tipo)
    )
    totais = {tipo: total for tipo, total in db.execute(consulta)}
    receitas = _dinheiro(totais.get("receita"))
    despesas = _dinheiro(totais.get("despesa"))
    return Saldo(receitas=receitas, despesas=despesas, saldo=receitas - despesas)


def geral(db: Session, usuario_id: int) -> Saldo:
    """Soma de todas as transações, de todos os meses."""
    return _saldo(db, [Transacao.usuario_id == usuario_id])


def mensal(db: Session, usuario_id: int, ano: int, mes: int) -> SaldoMensal:
    """Saldo do mês e quanto cada categoria gastou perto do seu limite."""
    ultimo_dia = calendar.monthrange(ano, mes)[1]
    filtros = [
        Transacao.usuario_id == usuario_id,
        Transacao.data.between(dt.date(ano, mes, 1), dt.date(ano, mes, ultimo_dia)),
    ]

    gastos = db.execute(
        select(Transacao.categoria_id, func.sum(Transacao.valor))
        .where(*filtros, Transacao.tipo == "despesa")
        .group_by(Transacao.categoria_id)
    )
    gastos_por_categoria = {categoria_id: total for categoria_id, total in gastos}
    categorias = db.scalars(
        select(Categoria)
        .where(Categoria.usuario_id == usuario_id)
        .order_by(func.lower(Categoria.nome))
    ).all()

    por_categoria = []
    for categoria in categorias:
        gasto = _dinheiro(gastos_por_categoria.get(categoria.id))
        limite = categoria.limite_mensal
        por_categoria.append(
            CategoriaNoMes(
                id=categoria.id,
                nome=categoria.nome,
                gasto=gasto,
                limite_mensal=limite,
                restante=None if limite is None else limite - gasto,
                estourou=limite is not None and gasto > limite,
            )
        )

    return SaldoMensal(
        ano=ano,
        mes=mes,
        **_saldo(db, filtros).model_dump(),
        categorias=por_categoria,
    )
