import datetime as dt
from decimal import Decimal

from sqlalchemy import CheckConstraint, Date, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Transacao(Base):
    __tablename__ = "transacoes"
    # O banco também confere: é a última proteção se algo escapar da API.
    __table_args__ = (
        CheckConstraint("valor > 0", name="ck_transacoes_valor_positivo"),
        CheckConstraint(
            "tipo IN ('receita', 'despesa')", name="ck_transacoes_tipo_valido"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", name="fk_transacoes_usuario_id"), index=True
    )
    categoria_id: Mapped[int | None] = mapped_column(
        ForeignKey("categorias.id", name="fk_transacoes_categoria_id"), index=True
    )
    descricao: Mapped[str] = mapped_column(String(200))
    valor: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    tipo: Mapped[str] = mapped_column(String(10))
    data: Mapped[dt.date] = mapped_column(Date)
