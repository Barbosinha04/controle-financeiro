import os
from collections.abc import Generator

# Precisa vir antes de importar o app: os testes nunca tocam no banco real.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET"] = "chave-usada-somente-nos-testes-automaticos"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture
def visitante() -> Generator[TestClient, None, None]:
    """Cliente sem login. Cada teste começa com um banco novo e vazio, só na memória."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    def get_db_teste() -> Generator[Session, None, None]:
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = get_db_teste
    with TestClient(app) as cliente:
        yield cliente
    app.dependency_overrides.clear()
    engine.dispose()


def _entrar(email: str) -> TestClient:
    cliente = TestClient(app)
    senha = "senha-de-teste"
    cliente.post("/usuarios", json={"email": email, "senha": senha})
    resposta = cliente.post("/login", data={"username": email, "password": senha})
    cliente.headers["Authorization"] = f"Bearer {resposta.json()['access_token']}"
    return cliente


@pytest.fixture
def client(visitante: TestClient) -> TestClient:
    """Cliente já logado. Depende de `visitante` para usar o banco de teste."""
    return _entrar("cliente@example.com")


@pytest.fixture
def outro_client(visitante: TestClient) -> TestClient:
    return _entrar("outro@example.com")
