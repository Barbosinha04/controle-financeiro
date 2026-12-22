import pytest
from fastapi.testclient import TestClient

from tests.test_transacoes import MERCADO


def _criar(cliente: TestClient, nome: str) -> int:
    resposta = cliente.post("/categorias", json={"nome": nome})
    assert resposta.status_code == 201
    return resposta.json()["id"]


def test_cria_busca_e_lista_em_ordem_alfabetica(client: TestClient) -> None:
    assert client.get("/categorias").json() == []
    id_ = _criar(client, "  Mercado  ")
    _criar(client, "aluguel")
    _criar(client, "Lazer")
    assert client.get(f"/categorias/{id_}").json() == {"id": id_, "nome": "Mercado", "limite_mensal": None}
    nomes = [c["nome"] for c in client.get("/categorias").json()]
    assert nomes == ["aluguel", "Lazer", "Mercado"]


@pytest.mark.parametrize("nome", ["", "   ", "x" * 51])
def test_recusa_nome_invalido(client: TestClient, nome: str) -> None:
    assert client.post("/categorias", json={"nome": nome}).status_code == 422


def test_nome_repetido_devolve_409(client: TestClient) -> None:
    _criar(client, "Mercado")
    assert client.post("/categorias", json={"nome": "MERCADO"}).status_code == 409
    id_ = _criar(client, "Lazer")
    assert client.put(f"/categorias/{id_}", json={"nome": "mercado"}).status_code == 409
    # Depois do erro, o nome antigo continua lá.
    assert client.get(f"/categorias/{id_}").json()["nome"] == "Lazer"


def test_usuarios_diferentes_podem_ter_o_mesmo_nome(
    client: TestClient, outro_client: TestClient
) -> None:
    _criar(client, "Mercado")
    _criar(outro_client, "Mercado")


def test_renomeia(client: TestClient) -> None:
    id_ = _criar(client, "Mercado")
    resposta = client.put(f"/categorias/{id_}", json={"nome": "Supermercado"})
    assert resposta.json() == {"id": id_, "nome": "Supermercado", "limite_mensal": None}
    # Mudar só maiúsculas do próprio nome não conta como repetido.
    assert client.put(f"/categorias/{id_}", json={"nome": "SUPERMERCADO"}).status_code == 200


def test_apaga_categoria_sem_transacoes(client: TestClient) -> None:
    id_ = _criar(client, "Mercado")
    assert client.delete(f"/categorias/{id_}").status_code == 204
    assert client.get(f"/categorias/{id_}").status_code == 404


def test_nao_apaga_categoria_em_uso(client: TestClient) -> None:
    id_ = _criar(client, "Mercado")
    transacao = client.post("/transacoes", json=MERCADO | {"categoria_id": id_}).json()
    assert client.delete(f"/categorias/{id_}").status_code == 409

    # Tirando a categoria da transação, aí pode apagar.
    client.put(f"/transacoes/{transacao['id']}", json=MERCADO)
    assert client.delete(f"/categorias/{id_}").status_code == 204


def test_id_que_nao_existe_devolve_404(client: TestClient) -> None:
    assert client.get("/categorias/999").status_code == 404
    assert client.put("/categorias/999", json={"nome": "X"}).status_code == 404
    assert client.delete("/categorias/999").status_code == 404


def test_transacao_com_categoria(client: TestClient) -> None:
    mercado = _criar(client, "Mercado")
    lazer = _criar(client, "Lazer")
    criada = client.post("/transacoes", json=MERCADO | {"categoria_id": mercado})
    assert criada.status_code == 201
    id_ = criada.json()["id"]
    assert client.get(f"/transacoes/{id_}").json()["categoria_id"] == mercado

    client.put(f"/transacoes/{id_}", json=MERCADO | {"categoria_id": lazer})
    assert client.get(f"/transacoes/{id_}").json()["categoria_id"] == lazer


@pytest.mark.parametrize("categoria_id", [999, 0, 2_147_483_648])
def test_transacao_com_categoria_inexistente_devolve_422(
    client: TestClient, categoria_id: int
) -> None:
    resposta = client.post("/transacoes", json=MERCADO | {"categoria_id": categoria_id})
    assert resposta.status_code == 422
    assert client.get("/transacoes").json()["itens"] == []


def test_um_usuario_nao_usa_nem_mexe_na_categoria_do_outro(
    client: TestClient, outro_client: TestClient
) -> None:
    id_ = _criar(client, "Mercado")
    endereco = f"/categorias/{id_}"

    assert outro_client.get("/categorias").json() == []
    assert outro_client.get(endereco).status_code == 404
    assert outro_client.put(endereco, json={"nome": "Meu"}).status_code == 404
    assert outro_client.delete(endereco).status_code == 404
    resposta = outro_client.post("/transacoes", json=MERCADO | {"categoria_id": id_})
    assert resposta.status_code == 422
    assert client.get(endereco).json() == {"id": id_, "nome": "Mercado", "limite_mensal": None}


def test_limite_mensal(client: TestClient) -> None:
    resposta = client.post("/categorias", json={"nome": "Mercado", "limite_mensal": "800"})
    assert resposta.json()["limite_mensal"] == "800.00"
    id_ = resposta.json()["id"]

    novo = {"nome": "Mercado", "limite_mensal": "650.50"}
    assert client.put(f"/categorias/{id_}", json=novo).json()["limite_mensal"] == "650.50"
    # O PUT substitui tudo: sem o limite, a categoria fica sem limite.
    sem_limite = client.put(f"/categorias/{id_}", json={"nome": "Mercado"})
    assert sem_limite.json()["limite_mensal"] is None


@pytest.mark.parametrize("limite", ["0", "-10", "10.999"])
def test_recusa_limite_invalido(client: TestClient, limite: str) -> None:
    resposta = client.post("/categorias", json={"nome": "Mercado", "limite_mensal": limite})
    assert resposta.status_code == 422
