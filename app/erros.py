class ErroDaApi(Exception):
    """Erro que vira resposta HTTP. Cada subclasse define o código e a mensagem."""

    status_code: int = 400
    detail: str = "Pedido inválido"
