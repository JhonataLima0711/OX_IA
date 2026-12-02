"""
BLOCO: segurança — senhas, tokens de sessão, validação e limitação de taxa.

Usa apenas a biblioteca padrão (sem dependências extras):
- senhas: PBKDF2-HMAC-SHA256 com sal aleatório e comparação em tempo constante;
- sessão: token assinado com HMAC-SHA256 e data de expiração (guardado em cookie HttpOnly);
- rate limit: janela deslizante em memória (por instância do servidor).
"""
import base64
import functools
import hashlib
import hmac
import re
import secrets
import threading
import time
from collections import defaultdict, deque

PBKDF2_ITERATIONS = 600_000
EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,255}\.[^@\s]{2,}$")


# --- Utilidades base64 ------------------------------------------------------
def _b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


# --- Senhas -----------------------------------------------------------------
def hash_password(password: str, iterations: int = PBKDF2_ITERATIONS) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations)
    return f"pbkdf2_sha256${iterations}${_b64(salt)}${_b64(digest)}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, iterations, salt, digest = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), _unb64(salt), int(iterations))
        return hmac.compare_digest(candidate, _unb64(digest))
    except (ValueError, TypeError):
        return False


@functools.lru_cache(maxsize=1)
def dummy_hash() -> str:
    """Hash descartável usado para gastar o mesmo tempo quando o e-mail não existe."""
    return hash_password("senha-descartavel")


def normalize_email(email: str) -> str | None:
    """Devolve o e-mail normalizado (minúsculo) ou None se for inválido."""
    value = (email or "").strip().lower()
    if len(value) > 254 or not EMAIL_RE.match(value):
        return None
    return value


def password_problem(password: str) -> str | None:
    """Devolve a mensagem de erro de uma senha inadequada, ou None se estiver ok."""
    if len(password) < 8:
        return "A senha deve ter pelo menos 8 caracteres."
    if len(password) > 128:
        return "A senha deve ter no máximo 128 caracteres."
    return None


# --- Token de sessão --------------------------------------------------------
def create_token(user_id: str, secret: str, ttl_seconds: int, now: float | None = None) -> str:
    expires = int((time.time() if now is None else now) + ttl_seconds)
    payload = f"{user_id}:{expires}".encode()
    signature = hmac.new(secret.encode(), payload, hashlib.sha256).digest()
    return f"{_b64(payload)}.{_b64(signature)}"


def read_token(token: str, secret: str, now: float | None = None) -> str | None:
    """Devolve o user_id se o token for autêntico e não expirado; senão None."""
    try:
        payload_part, signature_part = token.split(".")
        payload, signature = _unb64(payload_part), _unb64(signature_part)
        expected = hmac.new(secret.encode(), payload, hashlib.sha256).digest()
        if not hmac.compare_digest(signature, expected):
            return None
        user_id, expires = payload.decode().rsplit(":", 1)
        if int(expires) < (time.time() if now is None else now):
            return None
        return user_id
    except (ValueError, TypeError, UnicodeDecodeError):
        return None


# --- Limitação de taxa ------------------------------------------------------
class RateLimiter:
    """Janela deslizante em memória. Em várias instâncias, cada uma conta separado."""

    def __init__(self) -> None:
        self._hits: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str, limit: int, window_seconds: float, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        with self._lock:
            if len(self._hits) > 10_000:  # evita crescimento indefinido
                self._hits = defaultdict(deque, {k: v for k, v in self._hits.items() if v and v[-1] > now - window_seconds})
            hits = self._hits[key]
            while hits and hits[0] <= now - window_seconds:
                hits.popleft()
            if len(hits) >= limit:
                return False
            hits.append(now)
            return True


limiter = RateLimiter()
