import pytest
from fastapi.testclient import TestClient


def _transacao(cliente: TestClient, descricao: str, tipo: str, data: str, **extra) -> int:
    dados = {"descricao": descricao, "valor": "10.00", "tipo": tipo, "data": data}
    resposta = cliente.post("/transacoes", json=dados | extra)
    assert resposta.status_code == 201
    return resposta.json()["id"]


def _descricoes(cliente: TestClient, **params) -> list[str]:
    resposta = cliente.get("/transacoes", params=params)
    assert resposta.status_code == 200
    return [t["descricao"] for t in resposta.json()["itens"]]


@pytest.fixture
def com_dados(client: TestClient) -> TestClient:
    mercado = client.post("/categorias", json={"nome": "Mercado"}).json()["id"]
    _transacao(client, "Salário", "receita", "2026-03-01")
    _transacao(client, "Feira de domingo", "despesa", "2026-03-08", categoria_id=mercado)
    _transacao(client, "Supermercado", "despesa", "2026-03-15", categoria_id=mercado)
    _transacao(client, "Cinema", "despesa", "2026-04-02")
    client.mercado_id = mercado  # type: ignore[attr-defined]
    return client


def test_sem_filtros_traz_tudo(com_dados: TestClient) -> None:
    assert _descricoes(com_dados) == [
        "Cinema", "Supermercado", "Feira de domingo", "Salário"
    ]


def test_filtra_por_tipo(com_dados: TestClient) -> None:
    assert _descricoes(com_dados, tipo="receita") == ["Salário"]


def test_filtra_por_categoria(com_dados: TestClient) -> None:
    resultado = _descricoes(com_dados, categoria_id=com_dados.mercado_id)  # type: ignore[attr-defined]
    assert resultado == ["Supermercado", "Feira de domingo"]


def test_filtra_por_periodo_incluindo_as_pontas(com_dados: TestClient) -> None:
    resultado = _descricoes(com_dados, data_inicio="2026-03-08", data_fim="2026-03-15")
    assert resultado == ["Supermercado", "Feira de domingo"]
    assert _descricoes(com_dados, data_inicio="2026-04-01") == ["Cinema"]
    assert _descricoes(com_dados, data_fim="2026-03-01") == ["Salário"]


def test_busca_na_descricao_sem_diferenciar_maiusculas(com_dados: TestClient) -> None:
    assert _descricoes(com_dados, busca="MERCADO") == ["Supermercado"]
    assert _descricoes(com_dados, busca="  feira ") == ["Feira de domingo"]


def test_busca_trata_porcentagem_como_texto(client: TestClient) -> None:
    _transacao(client, "Desconto 10% no mercado", "despesa", "2026-03-01")
    _transacao(client, "Mercado", "despesa", "2026-03-02")
    assert _descricoes(client, busca="%") == ["Desconto 10% no mercado"]


def test_combina_filtros(com_dados: TestClient) -> None:
    resultado = _descricoes(
        com_dados, tipo="despesa", data_inicio="2026-03-01", data_fim="2026-03-31", busca="o"
    )
    assert resultado == ["Supermercado", "Feira de domingo"]


def test_filtro_sem_resultado(com_dados: TestClient) -> None:
    resposta = com_dados.get("/transacoes", params={"busca": "nada disso"}).json()
    assert resposta == {"itens": [], "total": 0, "pagina": 1, "tamanho": 50, "paginas": 0}


def test_paginacao(client: TestClient) -> None:
    for dia in range(1, 6):
        _transacao(client, f"Dia {dia}", "despesa", f"2026-03-0{dia}")

    primeira = client.get("/transacoes", params={"tamanho": 2}).json()
    assert [t["descricao"] for t in primeira["itens"]] == ["Dia 5", "Dia 4"]
    assert (primeira["total"], primeira["pagina"], primeira["paginas"]) == (5, 1, 3)

    assert _descricoes(client, tamanho=2, pagina=2) == ["Dia 3", "Dia 2"]
    assert _descricoes(client, tamanho=2, pagina=3) == ["Dia 1"]
    assert _descricoes(client, tamanho=2, pagina=4) == []


def test_total_conta_so_o_que_passa_no_filtro(com_dados: TestClient) -> None:
    resposta = com_dados.get("/transacoes", params={"tipo": "despesa", "tamanho": 1}).json()
    assert (len(resposta["itens"]), resposta["total"], resposta["paginas"]) == (1, 3, 3)


@pytest.mark.parametrize(
    "params",
    [
        {"tipo": "presente"},
        {"categoria_id": 0},
        {"data_inicio": "2026-02-30"},
        {"data_inicio": "2026-03-10", "data_fim": "2026-03-01"},
        {"busca": "   "},
        {"pagina": 0},
        {"tamanho": 0},
        {"tamanho": 101},
        {"tipoo": "receita"},
    ],
)
def test_recusa_filtro_invalido(client: TestClient, params: dict) -> None:
    assert client.get("/transacoes", params=params).status_code == 422


def test_filtro_nao_mostra_transacoes_do_outro(
    com_dados: TestClient, outro_client: TestClient
) -> None:
    categoria = com_dados.mercado_id  # type: ignore[attr-defined]
    assert _descricoes(outro_client, categoria_id=categoria) == []
    assert _descricoes(outro_client, busca="mercado") == []
