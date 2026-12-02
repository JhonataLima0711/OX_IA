import ast, operator, os, re, json, urllib.request, urllib.error
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE = os.path.dirname(os.path.abspath(__file__))
app = FastAPI(title="OX IA", version="1.0.0")
# Frontend files ficam na raiz do repositório.
# Não é necessário manter uma pasta static/.


class ChatInput(BaseModel):
    message: str = Field(min_length=1, max_length=5000)
    history: list[dict] = Field(default_factory=list)

@app.get("/")
def home():
    return FileResponse(os.path.join(BASE, "index.html"))

@app.get("/style.css")
def stylesheet():
    return FileResponse(os.path.join(BASE, "style.css"), media_type="text/css")

@app.get("/app.js")
def javascript():
    return FileResponse(os.path.join(BASE, "app.js"), media_type="application/javascript")

@app.get("/favicon.svg")
def favicon():
    return FileResponse(os.path.join(BASE, "favicon.svg"), media_type="image/svg+xml")

@app.get("/api/health")
def health():
    return {"status":"online", "ai_configured": bool(os.getenv("OX_LLM_BASE_URL") and os.getenv("OX_LLM_MODEL"))}

OPS = {ast.Add:operator.add, ast.Sub:operator.sub, ast.Mult:operator.mul, ast.Div:operator.truediv,
       ast.Pow:operator.pow, ast.Mod:operator.mod, ast.USub:operator.neg, ast.UAdd:operator.pos}
def safe_calc(expr):
    tree=ast.parse(expr, mode="eval")
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and type(n.value) in (int,float): return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            if isinstance(n.op, ast.Pow) and abs(ev(n.right)) > 8: raise ValueError()
            return OPS[type(n.op)](ev(n.left),ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS: return OPS[type(n.op)](ev(n.operand))
        raise ValueError()
    result=ev(tree)
    if abs(result)>1e100: raise ValueError()
    return result

def local_answer(message):
    clean=message.strip().lower().replace("×","*").replace("÷","/")
    prefixes=("quanto é ", "quanto e ", "quanto vale ", "calcule ", "calcula ", "resolva ")
    for p in prefixes:
        if clean.startswith(p):
            expr=clean[len(p):].rstrip("?.! ")
            if re.fullmatch(r"[0-9\s.,()+*/%\-]+",expr):
                try:
                    value=safe_calc(expr.replace(",","."))
                    return f"Resultado: {value:g}"
                except Exception:
                    return "Não consegui calcular essa expressão. Confira os números e operadores."
    replies={
      "oi":"Olá! Sou a OX IA. Como posso ajudar?",
      "olá":"Olá! Sou a OX IA. Como posso ajudar?",
      "ola":"Olá! Sou a OX IA. Como posso ajudar?",
      "obrigado":"Por nada! Se tiver outra dúvida, pode perguntar.",
      "obrigada":"Por nada! Se tiver outra dúvida, pode perguntar.",
      "quem é você":"Sou a OX IA, uma assistente simples para responder perguntas e ajudar com cálculos.",
      "quem e voce":"Sou a OX IA, uma assistente simples para responder perguntas e ajudar com cálculos."
    }
    return replies.get(clean)

@app.post("/api/chat")
def chat(data: ChatInput):
    message=data.message.strip()
    local=local_answer(message)
    if local: return {"reply":local, "source":"local"}
    base=os.getenv("OX_LLM_BASE_URL","").strip().rstrip("/")
    model=os.getenv("OX_LLM_MODEL","").strip()
    key=os.getenv("OX_LLM_API_KEY","").strip()
    if not base or not model:
        return {"reply":"Consigo responder saudações e fazer cálculos simples sem um modelo externo. Para responder perguntas gerais, configure um provedor de IA no Render (OX_LLM_BASE_URL, OX_LLM_MODEL e OX_LLM_API_KEY).", "source":"fallback"}
    endpoint=base if base.endswith("/chat/completions") else base+"/chat/completions"
    history=[]
    for item in data.history[-8:]:
        role=item.get("role")
        content=item.get("content","")
        if role in ("user","assistant") and isinstance(content,str):
            history.append({"role":role,"content":content[:4000]})
    payload={"model":model,"messages":[
      {"role":"system","content":"Você é a OX IA. Responda em português do Brasil, com clareza e objetividade. Ajude com perguntas simples, explique cálculos passo a passo quando solicitado. Se não souber, admita. Não invente fatos."},
      *history, {"role":"user","content":message}
    ],"temperature":0.4,"max_tokens":800}
    headers={"Content-Type":"application/json"}
    if key: headers["Authorization"]="Bearer "+key
    req=urllib.request.Request(endpoint,data=json.dumps(payload).encode(),headers=headers,method="POST")
    try:
        with urllib.request.urlopen(req,timeout=35) as response:
            result=json.loads(response.read())
        reply=result["choices"][0]["message"]["content"].strip()
        if not reply: raise ValueError("empty response")
        return {"reply":reply,"source":"ai"}
    except urllib.error.HTTPError as e:
        raise HTTPException(502, "O provedor de IA recusou a solicitação. Confira as configurações.")
    except Exception:
        raise HTTPException(503, "Não foi possível obter uma resposta agora. Verifique o provedor de IA.")
