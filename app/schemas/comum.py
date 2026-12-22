from decimal import Decimal
from typing import Annotated

from pydantic import Field

# Maior número que cabe numa coluna id (inteiro) do PostgreSQL.
MAIOR_ID = 2_147_483_647

# Dinheiro: positivo, até 12 dígitos, no máximo 2 casas decimais.
Valor = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]
