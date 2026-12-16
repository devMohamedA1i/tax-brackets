import json

from fin_tax_brackets import TaxEngine
from fin_tax_brackets.cli import main

UK_LIKE = [
    {"up_to": 12570, "rate": 0},
    {"up_to": 50270, "rate": 0.20},
    {"up_to": None, "rate": 0.40},
]


def test_progressive_bands():
    engine = TaxEngine(UK_LIKE)
    result = engine.compute(60000)
    assert result["taxable"] == 60000.0
    assert result["tax"] == 7540 + 3892
    assert result["marginal_rate_pct"] == 40.0
    monthly = engine.monthly(60000)
    assert abs(monthly["monthly_tax"] * 12 - result["tax"]) < 0.12


def test_allowance_and_taper():
    engine = TaxEngine(
        [{"up_to": None, "rate": 0.2}],
        allowance=10000,
        allowance_taper={"threshold": 100000, "rate": 0.5},
    )
    assert engine.effective_allowance(90000) == 10000
    assert engine.effective_allowance(120000) == 0


def test_cli(capsys):
    assert main(["--income", "60000", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["tax"] == 11432.0
