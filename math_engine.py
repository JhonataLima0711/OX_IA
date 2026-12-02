"""
BLOCO: motor matemático seguro.

Interpreta a expressão por AST (ast.parse) e só aceita números, parênteses e os
operadores + - * / // % **. Não usa eval/exec e rejeita nomes, chamadas de
função, atributos e qualquer outro nó. Há limites de tamanho, expoente e
magnitude para evitar abuso.
"""
import ast
import math
import operator

MAX_EXPRESSION_CHARS = 200
MAX_EXPONENT = 8
MAX_RESULT = 1e100

_BINARY = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}
_UNARY = {ast.USub: operator.neg, ast.UAdd: operator.pos}


def calculate(expression: str):
    """Calcula a expressão ou levanta ValueError com mensagem em português."""
    expression = expression.replace(",", ".").strip()
    if not expression or len(expression) > MAX_EXPRESSION_CHARS:
        raise ValueError("Expressão vazia ou grande demais.")
    try:
        tree = ast.parse(expression, mode="eval")
    except (SyntaxError, ValueError, RecursionError) as exc:
        raise ValueError("Não consegui interpretar essa expressão matemática.") from exc

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BINARY:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
                raise ValueError("Expoente acima do limite permitido.")
            value = _BINARY[type(node.op)](left, right)
            if isinstance(value, complex) or not math.isfinite(value) or abs(value) > MAX_RESULT:
                raise ValueError("Resultado fora do limite permitido.")
            return value
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
            return _UNARY[type(node.op)](visit(node.operand))
        raise ValueError("Use números, parênteses e as operações +, -, *, /, //, %, **.")

    try:
        return visit(tree)
    except ZeroDivisionError as exc:
        raise ValueError("Divisão por zero não é permitida.") from exc
    except RecursionError as exc:
        raise ValueError("Expressão complexa demais.") from exc


def format_number(value) -> str:
    """Formata o resultado sem casas desnecessárias (60.0 -> 60)."""
    if isinstance(value, float):
        if value.is_integer() and abs(value) < 1e15:
            return str(int(value))
        return format(value, ".10g")
    return str(value)
