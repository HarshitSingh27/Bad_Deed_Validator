from decimal import Decimal

from src.money_parser import parse_money_text_to_decimal, parse_numeric_amount_to_decimal


def test_parse_money_text_simple_million_thousand():
    text = "One Million Two Hundred Thousand Dollars"
    value = parse_money_text_to_decimal(text)
    assert value == Decimal("1200000")


def test_parse_numeric_amount_to_decimal():
    text = "$1,250,000.00"
    value = parse_numeric_amount_to_decimal(text)
    assert value == Decimal("1250000.00")


