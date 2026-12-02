# OX IA — versão web, sem banco de dados

A OX IA é uma aplicação web com frontend em HTML, CSS e JavaScript e backend Python (FastAPI). O repositório fica no GitHub e a aplicação é executada online pelo Render.

> **Importante:** GitHub armazena o código. Para executar o backend Python e disponibilizar a IA pela internet, publique este repositório no Render. GitHub Pages sozinho não executa Python/FastAPI.

## Frontend

Os três arquivos do site estão em `app/static/`:

- `index.html` — estrutura da página;
- `style.css` — visual, responsividade e temas;
- `app.js` — envio das mensagens, interface e histórico temporário.

O backend entrega esses arquivos automaticamente. Não é necessário configurar outro serviço para o frontend.

## Como publicar

1. Extraia o ZIP.
2. Crie um repositório no GitHub.
3. Envie **todo o conteúdo desta pasta** para a raiz do repositório. O `render.yaml` precisa ficar na raiz.
4. No Render, selecione **New → Blueprint** e conecte o repositório.
5. Confirme a criação do serviço `ox-ia`.
6. No serviço, abra **Environment** e configure as variáveis do provedor de IA:
   - `OX_LLM_BASE_URL`: URL-base compatível com a API OpenAI Chat Completions;
   - `OX_LLM_MODEL`: nome/identificador do modelo;
   - `OX_LLM_API_KEY`: chave privada do provedor.
7. Salve e aguarde o deploy. O Render fornecerá o endereço público `https://...onrender.com`.

Nunca coloque a chave da API no HTML, CSS, JavaScript ou no GitHub. Ela deve existir somente nas variáveis privadas do Render.

## Como funciona

- Perguntas gerais: enviadas pelo backend ao modelo externo configurado.
- Cálculos aritméticos simples: resolvidos pelo próprio backend.
- Banco de dados: **não existe nem é necessário** nesta versão.
- Login/cadastro: não existe.
- Histórico: mantido apenas na memória da página enquanto a aba estiver aberta; não é enviado para armazenamento persistente.
- Preferência de tema: aplicada no navegador durante a sessão.

Sem configurar um provedor de IA, a página e os cálculos continuam funcionando, mas perguntas gerais informam que falta configurar o modelo externo. A aplicação não treina modelo localmente.

## Atualizações

Com o deploy automático habilitado, cada `git push` para a branch conectada inicia uma nova publicação no Render.
