# OX IA 2.0 — Arquitetura (resumo da implementação)

Complementa o documento *Documentação de Arquitetura OX IA 2.0*. Monólito modular em camadas, uma única
unidade de deploy: o FastAPI serve a API (`/api/*`) e o frontend estático, no mesmo domínio (sem CORS).

## Módulos

| Arquivo | Responsabilidade |
|---|---|
| `app/main.py` | Criação do app, cabeçalhos de segurança (CSP, HSTS), erros padronizados, `/` e `/api/health` |
| `app/config.py` | Variáveis de ambiente e validação no startup |
| `app/deps.py` | Usuário logado (cookie), rate limit, formato de erro |
| `app/routes_auth.py` | Cadastro, login, logout, `/me` |
| `app/routes_chat.py` | Chat, histórico, exclusão, base de conhecimento |
| `app/assistant.py` | Orquestração: segurança → cálculo → conhecimento → LLM |
| `app/llm_client.py` | Adaptador do modelo (API compatível com OpenAI) |
| `app/math_engine.py` | Cálculo por AST, sem `eval` |
| `app/safety.py` | Triagem heurística de temas sensíveis |
| `app/knowledge.py` | Busca por similaridade nas perguntas cadastradas do usuário |
| `app/security.py` | PBKDF2, token de sessão assinado, rate limiter |
| `app/db.py` | PostgreSQL ou SQLite com a mesma interface; transações |
| `app/static/` | `index.html`, `style.css`, `app.js` |

## API

| Método e rota | Descrição |
|---|---|
| `GET /api/health` | Estado do serviço, tipo de banco, conectividade |
| `POST /api/auth/register` · `/login` · `/logout` · `GET /api/auth/me` | Sessão por cookie HttpOnly |
| `POST /api/chat` | `{conversation_id?, message}` → `{conversation_id, reply, source, safety}` |
| `GET /api/conversations` · `GET /api/conversations/{id}` · `DELETE /api/conversations/{id}` | Histórico do usuário |
| `GET/POST /api/knowledge` · `DELETE /api/knowledge/{id}` | Conhecimento auxiliar do usuário |

Erros: `{"error": {"code": "...", "message": "..."}}`. Códigos usados: 401, 403, 404, 409, 422, 429, 503 (`llm_unavailable`).

## Decisões

- **Isolamento por usuário**: toda consulta filtra por `user_id`; IDs de conversa são gerados no servidor.
- **LLM antes da gravação**: se o provedor falhar, nada é gravado e a API devolve 503; o frontend devolve o texto ao campo.
- **Transação única** para conversa + mensagem do usuário + resposta.
- **Sem dependências extras** para senhas/sessão (biblioteca padrão).
- **Frontend**: conteúdo inserido por `textContent` e CSP sem scripts/estilos inline.
- **Banco**: `CREATE IF NOT EXISTS` no startup; nunca destrutivo.

## Pendente / evolução

Recuperação de senha, upload e análise de arquivos, migrações versionadas, rate limit compartilhado (Redis),
revogação de sessões, observabilidade (métricas), política de privacidade e retenção de dados.
