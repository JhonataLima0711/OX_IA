"""Configura o ambiente ANTES de importar a aplicação: SQLite temporário, sem LLM, sem Postgres."""
import os
import tempfile

_tmp = tempfile.mkdtemp(prefix="ox_test_")
os.environ["OX_SQLITE_PATH"] = os.path.join(_tmp, "test.db")
os.environ["OX_SECRET_KEY"] = "chave-de-teste-chave-de-teste-chave-de-teste"
os.environ["OX_ENV"] = "development"
for name in ("DATABASE_URL", "OX_LLM_BASE_URL", "OX_LLM_MODEL", "OX_LLM_API_KEY"):
    os.environ.pop(name, None)
