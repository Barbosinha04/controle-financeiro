import datetime as dt

import pytest
from fastapi.testclient import TestClient


def _transacao(
    cliente: TestClient, valor: str, tipo: str, data: str, categoria_id: int | None = None
) -> None:
    dados = {"descricao": "x", "valor": valor, "tipo": tipo, "data": data}
    resposta = cliente.post("/transacoes", json=dados | {"categoria_id": categoria_id})
    assert resposta.status_code == 201


def _categoria(cliente: TestClient, nome: str, limite: str | None = None) -> int:
    dados = {"nome": nome, "limite_mensal": limite}
    return cliente.post("/categorias", json=dados).json()["id"]


def test_saldo_sem_transacoes_e_zero(client: TestClient) -> None:
    zero = {"receitas": "0.00", "despesas": "0.00", "saldo": "0.00"}
    assert client.get("/saldo").json() == zero
    mensal = client.get("/saldo/mensal", params={"ano": 2026, "mes": 3}).json()
    assert mensal == {"ano": 2026, "mes": 3, **zero, "categorias": []}


def test_saldo_geral_soma_todos_os_meses(client: TestClient) -> None:
    _transacao(client, "3000.00", "receita", "2026-02-05")
    _transacao(client, "0.10", "despesa", "2026-02-10")
    _transacao(client, "0.20", "despesa", "2026-03-10")
    _transacao(client, "1000.00", "despesa", "2026-03-15")
    assert client.get("/saldo").json() == {
        "receitas": "3000.00",
        "despesas": "1000.30",
        "saldo": "1999.70",
    }


def test_saldo_pode_ficar_negativo(client: TestClient) -> None:
    _transacao(client, "100.00", "receita", "2026-03-01")
    _transacao(client, "250.00", "despesa", "2026-03-02")
    assert client.get("/saldo").json()["saldo"] == "-150.00"


def test_saldo_mensal_conta_so_o_mes_pedido(client: TestClient) -> None:
    _transacao(client, "999.00", "despesa", "2026-02-28")
    _transacao(client, "3000.00", "receita", "2026-03-01")
    _transacao(client, "200.00", "despesa", "2026-03-31")
    _transacao(client, "999.00", "despesa", "2026-04-01")
    _transacao(client, "999.00", "despesa", "2025-03-15")
    resposta = client.get("/saldo/mensal", params={"ano": 2026, "mes": 3}).json()
    assert (resposta["receitas"], resposta["despesas"], resposta["saldo"]) == (
        "3000.00",
        "200.00",
        "2800.00",
    )


def test_saldo_mensal_mostra_gasto_e_limite_de_cada_categoria(client: TestClient) -> None:
    mercado = _categoria(client, "Mercado", "500.00")
    lazer = _categoria(client, "Lazer", "100.00")
    salario = _categoria(client, "Salário")
    _transacao(client, "450.00", "despesa", "2026-03-05", mercado)
    _transacao(client, "80.00", "despesa", "2026-03-06", lazer)
    _transacao(client, "50.00", "despesa", "2026-03-20", lazer)
    _transacao(client, "5000.00", "receita", "2026-03-01", salario)
    _transacao(client, "999.00", "despesa", "2026-04-01", mercado)  # outro mês
    _transacao(client, "30.00", "despesa", "2026-03-07")  # sem categoria

    resposta = client.get("/saldo/mensal", params={"ano": 2026, "mes": 3}).json()
    assert resposta["despesas"] == "610.00"
    assert resposta["categorias"] == [
        {"id": lazer, "nome": "Lazer", "gasto": "130.00", "limite_mensal": "100.00",
         "restante": "-30.00", "estourou": True},
        {"id": mercado, "nome": "Mercado", "gasto": "450.00", "limite_mensal": "500.00",
         "restante": "50.00", "estourou": False},
        # Receita não conta como gasto; sem limite, não há restante.
        {"id": salario, "nome": "Salário", "gasto": "0.00", "limite_mensal": None,
         "restante": None, "estourou": False},
    ]


def test_gastar_exatamente_o_limite_nao_estoura(client: TestClient) -> None:
    mercado = _categoria(client, "Mercado", "500.00")
    _transacao(client, "500.00", "despesa", "2026-03-05", mercado)
    categoria = client.get("/saldo/mensal", params={"ano": 2026, "mes": 3}).json()[
        "categorias"
    ][0]
    assert (categoria["restante"], categoria["estourou"]) == ("0.00", False)


def test_saldo_mensal_sem_parametros_usa_o_mes_atual(client: TestClient) -> None:
    hoje = dt.date.today()
    _transacao(client, "10.00", "receita", hoje.isoformat())
    resposta = client.get("/saldo/mensal").json()
    assert (resposta["ano"], resposta["mes"], resposta["receitas"]) == (
        hoje.year,
        hoje.month,
        "10.00",
    )


@pytest.mark.parametrize(
    "params", [{"mes": 0}, {"mes": 13}, {"ano": 0}, {"ano": 10000}, {"mes": "março"}]
)
def test_recusa_mes_invalido(client: TestClient, params: dict) -> None:
    assert client.get("/saldo/mensal", params=params).status_code == 422


def test_dezembro_do_ultimo_ano_funciona(client: TestClient) -> None:
    resposta = client.get("/saldo/mensal", params={"ano": 9999, "mes": 12})
    assert resposta.status_code == 200


def test_um_usuario_nao_ve_o_saldo_do_outro(
    client: TestClient, outro_client: TestClient
) -> None:
    mercado = _categoria(client, "Mercado", "500.00")
    _transacao(client, "3000.00", "receita", "2026-03-01")
    _transacao(client, "100.00", "despesa", "2026-03-02", mercado)

    assert outro_client.get("/saldo").json()["saldo"] == "0.00"
    mensal = outro_client.get("/saldo/mensal", params={"ano": 2026, "mes": 3}).json()
    assert mensal["saldo"] == "0.00"
    assert mensal["categorias"] == []
