# fin-tax-brackets

Configurable progressive tax-bracket engine supporting UK/US-style bands, allowances, and allowance taper. A Python package for fintech, ledgers, pricing, and risk mathematics that runs locally, with a test suite designed to pass completely offline.

## Problem

Income tax is marginal by band with allowances that can taper away. This engine computes tax, effective/marginal rates, and per-band breakdowns from plain JSON config.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Tax the default UK-like bands:

```bash
fin-tax-brackets --income 60000 --json
```

3. Custom config with taper:

```bash
fin-tax-brackets --income 120000 --config tax.json --monthly
```

## Architecture

Brackets are `{up_to, rate}` (rate as a fraction; last `up_to: null` is open-ended). Taxable income is gross minus the effective allowance; each band taxes only its slice. Taper reduces allowance above a threshold at a configurable rate.

## Usage

```python
from fin_tax_brackets import TaxEngine

engine = TaxEngine(brackets)
print(engine.compute(60000)["tax"])
```

CLI flags: required `--income`, `--config PATH`, `--monthly`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
