"""adiciona limite mensal opcional nas categorias

Revision ID: 0004
Revises: 0003
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = '0004'
down_revision: str | None = '0003'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Aceita vazio: as categorias que já existem ficam sem limite.
    with op.batch_alter_table('categorias') as tabela:
        tabela.add_column(
            sa.Column('limite_mensal', sa.Numeric(precision=12, scale=2), nullable=True)
        )
        tabela.create_check_constraint(
            'ck_categorias_limite_positivo', 'limite_mensal > 0'
        )


def downgrade() -> None:
    with op.batch_alter_table('categorias') as tabela:
        tabela.drop_constraint('ck_categorias_limite_positivo', type_='check')
        tabela.drop_column('limite_mensal')
