from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.erros import ErroDaApi
from app.models import Categoria, Transacao
from app.schemas.categoria import CategoriaEntrada


class CategoriaNaoEncontrada(ErroDaApi):
    status_code = 404
    detail = "Categoria não encontrada"


class CategoriaJaExiste(ErroDaApi):
    status_code = 409
    detail = "Já existe uma categoria com esse nome"


class CategoriaEmUso(ErroDaApi):
    status_code = 409
    detail = "Categoria em uso: mude ou apague as transações dela antes"


def _salvar(db: Session, categoria: Categoria) -> Categoria:
    try:
        db.commit()
    except IntegrityError as erro:
        db.rollback()
        raise CategoriaJaExiste from erro
    return categoria


def criar(db: Session, usuario_id: int, dados: CategoriaEntrada) -> Categoria:
    categoria = Categoria(usuario_id=usuario_id, **dados.model_dump())
    db.add(categoria)
    return _salvar(db, categoria)


def listar(db: Session, usuario_id: int) -> Sequence[Categoria]:
    consulta = (
        select(Categoria)
        .where(Categoria.usuario_id == usuario_id)
        .order_by(func.lower(Categoria.nome))
    )
    return db.scalars(consulta).all()


def buscar(db: Session, usuario_id: int, categoria_id: int) -> Categoria:
    """Categoria de outro usuário é tratada como se não existisse."""
    consulta = select(Categoria).where(
        Categoria.id == categoria_id, Categoria.usuario_id == usuario_id
    )
    categoria = db.scalar(consulta)
    if categoria is None:
        raise CategoriaNaoEncontrada
    return categoria


def atualizar(
    db: Session, usuario_id: int, categoria_id: int, dados: CategoriaEntrada
) -> Categoria:
    categoria = buscar(db, usuario_id, categoria_id)
    for campo, valor in dados.model_dump().items():
        setattr(categoria, campo, valor)
    return _salvar(db, categoria)


def apagar(db: Session, usuario_id: int, categoria_id: int) -> None:
    categoria = buscar(db, usuario_id, categoria_id)
    em_uso = db.scalar(
        select(Transacao.id).where(Transacao.categoria_id == categoria.id).limit(1)
    )
    if em_uso is not None:
        raise CategoriaEmUso
    db.delete(categoria)
    db.commit()
