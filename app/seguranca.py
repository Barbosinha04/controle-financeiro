import datetime as dt

import jwt
from pwdlib import PasswordHash

from app.config import settings

ALGORITMO = "HS256"

_hasher = PasswordHash.recommended()
# Usado quando o e-mail não existe, para a resposta demorar o mesmo tempo
# e não revelar quais e-mails têm cadastro.
_HASH_FALSO = _hasher.hash("senha que ninguém usa")


def gerar_hash(senha: str) -> str:
    return _hasher.hash(senha)


def conferir_senha(senha: str, senha_hash: str | None) -> bool:
    confere = _hasher.verify(senha, senha_hash or _HASH_FALSO)
    return confere and senha_hash is not None


def criar_token(usuario_id: int) -> str:
    expira = dt.datetime.now(dt.UTC) + dt.timedelta(minutes=settings.jwt_minutos)
    return jwt.encode(
        {"sub": str(usuario_id), "exp": expira},
        settings.jwt_secret,
        algorithm=ALGORITMO,
    )


def ler_token(token: str) -> int | None:
    """Devolve o id do usuário, ou None se o token for inválido ou vencido."""
    try:
        dados = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[ALGORITMO],
            options={"require": ["sub", "exp"]},
        )
        return int(dados["sub"])
    except (jwt.InvalidTokenError, ValueError):
        return None
