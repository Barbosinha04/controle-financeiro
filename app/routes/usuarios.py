from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.dependencias import Db, UsuarioAtual
from app.models import Usuario
from app.schemas.usuario import Token, UsuarioEntrada, UsuarioSaida
from app.seguranca import criar_token
from app.services import usuarios as servico

router = APIRouter(tags=["Usuários"])


@router.post(
    "/usuarios", response_model=UsuarioSaida, status_code=status.HTTP_201_CREATED
)
def cadastrar(dados: UsuarioEntrada, db: Db) -> Usuario:
    return servico.criar(db, dados)


@router.get("/usuarios/eu", response_model=UsuarioSaida)
def meus_dados(usuario: UsuarioAtual) -> Usuario:
    return usuario


@router.post("/login")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: Db) -> Token:
    """O padrão OAuth2 chama o campo de `username`: coloque o e-mail nele."""
    usuario = servico.autenticar(db, form.username, form.password)
    if usuario is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "E-mail ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=criar_token(usuario.id))
