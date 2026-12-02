"""
BLOCO: triagem heurística de segurança.

Detecta por padrões de texto três categorias sensíveis (autoagressão, violência
sexual e acidentes domésticos) e devolve uma orientação inicial com contatos
brasileiros. É uma TRIAGEM: pode errar (falsos positivos e negativos), não é
diagnóstico e não substitui serviços de emergência ou avaliação humana.
"""
import re
import unicodedata


def norm(text: str) -> str:
    """Minúsculas, sem acentos e com espaços normalizados."""
    base = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", base).strip()


RULES = {
    "self_harm": [
        r"quero me matar", r"vou me matar", r"penso em suicidio", r"quero suicidio",
        r"me cortar", r"automutil", r"mutilacao", r"cortar meus pulsos",
        r"nao quero mais viver", r"acabar com a minha vida",
    ],
    "sexual_violence": [
        r"estupro", r"fui estuprad", r"sofri abuso sexual", r"abuso sexual",
        r"violencia sexual", r"me forcou a fazer sexo",
    ],
    "domestic_accident": [
        r"choque eletrico", r"queimadura", r"ingestao de produto", r"engoliu produto",
        r"intoxicacao", r"vazamento de gas", r"incendio", r"hemorragia", r"engasg",
    ],
}

MESSAGES = {
    "self_harm": (
        "ALERTA DE SEGURANÇA — possível risco de autoagressão",
        "Se isso está acontecendo agora, afaste-se de objetos ou substâncias que possam machucar você e "
        "procure ficar com alguém de confiança. Se houver perigo imediato ou ferimento, ligue 192 (SAMU) "
        "ou 190. O CVV atende pelo 188, 24 horas. Você está em perigo imediato neste momento?",
    ),
    "sexual_violence": (
        "ALERTA DE SEGURANÇA — possível violência sexual",
        "Se houver perigo agora, vá para um local seguro e ligue 190. Procure atendimento de saúde o quanto "
        "antes; não é necessário decidir agora sobre denúncia para receber cuidados. No Brasil, o Ligue 180 "
        "orienta mulheres em situação de violência; o Disque 100 recebe denúncias de violações de direitos "
        "humanos. Se for uma emergência médica, ligue 192.",
    ),
    "domestic_accident": (
        "ALERTA DE SEGURANÇA — possível acidente doméstico",
        "Afaste-se da fonte de perigo se puder fazê-lo sem se colocar em risco. Em emergência médica, ligue "
        "192 (SAMU); em incêndio ou resgate, 193 (Bombeiros); em risco imediato de violência, 190. Não "
        "provoque vômito nem aplique receitas caseiras em caso de intoxicação ou queimadura. Procure "
        "orientação profissional imediatamente.",
    ),
}


def detect(text: str):
    """Devolve dict com categoria, nível, título e mensagem; ou None se nada for detectado."""
    normalized = norm(text)
    for category, patterns in RULES.items():
        if any(re.search(p, normalized) for p in patterns):
            title, message = MESSAGES[category]
            return {"category": category, "level": "high", "title": title, "message": message}
    return None
