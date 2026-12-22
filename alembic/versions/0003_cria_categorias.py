"""cria categorias e permite ligar cada transacao a uma delas

Revision ID: 0003
Revises: 0002
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = '0003'
down_revision: str | None = '0002'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        'categorias',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('usuario_id', sa.Integer(), nullable=False),
        sa.Column('nome', sa.String(length=50), nullable=False),
        sa.ForeignKeyConstraint(
            ['usuario_id'], ['usuarios.id'], name='fk_categorias_usuario_id'
        ),
        sa.PrimaryKeyConstraint('id'),
    )
    # Mesmo nome com maiúsculas diferentes conta como repetido.
    op.create_index(
        'uq_categorias_usuario_nome',
        'categorias',
        ['usuario_id', sa.text('lower(nome)')],
        unique=True,
    )
    # A coluna aceita vazio, então as transações que já existem continuam valendo.
    with op.batch_alter_table('transacoes') as tabela:
        tabela.add_column(sa.Column('categoria_id', sa.Integer(), nullable=True))
        tabela.create_foreign_key(
            'fk_transacoes_categoria_id', 'categorias', ['categoria_id'], ['id']
        )
        tabela.create_index('ix_transacoes_categoria_id', ['categoria_id'])


def downgrade() -> None:
    with op.batch_alter_table('transacoes') as tabela:
        tabela.drop_index('ix_transacoes_categoria_id')
        tabela.drop_constraint('fk_transacoes_categoria_id', type_='foreignkey')
        tabela.drop_column('categoria_id')
    op.drop_index('uq_categorias_usuario_nome', table_name='categorias')
    op.drop_table('categorias')
