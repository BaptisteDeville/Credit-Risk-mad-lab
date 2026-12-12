# Solution module: the functions below implement the exercises in README.md.
"""Solutions for exercises in README.md. Try before opening!"""
# replace creates a modified dataclass copy without changing the frozen original.
from dataclasses import replace
# Import the class used in type annotations.
from models import CreditProduct
from config import OPTIMIZATION_BUDGET
# Reuse the existing calculation functions from risk.py.
from risk import RiskCalculator, mean, percentile, simulate_losses


# Exercise 1: Return the CreditProduct with the largest expected loss.
def ex1_largest_expected_loss(products: list[CreditProduct]) -> CreditProduct:
    # Build a calculator for this portfolio.
    calc = RiskCalculator(products)
    # Compare products using each one's expected loss.
    return max(products, key=calc.expected_loss)


# Exercise 2: Return RWA density as a decimal.
def ex2_rwa_density(products: list[CreditProduct]) -> float:
    # Calculate the portfolio totals.
    totals = RiskCalculator(products).totals()
    # Divide total RWA by total EAD.
    return totals["rwa"] / totals["ead"]


# Exercise 3: Multiply every PD by a factor, capped at 100%.
def ex3_stress_pd(products: list[CreditProduct], multiplier=2.0) -> float:
    # Create updated copies while preserving the original portfolio.
    stressed = [replace(p, pd=min(1.0, p.pd * multiplier)) for p in products]
    # RWA remains unchanged because risk weights are fixed.
    return RiskCalculator(stressed).totals()["expected_loss"]


# Exercise 4: Allocate an EAD reduction budget to maximize RWA savings.
def ex4_capital_optimization(products: list[CreditProduct], budget=OPTIMIZATION_BUDGET):
    """Allocate finite mitigation to maximize RWA saved; assumes linear, divisible allocation.

    For each euro of mitigation, RWA saving equals the risk weight of that product.
    """
    if not 0 <= budget <= sum(p.ead for p in products):
        raise ValueError("Budget must be between zero and total portfolio EAD")
    # Track the remaining budget.
    remaining = budget
    # Store each product's mitigation allocation.
    allocations = {}
    # Process the highest risk weights first.
    for p in sorted(products, key=lambda x: x.risk_weight, reverse=True):
        # Allocate no more than the remaining budget or the product's EAD.
        amount = min(remaining, p.ead)
        # Record the allocation.
        allocations[p.name] = amount
        # Reduce the remaining budget.
        remaining -= amount
    # The greedy allocation is optimal because savings are linear and allocations are divisible.
    rwa_saved = sum(p.risk_weight * allocations[p.name] for p in products)
    # Return the allocations and total RWA savings.
    return allocations, rwa_saved


# Exercise 5: Run a Monte Carlo simulation and return two statistics.
def ex5_monte_carlo(products: list[CreditProduct]):
    # More scenarios reduce sampling error but do not remove model risk.
    losses = simulate_losses(products, scenarios=20_000, seed=7)
    # Return sample mean and 99% loss quantile.
    return {"average_loss": mean(losses), "var_99": percentile(losses, 0.99)}


# Exercise 6: Introduce a common systemic crisis factor across products.
def ex6_correlated_stress(products: list[CreditProduct], scenarios=20_000, seed=7):
    """Toy model: systemic crisis 5%; PDs triple in crisis, conditional independence."""
    # Import random locally for the exercise implementation.
    import random
    # Create a reproducible local random generator.
    rng = random.Random(seed)
    # Store loss for every scenario.
    losses = []
    # Each iteration represents an independent annual scenario.
    for _ in range(scenarios):
        # One crisis draw is common to all products in the scenario.
        crisis = rng.random() < 0.05
        # Sum losses across defaulted products.
        losses.append(sum(p.ead * p.lgd for p in products
                          # Use a 3x PD multiplier during a crisis and keep PD capped at 100%.
                          if rng.random() < min(1.0, p.pd * (3 if crisis else 1))))
    # Defaults are conditionally independent but marginally dependent.
    return {"average_loss": mean(losses), "var_99": percentile(losses, 0.99)}
