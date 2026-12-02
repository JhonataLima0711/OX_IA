# OX IA — versão online sem banco de dados

Esta versão foi organizada para que os arquivos principais fiquem diretamente na raiz do repositório GitHub.

## Arquivos principais
- `index.html`: interface da OX IA.
- `style.css`: estilos e responsividade.
- `app.js`: interação do chat no navegador.
- `main.py`: API FastAPI e entrega do frontend.
- `math_engine.py`, `safety.py`, `security.py`: módulos auxiliares preservados.
- `render.yaml`: configuração de publicação no Render.

## Publicação
1. Extraia este ZIP.
2. Envie **os arquivos que estão dentro dele** diretamente para a raiz do repositório GitHub (não envie uma pasta externa contendo tudo).
3. No Render, escolha **New > Blueprint** e conecte o repositório.
4. Aguarde o deploy e abra a URL `https://...onrender.com` fornecida pelo Render.

O `render.yaml` precisa aparecer na raiz do repositório, no mesmo nível de `main.py` e `requirements.txt`.

## IA generativa
A interface e os cálculos básicos funcionam sem provedor externo. Para perguntas gerais, configure no Render:
- `OX_LLM_BASE_URL`: endereço-base compatível com OpenAI Chat Completions (por exemplo, URL que termina em `/v1`).
- `OX_LLM_MODEL`: identificador do modelo.
- `OX_LLM_API_KEY`: chave privada do provedor.

Não coloque a chave em `app.js`, `index.html` ou no GitHub. GitHub armazena o código; Render executa o backend Python. GitHub Pages sozinho não executa FastAPI.
