"""CLI for fin-tax-brackets."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import TaxEngine

DEFAULT_BRACKETS = [
    {"up_to": 12570, "rate": 0},
    {"up_to": 50270, "rate": 0.20},
    {"up_to": 125140, "rate": 0.40},
    {"up_to": None, "rate": 0.45},
]


def build_parser():
    p = argparse.ArgumentParser(
        prog="fin-tax-brackets", description="Compute progressive income tax."
    )
    p.add_argument("--income", type=float, required=True)
    p.add_argument(
        "--config", type=Path, default=None, help="JSON {brackets, allowance, allowance_taper}"
    )
    p.add_argument("--monthly", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.config:
            config = json.loads(args.config.read_text(encoding="utf-8"))
            engine = TaxEngine(
                config.get("brackets", DEFAULT_BRACKETS),
                allowance=config.get("allowance", 0),
                allowance_taper=config.get("allowance_taper"),
            )
        else:
            engine = TaxEngine(DEFAULT_BRACKETS)
        result = engine.monthly(args.income) if args.monthly else engine.compute(args.income)
        print(
            json.dumps(result, indent=2)
            if args.json
            else f"tax={result['tax']} net={result['net']} "
            f"effective={result['effective_rate_pct']}%"
        )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
