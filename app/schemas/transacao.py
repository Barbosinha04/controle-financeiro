import datetime as dt
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.schemas.comum import MAIOR_ID, Valor

Descricao = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)
]


class TransacaoEntrada(BaseModel):
    """O que o cliente envia."""

    descricao: Descricao
    valor: Valor
    tipo: Literal["receita", "despesa"]
    data: dt.date
    # Opcional: sem categoria, a transação fica "sem categoria".
    categoria_id: Annotated[int, Field(ge=1, le=MAIOR_ID)] | None = None


class TransacaoSaida(BaseModel):
    """O que a API devolve."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    descricao: str
    valor: Decimal
    tipo: Literal["receita", "despesa"]
    data: dt.date
    categoria_id: int | None


class FiltroTransacoes(BaseModel):
    """Filtros e paginação da listagem. Todos são opcionais."""

    # Parâmetro com nome errado (ex.: ?tipoo=) dá erro em vez de ser ignorado.
    model_config = ConfigDict(extra="forbid")

    tipo: Literal["receita", "despesa"] | None = None
    categoria_id: Annotated[int, Field(ge=1, le=MAIOR_ID)] | None = None
    data_inicio: dt.date | None = None
    data_fim: dt.date | None = None
    # Procura o texto dentro da descrição, sem diferenciar maiúsculas.
    busca: Descricao | None = None
    pagina: Annotated[int, Field(ge=1, le=MAIOR_ID)] = 1
    tamanho: Annotated[int, Field(ge=1, le=100)] = 50

    @model_validator(mode="after")
    def _periodo_valido(self) -> "FiltroTransacoes":
        if self.data_inicio and self.data_fim and self.data_inicio > self.data_fim:
            raise ValueError("data_inicio não pode ser depois de data_fim")
        return self


class PaginaDeTransacoes(BaseModel):
    itens: list[TransacaoSaida]
    total: int  # quantas transações passam nos filtros, somando todas as páginas
    pagina: int
    tamanho: int
    paginas: int
