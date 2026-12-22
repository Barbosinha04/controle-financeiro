import math

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.erros import ErroDaApi
from app.models import Categoria, Transacao
from app.schemas.transacao import (
    FiltroTransacoes,
    PaginaDeTransacoes,
    TransacaoEntrada,
    TransacaoSaida,
)


class TransacaoNaoEncontrada(ErroDaApi):
    status_code = 404
    detail = "Transação não encontrada"


class CategoriaInvalida(ErroDaApi):
    status_code = 422
    detail = "Categoria não encontrada"


def _conferir_categoria(db: Session, usuario_id: int, dados: TransacaoEntrada) -> None:
    """A categoria, se informada, precisa existir e ser do mesmo usuário."""
    if dados.categoria_id is None:
        return
    categoria = db.get(Categoria, dados.categoria_id)
    if categoria is None or categoria.usuario_id != usuario_id:
        raise CategoriaInvalida


def criar(db: Session, usuario_id: int, dados: TransacaoEntrada) -> Transacao:
    _conferir_categoria(db, usuario_id, dados)
    transacao = Transacao(usuario_id=usuario_id, **dados.model_dump())
    db.add(transacao)
    db.commit()
    return transacao


def listar(
    db: Session, usuario_id: int, filtro: FiltroTransacoes
) -> PaginaDeTransacoes:
    """Da mais recente para a mais antiga, uma página por vez."""
    condicoes = [Transacao.usuario_id == usuario_id]
    if filtro.tipo is not None:
        condicoes.append(Transacao.tipo == filtro.tipo)
    if filtro.categoria_id is not None:
        condicoes.append(Transacao.categoria_id == filtro.categoria_id)
    if filtro.data_inicio is not None:
        condicoes.append(Transacao.data >= filtro.data_inicio)
    if filtro.data_fim is not None:
        condicoes.append(Transacao.data <= filtro.data_fim)
    if filtro.busca is not None:
        # autoescape: % e _ digitados pelo usuário são procurados como texto.
        condicoes.append(Transacao.descricao.icontains(filtro.busca, autoescape=True))

    total = db.scalar(select(func.count()).select_from(Transacao).where(*condicoes))
    itens = db.scalars(
        select(Transacao)
        .where(*condicoes)
        .order_by(Transacao.data.desc(), Transacao.id.desc())
        .limit(filtro.tamanho)
        .offset((filtro.pagina - 1) * filtro.tamanho)
    ).all()
    return PaginaDeTransacoes(
        itens=[TransacaoSaida.model_validate(t) for t in itens],
        total=total or 0,
        pagina=filtro.pagina,
        tamanho=filtro.tamanho,
        paginas=math.ceil((total or 0) / filtro.tamanho),
    )


def buscar(db: Session, usuario_id: int, transacao_id: int) -> Transacao:
    """Transação de outro usuário é tratada como se não existisse."""
    consulta = select(Transacao).where(
        Transacao.id == transacao_id, Transacao.usuario_id == usuario_id
    )
    transacao = db.scalar(consulta)
    if transacao is None:
        raise TransacaoNaoEncontrada
    return transacao


def atualizar(
    db: Session, usuario_id: int, transacao_id: int, dados: TransacaoEntrada
) -> Transacao:
    transacao = buscar(db, usuario_id, transacao_id)
    _conferir_categoria(db, usuario_id, dados)
    for campo, valor in dados.model_dump().items():
        setattr(transacao, campo, valor)
    db.commit()
    return transacao


def apagar(db: Session, usuario_id: int, transacao_id: int) -> None:
    db.delete(buscar(db, usuario_id, transacao_id))
    db.commit()
