"""Orquestra respostas: segurança, matemática, arquivo JSON e LLM opcional."""
import re
from dataclasses import dataclass
import config, knowledge, llm_client
from llm_client import LLMUnavailable
from math_engine import calculate, format_number
from safety import detect, norm

MATH_PREFIXES = ("quanto e ", "quanto vale ", "calcule ", "calcula ", "calcular ", "resolva ", "resultado de ")
MATH_ALLOWED = re.compile(r"[0-9\s.,()+*/%\-]+")
NO_MATCH = ("Ainda não encontrei essa resposta no meu arquivo de conhecimento. "
            "Posso resolver contas matemáticas e responder perguntas simples cadastradas. "
            "Para perguntas mais amplas, configure um provedor de IA no Render.")
@dataclass
class Answer:
    reply: str
    source: str
    safety: dict | None = None

def extract_math(text):
    t = norm(text).replace("×", "*").replace("÷", "/").replace("^", "**").rstrip("?!. ")
    for prefix in MATH_PREFIXES:
        if t.startswith(prefix):
            expr=t[len(prefix):].strip()
            return expr if MATH_ALLOWED.fullmatch(expr.replace("**", "*")) else None
    if MATH_ALLOWED.fullmatch(t) and re.search(r"[+*/%()]", t): return t
    return None

def trim_history(history):
    kept=[]; total=0
    for item in reversed((history or [])[-config.HISTORY_LIMIT:]):
        if item.get("role") not in ("user", "assistant"): continue
        content=str(item.get("content", ""))[:4000]
        total += len(content)
        if total > config.HISTORY_MAX_CHARS: break
        kept.append({"role":item["role"],"content":content})
    return list(reversed(kept))

def answer(text, history=None):
    safety=detect(text)
    if safety: return Answer(safety["message"], "safety", safety)
    expression=extract_math(text)
    if expression is not None:
        try: return Answer("Resultado: " + format_number(calculate(expression)), "math")
        except ValueError as exc: return Answer(str(exc), "math")
    known=knowledge.find(text)
    if known: return Answer(known, "knowledge")
    if llm_client.is_configured():
        try: return Answer(llm_client.generate(text, trim_history(history), None), "llm")
        except LLMUnavailable: pass
    return Answer(NO_MATCH, "knowledge")
