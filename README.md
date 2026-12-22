# Controle Financeiro

[![Testes](https://github.com/Barbosinha04/controle-financeiro/actions/workflows/testes.yml/badge.svg)](https://github.com/Barbosinha04/controle-financeiro/actions/workflows/testes.yml)
![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green)](LICENSE)

API REST para controlar receitas e despesas: cada pessoa cria a própria conta, organiza os gastos
em categorias com limite mensal e vê o saldo do mês, com aviso quando passa do limite.

## O que ela faz

- **Login com JWT:** senhas guardadas com hash Argon2, e cada usuário só vê e mexe nos próprios dados.
- **Transações:** cadastro, edição e exclusão de receitas e despesas, com filtros por tipo,
  categoria, período e texto, e paginação.
- **Categorias com limite mensal:** mostra quanto foi gasto, quanto resta e se o limite estourou.
- **Saldo:** geral e por mês, calculado na hora a partir das transações, para nunca ficar desatualizado.
- **Validação:** valor negativo, data inválida ou campo vazio são recusados com erro claro, e o
  banco tem uma segunda trava para os mesmos casos.

## Exemplo

Com um limite de R$ 400 em Mercado, uma receita de R$ 1.500 e uma despesa de R$ 430 no mercado,
`GET /saldo/mensal` devolve:

```json
{
  "ano": 2026,
  "mes": 12,
  "receitas": "1500.00",
  "despesas": "430.00",
  "saldo": "1070.00",
  "categorias": [
    {
      "id": 1,
      "nome": "Mercado",
      "gasto": "430.00",
      "limite_mensal": "400.00",
      "restante": "-30.00",
      "estourou": true
    }
  ]
}
```

Os valores vêm como texto (`"430.00"`) e são guardados como `Decimal`, nunca `float`, para não
perder centavos em contas como 0,1 + 0,2.

## Tecnologias

| Parte | Ferramenta |
|---|---|
| API | FastAPI e Pydantic |
| Banco | PostgreSQL (Neon), SQLAlchemy 2 e Alembic para as migrações |
| Login | PyJWT e pwdlib (Argon2) |
| Testes | pytest, rodando a cada envio no GitHub Actions, com as migrações conferidas num PostgreSQL |
| Deploy | Docker e Fly.io |

## Como o código está organizado

Cada pedido passa por camadas com uma função só:

```text
app/
├── routes/     # recebe o pedido e devolve a resposta
├── schemas/    # confere os dados que chegam e os que saem
├── services/   # regras de negócio: saldo, limite, quem é dono de quê
├── models/     # as tabelas do banco
└── seguranca.py, dependencias.py   # senhas, tokens e usuário logado
```

## Como rodar

Todos os comandos são no PowerShell, dentro da pasta do projeto.

1. Crie o ambiente e instale as dependências:

   ```powershell
   python -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   ```

2. Crie o arquivo de configuração:

   ```powershell
   Copy-Item .env.example .env
   ```

   Abra o `.env`, preencha a `JWT_SECRET` (o comando para gerar está no arquivo) e escolha o banco:
   - **PostgreSQL (precisa do Docker):** troque a senha nas duas linhas e rode `docker compose up -d`.
   - **SQLite (sem Docker):** comente a `DATABASE_URL` do PostgreSQL e descomente a do SQLite.

3. Crie as tabelas e ligue a API:

   ```powershell
   .venv\Scripts\python -m alembic upgrade head
   .venv\Scripts\python -m fastapi dev app/main.py
   ```

4. Abra <http://127.0.0.1:8000/docs> para testar pelo navegador. Crie um usuário em `POST /usuarios`
   e clique em **Authorize** para entrar (coloque o e-mail no campo `username`).

## Endereços

| Método | Endereço | O que faz |
|---|---|---|
| POST | `/usuarios` | Cadastra um usuário |
| POST | `/login` | Entra e devolve o token (vale 60 minutos) |
| GET | `/usuarios/eu` | Mostra o usuário logado |
| POST | `/categorias` | Cria uma categoria |
| GET | `/categorias` | Lista, em ordem alfabética |
| GET | `/categorias/{id}` | Busca uma |
| PUT | `/categorias/{id}` | Atualiza o nome e o limite |
| DELETE | `/categorias/{id}` | Apaga (só se nenhuma transação usar) |
| POST | `/transacoes` | Cria |
| GET | `/transacoes` | Lista, da mais recente para a mais antiga, com filtros e páginas |
| GET | `/transacoes/{id}` | Busca uma |
| PUT | `/transacoes/{id}` | Atualiza |
| DELETE | `/transacoes/{id}` | Apaga |
| GET | `/saldo` | Receitas, despesas e saldo de todo o período |
| GET | `/saldo/mensal?ano=2026&mes=3` | Saldo do mês e o gasto de cada categoria comparado ao limite |

Todos os endereços, menos `POST /usuarios` e `POST /login`, exigem login, e cada usuário só vê
os próprios dados.

Para pôr uma transação numa categoria, envie `categoria_id` junto com os outros campos.
Ele é opcional: sem ele, a transação fica sem categoria. Como o `PUT` substitui a transação
inteira, deixar o `categoria_id` de fora no `PUT` tira a categoria.

Cada categoria pode ter um `limite_mensal` (opcional). Em `/saldo/mensal`, cada categoria mostra
o `gasto` do mês (só despesas), o `restante` (negativo se passou do limite) e `estourou`.
Sem `ano` e `mes`, `/saldo/mensal` usa o mês atual. No `PUT /categorias/{id}`, deixar o
`limite_mensal` de fora tira o limite.

### Filtros e páginas em `GET /transacoes`

Todos são opcionais e podem ser combinados:

| Parâmetro | O que faz |
|---|---|
| `tipo` | `receita` ou `despesa` |
| `categoria_id` | Só as transações dessa categoria |
| `data_inicio`, `data_fim` | Período, incluindo os dois dias (formato `2026-03-31`) |
| `busca` | Texto dentro da descrição, sem diferenciar maiúsculas |
| `pagina` | Qual página (começa em 1) |
| `tamanho` | Quantas por página (padrão 50, máximo 100) |

Exemplo: `/transacoes?tipo=despesa&data_inicio=2026-03-01&data_fim=2026-03-31&pagina=2`

A resposta vem assim: `{"itens": [...], "total": 120, "pagina": 2, "tamanho": 50, "paginas": 3}`.
`total` é quantas transações passam nos filtros, somando todas as páginas.

## Testes

```powershell
.venv\Scripts\python -m pytest
```

Os testes usam um banco temporário na memória, então não mexem nos seus dados.

## Deploy (Render + Neon)

A API roda no Render (plano grátis, com o `Dockerfile` do projeto) e o banco é um PostgreSQL
gratuito no Neon. Toda a configuração está em [`render.yaml`](render.yaml):

- Ao ligar, a API roda `alembic upgrade head`, para as tabelas estarem sempre atualizadas.
- O `JWT_SECRET` é gerado pelo próprio Render, e o `DATABASE_URL` é colado no painel. Nenhuma
  senha fica no código.
- Cada envio para a branch `main` publica uma versão nova sozinho.
- No plano grátis, a API dorme depois de 15 minutos sem uso, e o primeiro acesso depois disso
  demora uns 50 segundos.

Para publicar a sua cópia:

[![Deploy no Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Barbosinha04/controle-financeiro)

O `Dockerfile` e o `fly.toml` também permitem publicar no Fly.io, com `fly deploy`.

## Próximas etapas

- [x] Cadastro de transações
- [x] Login com JWT
- [x] Categorias
- [x] Limite mensal e saldo
- [x] Filtros e paginação
- [ ] Deploy
