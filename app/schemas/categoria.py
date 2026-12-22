from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.schemas.comum import Valor

Nome = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)
]


class CategoriaEntrada(BaseModel):
    nome: Nome
    # Opcional: quanto se pode gastar por mês nesta categoria.
    limite_mensal: Valor | None = None


class CategoriaSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    limite_mensal: Decimal | None
