"""cria usuarios e liga cada transacao ao seu dono

Revision ID: 0002
Revises: 0001
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import context, op


revision: str = '0002'
down_revision: str | None = '0001'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Transações antigas não têm dono: melhor parar aqui do que apagar ou adivinhar.
    if not context.is_offline_mode() and op.get_bind().scalar(
        sa.text("SELECT COUNT(*) FROM transacoes")
    ):
        raise RuntimeError(
            "Há transações sem dono no banco. Decida o que fazer com elas "
            "antes de rodar esta migração."
        )

    op.create_table(
        'usuarios',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=254), nullable=False),
        sa.Column('senha_hash', sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
    )
    # batch: o SQLite não sabe adicionar chave estrangeira em tabela pronta.
    with op.batch_alter_table('transacoes') as tabela:
        tabela.add_column(sa.Column('usuario_id', sa.Integer(), nullable=False))
        tabela.create_foreign_key(
            'fk_transacoes_usuario_id', 'usuarios', ['usuario_id'], ['id']
        )
        tabela.create_index('ix_transacoes_usuario_id', ['usuario_id'])


def downgrade() -> None:
    with op.batch_alter_table('transacoes') as tabela:
        tabela.drop_index('ix_transacoes_usuario_id')
        tabela.drop_constraint('fk_transacoes_usuario_id', type_='foreignkey')
        tabela.drop_column('usuario_id')
    op.drop_table('usuarios')
