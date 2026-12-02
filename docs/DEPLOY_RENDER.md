# Publicação online no Render

O GitHub é o repositório do código-fonte; o Render executa o servidor Python e entrega a interface web. Não use GitHub Pages como hospedagem única, pois ele não executa FastAPI.

1. Suba o conteúdo completo do projeto para a raiz do repositório GitHub.
2. No Render, escolha **New → Blueprint**.
3. Conecte o repositório e confirme o serviço descrito em `render.yaml`.
4. Cadastre `OX_LLM_BASE_URL`, `OX_LLM_MODEL` e `OX_LLM_API_KEY` na seção Environment do serviço.
5. Aguarde o deploy e abra o endereço público criado pelo Render.

O caminho `/` serve `app/static/index.html`; `/static/style.css`, `/static/app.js` e `/static/favicon.svg` são servidos pelo mesmo serviço. A API do chat fica em `/api/chat` e a verificação de saúde em `/api/health`.

Não é necessário configurar banco, disco persistente, cadastro, login ou armazenamento de conversas.
