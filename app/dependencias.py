from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Usuario
from app.seguranca import ler_token

Db = Annotated[Session, Depends(get_db)]


def get_usuario_atual(
    db: Db, token: Annotated[str, Depends(OAuth2PasswordBearer(tokenUrl="login"))]
) -> Usuario:
    usuario_id = ler_token(token)
    usuario = db.get(Usuario, usuario_id) if usuario_id is not None else None
    if usuario is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Token inválido ou vencido",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return usuario


UsuarioAtual = Annotated[Usuario, Depends(get_usuario_atual)]
