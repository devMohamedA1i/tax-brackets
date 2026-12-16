"""Progressive tax-bracket engine with allowances and taper."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def _money(value):
    return float(value.quantize(CENT, rounding=ROUND_HALF_UP))


class TaxEngine:
    def __init__(self, brackets, allowance=0, allowance_taper=None):
        self.brackets = sorted(
            [
                (
                    Decimal(str(b["up_to"])) if b.get("up_to") is not None else None,
                    Decimal(str(b["rate"])),
                )
                for b in brackets or []
            ],
            key=lambda pair: (pair[0] is None, pair[0] or 0),
        )
        if not self.brackets:
            raise ValueError("at least one tax bracket is required")
        self.allowance = Decimal(str(allowance))
        self.allowance_taper = allowance_taper

    def effective_allowance(self, income):
        allowance = self.allowance
        income = Decimal(str(income))
        if self.allowance_taper:
            threshold = Decimal(str(self.allowance_taper.get("threshold", 0)))
            if income > threshold:
                reduction_rate = Decimal(str(self.allowance_taper.get("rate", 0.5)))
                allowance = max(Decimal("0"), allowance - (income - threshold) * reduction_rate)
        return allowance

    def compute(self, gross_income):
        gross = Decimal(str(gross_income))
        allowance = self.effective_allowance(gross)
        taxable = max(Decimal("0"), gross - allowance)
        tax = Decimal("0")
        breakdown = []
        previous_limit = Decimal("0")
        remaining = taxable
        for limit, rate in self.brackets:
            if remaining <= 0:
                break
            width = (
                remaining
                if limit is None
                else min(remaining, max(Decimal("0"), limit - previous_limit))
            )
            if width > 0:
                band_tax = width * rate
                tax += band_tax
                breakdown.append(
                    {
                        "up_to": float(limit) if limit is not None else None,
                        "rate_pct": float(rate * 100),
                        "taxable": float(width),
                        "tax": _money(band_tax),
                    }
                )
                remaining -= width
            if limit is not None:
                previous_limit = limit
        tax = tax.quantize(CENT, rounding=ROUND_HALF_UP)
        return {
            "gross": float(gross),
            "allowance": float(allowance),
            "taxable": float(taxable),
            "tax": float(tax),
            "net": float(gross - tax),
            "effective_rate_pct": round(float(tax / gross * 100), 4) if gross else 0.0,
            "marginal_rate_pct": float(breakdown[-1]["rate_pct"]) if breakdown else 0.0,
            "breakdown": breakdown,
        }

    def monthly(self, annual_income):
        annual = self.compute(annual_income)
        return {
            **annual,
            "monthly_tax": _money(Decimal(str(annual["tax"])) / 12),
            "monthly_net": _money(Decimal(str(annual["net"])) / 12),
        }
