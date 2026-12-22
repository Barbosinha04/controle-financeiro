import datetime as dt

import jwt
import pytest
from fastapi.testclient import TestClient

from app.config import settings
from tests.test_transacoes import MERCADO

ANA = {"email": "ana@example.com", "senha": "senha-da-ana"}


def test_cadastro_nao_devolve_a_senha(visitante: TestClient) -> None:
    resposta = visitante.post("/usuarios", json=ANA)
    assert resposta.status_code == 201
    assert resposta.json() == {"id": resposta.json()["id"], "email": ANA["email"]}


def test_email_repetido_devolve_409(visitante: TestClient) -> None:
    visitante.post("/usuarios", json=ANA)
    repetido = ANA | {"email": "ANA@example.com"}
    assert visitante.post("/usuarios", json=repetido).status_code == 409


@pytest.mark.parametrize("erro", [{"email": "ana"}, {"senha": "curta"}])
def test_recusa_cadastro_invalido(visitante: TestClient, erro: dict) -> None:
    assert visitante.post("/usuarios", json=ANA | erro).status_code == 422


@pytest.mark.parametrize(
    ("email", "senha", "status"),
    [
        (ANA["email"], ANA["senha"], 200),
        ("ANA@example.com", ANA["senha"], 200),
        (ANA["email"], "senha-errada", 401),
        ("ninguem@example.com", ANA["senha"], 401),
    ],
)
def test_login(visitante: TestClient, email: str, senha: str, status: int) -> None:
    visitante.post("/usuarios", json=ANA)
    resposta = visitante.post("/login", data={"username": email, "password": senha})
    assert resposta.status_code == status


def test_mostra_o_usuario_logado(client: TestClient) -> None:
    assert client.get("/usuarios/eu").json()["email"] == "cliente@example.com"


@pytest.mark.parametrize(
    ("metodo", "endereco"),
    [
        ("GET", "/usuarios/eu"),
        ("GET", "/transacoes"),
        ("POST", "/transacoes"),
        ("GET", "/transacoes/1"),
        ("PUT", "/transacoes/1"),
        ("DELETE", "/transacoes/1"),
        ("GET", "/categorias"),
        ("POST", "/categorias"),
        ("GET", "/categorias/1"),
        ("PUT", "/categorias/1"),
        ("DELETE", "/categorias/1"),
        ("GET", "/saldo"),
        ("GET", "/saldo/mensal"),
    ],
)
def test_sem_login_devolve_401(
    visitante: TestClient, metodo: str, endereco: str
) -> None:
    assert visitante.request(metodo, endereco).status_code == 401


@pytest.mark.parametrize(
    ("chave", "minutos"), [(settings.jwt_secret, -1), ("outra-chave" * 4, 5)]
)
def test_recusa_token_vencido_ou_falso(
    client: TestClient, chave: str, minutos: int
) -> None:
    id_ = client.get("/usuarios/eu").json()["id"]
    expira = dt.datetime.now(dt.UTC) + dt.timedelta(minutes=minutos)
    token = jwt.encode({"sub": str(id_), "exp": expira}, chave, algorithm="HS256")
    resposta = client.get("/usuarios/eu", headers={"Authorization": f"Bearer {token}"})
    assert resposta.status_code == 401


def test_um_usuario_nao_mexe_nas_transacoes_do_outro(
    client: TestClient, outro_client: TestClient
) -> None:
    criada = client.post("/transacoes", json=MERCADO).json()
    endereco = f"/transacoes/{criada['id']}"

    assert outro_client.get("/transacoes").json()["itens"] == []
    assert outro_client.get(endereco).status_code == 404
    assert outro_client.put(endereco, json=MERCADO).status_code == 404
    assert outro_client.delete(endereco).status_code == 404
    assert client.get(endereco).json() == criada


def test_saude_nao_exige_login(visitante: TestClient) -> None:
    assert visitante.get("/saude").json() == {"status": "ok"}


@pytest.mark.parametrize(
    "url",
    [
        "postgres://u:s@host:5432/db",
        "postgresql://u:s@host:5432/db",
        "postgresql+psycopg://u:s@host:5432/db",
    ],
)
def test_endereco_do_postgres_usa_psycopg(url: str) -> None:
    from app.config import Settings

    config = Settings(database_url=url, jwt_secret="x" * 32)
    assert config.database_url == "postgresql+psycopg://u:s@host:5432/db"


def test_endereco_principal_leva_para_a_documentacao(visitante: TestClient) -> None:
    resposta = visitante.get("/", follow_redirects=False)
    assert resposta.status_code == 307
    assert resposta.headers["location"] == "/docs"
