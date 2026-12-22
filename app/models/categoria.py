from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Categoria(Base):
    __tablename__ = "categorias"
    __table_args__ = (
        CheckConstraint(
            "limite_mensal > 0", name="ck_categorias_limite_positivo"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", name="fk_categorias_usuario_id")
    )
    nome: Mapped[str] = mapped_column(String(50))
    limite_mensal: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))


# Um usuário não pode ter duas categorias com o mesmo nome,
# sem diferenciar maiúsculas ("Mercado" e "mercado" são a mesma).
Index(
    "uq_categorias_usuario_nome",
    Categoria.usuario_id,
    func.lower(Categoria.nome),
    unique=True,
)
