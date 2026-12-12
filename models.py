# The dataclass decorator from the standard library generates __init__, __repr__, and __eq__
# from the annotated attributes.
from dataclasses import dataclass
from dataclasses import replace
# Enum defines a finite set of named members that can be iterated over.
from enum import Enum
from config import OPTIMIZATION_BUDGET


# Declare an Enum-based class that groups product categories.
class ProductType(Enum):
    # MORTGAGE is the Python member name; "Mortgage" is the value returned by
    # ProductType.MORTGAGE.value.
    MORTGAGE = "Mortgage"
    # Corporate loan member.
    CORPORATE = "Corporate loan"
    # Credit card member.
    CREDIT_CARD = "Credit card"
    # Trade finance member.
    TRADE_FINANCE = "Trade finance"


# frozen=True prevents normal attribute reassignment after creation; replace()
# creates an updated copy.
@dataclass(frozen=True)
# Declare the exposure data model. The dataclass generates a constructor with these fields.
class CreditProduct:
    # The annotation documents that name is expected to be a string.
    name: str
    # Product category, represented by the ProductType Enum.
    product_type: ProductType
    # EAD: Exposure at Default, the amount exposed to loss in EUR.
    ead: float
    # PD: annual Probability of Default, represented between 0 and 1.
    pd: float
    # LGD: Loss Given Default, the fraction of EAD lost after default.
    lgd: float
    # Risk weight: coefficient used to calculate RWA.
    risk_weight: float


# Function with no arguments that returns a list of CreditProduct objects.
def sample_portfolio() -> list[CreditProduct]:
    # Build and return a new list on every call.
    return [
        # Home loans: EL = EUR 4,000 and RWA = EUR 700,000.
        CreditProduct("Home loans", ProductType.MORTGAGE, 2_000_000, 0.01, 0.20, 0.35),
        # SME loans: EL = EUR 13,500 and RWA = EUR 1,000,000.
        CreditProduct("SME loans", ProductType.CORPORATE, 1_000_000, 0.03, 0.45, 1.00),
        # Credit cards: EL = EUR 24,000 and RWA = EUR 375,000.
        CreditProduct("Cards", ProductType.CREDIT_CARD, 500_000, 0.06, 0.80, 0.75),
        # Guarantees: EL = EUR 5,600 and RWA = EUR 400,000.
        CreditProduct("Guarantees", ProductType.TRADE_FINANCE, 800_000, 0.02, 0.35, 0.50),
    ]
# Exercise 2: Create a portfolio sample with every PD doubled.
def sample_portfolio_DoublePD() -> list[CreditProduct]:
    return [
        replace(product, pd=min(product.pd * 2, 1.0))
        for product in sample_portfolio()
    ]

## Exercise 3: Allocate the EAD reduction budget to minimize RWA.
def sample_portfolio_MinRWA(budget: float = OPTIMIZATION_BUDGET,
                            products: list[CreditProduct] | None = None) -> list[CreditProduct]:
    if products is None:
        products = sample_portfolio()
    if not 0 <= budget <= sum(p.ead for p in products):
        raise ValueError("Budget must be between zero and total portfolio EAD")
    cuts: dict[str, float] = {}
    remaining = budget

    for product in sorted(products, key=lambda p: p.risk_weight, reverse=True):
        removed = min(product.ead, remaining)
        cuts[product.name] = removed
        remaining -= removed

    if remaining > 0:
        raise ValueError("EAD reduction exceeds the portfolio's total EAD")

    return [
        replace(product, ead=product.ead - cuts[product.name])
        for product in products
    ]
