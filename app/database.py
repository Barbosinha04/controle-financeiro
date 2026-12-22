from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Classe mãe de todas as tabelas."""


def get_db() -> Generator[Session, None, None]:
    """Abre uma sessão por pedido e fecha no final, mesmo se der erro."""
    with SessionLocal() as db:
        yield db
