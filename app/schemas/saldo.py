from decimal import Decimal

from pydantic import BaseModel


class Saldo(BaseModel):
    receitas: Decimal
    despesas: Decimal
    saldo: Decimal


class CategoriaNoMes(BaseModel):
    id: int
    nome: str
    gasto: Decimal
    limite_mensal: Decimal | None
    # Quanto ainda pode gastar. Fica negativo se passou do limite.
    restante: Decimal | None
    estourou: bool


class SaldoMensal(Saldo):
    ano: int
    mes: int
    categorias: list[CategoriaNoMes]
