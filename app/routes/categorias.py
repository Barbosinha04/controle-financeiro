from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Path, status

from app.dependencias import Db, UsuarioAtual
from app.models import Categoria
from app.schemas.categoria import CategoriaEntrada, CategoriaSaida
from app.schemas.comum import MAIOR_ID
from app.services import categorias as servico

router = APIRouter(prefix="/categorias", tags=["Categorias"])

CategoriaId = Annotated[int, Path(ge=1, le=MAIOR_ID)]


@router.post("", response_model=CategoriaSaida, status_code=status.HTTP_201_CREATED)
def criar(dados: CategoriaEntrada, db: Db, usuario: UsuarioAtual) -> Categoria:
    return servico.criar(db, usuario.id, dados)


@router.get("", response_model=list[CategoriaSaida])
def listar(db: Db, usuario: UsuarioAtual) -> Sequence[Categoria]:
    return servico.listar(db, usuario.id)


@router.get("/{categoria_id}", response_model=CategoriaSaida)
def buscar(categoria_id: CategoriaId, db: Db, usuario: UsuarioAtual) -> Categoria:
    return servico.buscar(db, usuario.id, categoria_id)


@router.put("/{categoria_id}", response_model=CategoriaSaida)
def atualizar(
    categoria_id: CategoriaId, dados: CategoriaEntrada, db: Db, usuario: UsuarioAtual
) -> Categoria:
    return servico.atualizar(db, usuario.id, categoria_id, dados)


@router.delete("/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def apagar(categoria_id: CategoriaId, db: Db, usuario: UsuarioAtual) -> None:
    servico.apagar(db, usuario.id, categoria_id)
