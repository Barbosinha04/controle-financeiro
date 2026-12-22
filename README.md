# Controle Financeiro

API para registrar receitas e despesas, feita com FastAPI, SQLAlchemy e PostgreSQL.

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

## Deploy (Fly.io + Neon)

A API roda no Fly.io (arquivos `Dockerfile` e `fly.toml`) e o banco é um PostgreSQL gratuito no
Neon. A cada deploy, o Fly roda `alembic upgrade head` antes de pôr a versão nova no ar. A
máquina desliga quando ninguém usa e liga sozinha no próximo acesso (o primeiro pedido demora
alguns segundos).

As senhas ficam guardadas no Fly, nunca no código:

```powershell
fly secrets set DATABASE_URL="endereço do Neon" JWT_SECRET="chave gerada"
```

Para publicar uma versão nova:

```powershell
.venv\Scripts\python -m pytest
fly deploy
```

## Próximas etapas

- [x] Cadastro de transações
- [x] Login com JWT
- [x] Categorias
- [x] Limite mensal e saldo
- [x] Filtros e paginação
- [ ] Deploy
