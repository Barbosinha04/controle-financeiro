from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import seguranca
from app.erros import ErroDaApi
from app.models import Usuario
from app.schemas.usuario import UsuarioEntrada


class EmailJaCadastrado(ErroDaApi):
    status_code = 409
    detail = "E-mail já cadastrado"


def criar(db: Session, dados: UsuarioEntrada) -> Usuario:
    usuario = Usuario(email=dados.email, senha_hash=seguranca.gerar_hash(dados.senha))
    db.add(usuario)
    try:
        db.commit()
    except IntegrityError as erro:
        db.rollback()
        raise EmailJaCadastrado from erro
    return usuario


def autenticar(db: Session, email: str, senha: str) -> Usuario | None:
    usuario = db.scalar(select(Usuario).where(Usuario.email == email.strip().lower()))
    if not seguranca.conferir_senha(senha, usuario.senha_hash if usuario else None):
        return None
    return usuario
