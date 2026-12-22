from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field

# Guarda em minúsculas para Ana@x.com e ana@x.com serem a mesma conta.
Email = Annotated[EmailStr, AfterValidator(str.lower)]


class UsuarioEntrada(BaseModel):
    email: Email
    senha: Annotated[str, Field(min_length=8, max_length=128)]


class UsuarioSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str


class Token(BaseModel):
    # Nomes em inglês porque fazem parte do padrão OAuth2.
    access_token: str
    token_type: Literal["bearer"] = "bearer"
