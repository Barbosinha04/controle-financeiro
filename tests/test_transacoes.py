import pytest
from fastapi.testclient import TestClient

MERCADO = {
    "descricao": "Mercado",
    "valor": "50.00",
    "tipo": "despesa",
    "data": "2026-03-10",
}


def test_cria_e_busca(client: TestClient) -> None:
    resposta = client.post("/transacoes", json=MERCADO)
    assert resposta.status_code == 201
    criada = resposta.json()
    assert criada == {"id": criada["id"], **MERCADO, "categoria_id": None}
    assert client.get(f"/transacoes/{criada['id']}").json() == criada


def test_lista_da_mais_recente_para_a_mais_antiga(client: TestClient) -> None:
    assert client.get("/transacoes").json()["itens"] == []
    for data in ("2026-03-10", "2026-03-20", "2026-03-01"):
        client.post("/transacoes", json=MERCADO | {"data": data})
    datas = [t["data"] for t in client.get("/transacoes").json()["itens"]]
    assert datas == ["2026-03-20", "2026-03-10", "2026-03-01"]


def test_atualiza(client: TestClient) -> None:
    id_ = client.post("/transacoes", json=MERCADO).json()["id"]
    novo = MERCADO | {"valor": "75.90"}
    assert client.put(f"/transacoes/{id_}", json=novo).status_code == 200
    assert client.get(f"/transacoes/{id_}").json()["valor"] == "75.90"


def test_apaga(client: TestClient) -> None:
    id_ = client.post("/transacoes", json=MERCADO).json()["id"]
    assert client.delete(f"/transacoes/{id_}").status_code == 204
    assert client.get(f"/transacoes/{id_}").status_code == 404


@pytest.mark.parametrize(
    "erro",
    [
        {"valor": "-50"},
        {"valor": "0"},
        {"valor": "10.999"},
        {"tipo": "presente"},
        {"descricao": "   "},
        {"data": "2026-02-30"},
        {"data": None},
    ],
)
def test_recusa_dados_invalidos(client: TestClient, erro: dict) -> None:
    assert client.post("/transacoes", json=MERCADO | erro).status_code == 422
    assert client.get("/transacoes").json()["itens"] == []


def test_id_que_nao_existe_devolve_404(client: TestClient) -> None:
    assert client.get("/transacoes/999").status_code == 404
    assert client.put("/transacoes/999", json=MERCADO).status_code == 404
    assert client.delete("/transacoes/999").status_code == 404
