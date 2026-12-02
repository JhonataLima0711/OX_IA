"""Base de conhecimento simples armazenada em data/conhecimento.json."""
import json, re, unicodedata
import config

def _norm(text):
    text = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]+", " ", text).strip()

def all_items():
    try:
        with config.KNOWLEDGE_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []

def find(text):
    wanted = _norm(text)
    if not wanted: return None
    stop = {"a","o","as","os","de","da","do","e","em","um","uma","para","por","com","que","qual","como","me","sobre","eh"}
    tokens = set(wanted.split()) - stop
    best, score = None, 0.0
    for item in all_items():
        question = _norm(str(item.get("question", "")))
        answer = item.get("answer")
        if not question or not isinstance(answer, str): continue
        if question == wanted: return answer
        other = set(question.split()) - stop
        if tokens and other:
            current = len(tokens & other) / len(tokens | other)
            if current > score: best, score = answer, current
    return best if score >= 0.5 else None
