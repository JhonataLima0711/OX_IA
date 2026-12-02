from app.math_engine import calculate, format_number
from app import knowledge

def test_math():
    assert format_number(calculate("25 * 18")) == "450"

def test_json_knowledge():
    assert "Olá" in knowledge.find("oi")
