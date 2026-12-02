# OX IA — arquivos todos na raiz

**Não há pastas no projeto.** Todos os arquivos necessários estão diretamente na raiz do repositório.

## Arquivos principais
- `index.html`: tela do chat.
- `style.css`: visual.
- `app.js`: interação do navegador.
- `main.py`: servidor FastAPI.
- `assistant.py`: decide como responder.
- `math_engine.py`: cálculos matemáticos seguros.
- `knowledge.py` + `conhecimento.json`: perguntas e respostas locais ao projeto.
- `llm_client.py`: integração opcional com modelo externo.
- `render.yaml`: configuração de deploy.

## Publicar
1. Extraia este ZIP.
2. Abra a pasta extraída e selecione **todos os arquivos que estão dentro dela**.
3. Envie esses arquivos diretamente para a raiz do repositório GitHub. Não crie uma pasta `OX_IA_TUDO_NA_RAIZ` dentro do GitHub.
4. No Render, use New > Blueprint e conecte o repositório.
5. O Render executa `uvicorn main:app --host 0.0.0.0 --port $PORT`.

## Uso sem provedor externo
Sem API de modelo, a OX IA responde cálculos e perguntas encontradas em `conhecimento.json`. Para respostas generativas, configure `OX_LLM_BASE_URL`, `OX_LLM_MODEL` e `OX_LLM_API_KEY` nas variáveis do Render. Nunca coloque a chave no JavaScript ou no GitHub.

## Armazenamento
`conhecimento.json` é um arquivo versionado no GitHub. Alterações feitas nele devem ser enviadas por commit/push. O disco do serviço gratuito do Render pode ser efêmero; portanto, não use a aplicação para gravar conhecimento permanentemente em produção sem armazenamento persistente.
