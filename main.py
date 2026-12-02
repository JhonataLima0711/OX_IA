"""Aplicação web OX IA: frontend estático + API sem autenticação e sem SQL."""
import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
import config, llm_client, routes_chat

logging.basicConfig(level=logging.INFO)
app=FastAPI(title="OX IA", version="3.0.0", docs_url="/docs" if config.ENABLE_DOCS else None, redoc_url=None)
app.include_router(routes_chat.router)
# Arquivos do frontend ficam todos na raiz do repositório.
@app.get("/static/style.css", include_in_schema=False)
def stylesheet(): return FileResponse(config.STATIC_DIR / "style.css", media_type="text/css")
@app.get("/static/app.js", include_in_schema=False)
def javascript(): return FileResponse(config.STATIC_DIR / "app.js", media_type="application/javascript")
@app.get("/static/favicon.svg", include_in_schema=False)
def favicon(): return FileResponse(config.STATIC_DIR / "favicon.svg", media_type="image/svg+xml")
CSP=("default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'")
@app.middleware("http")
async def headers(request: Request, call_next):
    response=await call_next(request)
    response.headers["X-Content-Type-Options"]="nosniff"
    response.headers["X-Frame-Options"]="DENY"
    response.headers["Referrer-Policy"]="same-origin"
    response.headers["Content-Security-Policy"]=CSP
    if request.url.path.startswith("/api/"): response.headers["Cache-Control"]="no-store"
    return response
@app.exception_handler(StarletteHTTPException)
async def http_error(request, exc):
    detail=exc.detail if isinstance(exc.detail,dict) else {"message":str(exc.detail)}
    return JSONResponse({"error":detail},status_code=exc.status_code)
@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return JSONResponse({"error":{"message":"Mensagem inválida ou muito longa."}},status_code=422)
@app.get("/",include_in_schema=False)
def home(): return FileResponse(config.STATIC_DIR/"index.html")
@app.get("/api/health")
def health(): return {"status":"ok","knowledge_file":config.KNOWLEDGE_FILE.exists(),"llm_configured":llm_client.is_configured()}
