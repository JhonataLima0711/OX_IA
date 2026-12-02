# Arquitetura simplificada

- `app/static/`: HTML, CSS e JavaScript do chat.
- `app/main.py`: servidor FastAPI e entrega da página.
- `app/routes_chat.py`: endpoint público de mensagens, sem autenticação.
- `app/assistant.py`: decide entre segurança, matemática, JSON e modelo opcional.
- `app/math_engine.py`: cálculos seguros sem `eval`.
- `data/conhecimento.json`: perguntas e respostas simples em arquivo.

Não há login, cadastro, SQL ou persistência de conversas.
