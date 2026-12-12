from dataclasses import replace

import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter

from config import OPTIMIZATION_BUDGET
from models import sample_portfolio, sample_portfolio_DoublePD, sample_portfolio_MinRWA
from risk import RiskCalculator, simulate_losses, simulate_losses_crisis
from reporting import print_portfolio, print_simulation
from solutions import ex4_capital_optimization


def main(optimization_budget: float = OPTIMIZATION_BUDGET):
    products = sample_portfolio()
    calculator = RiskCalculator(products)
    print("=== CREDIT RISK LAB ===")
    print_portfolio(products, "Baseline")

    # Three-scenario Monte Carlo demonstration.
    losses = simulate_losses(products, scenarios=3, seed=42)
    print_simulation(losses, detailed=False)

    # Exercise 1: Find the product with the largest expected loss.
    riskiest_product = max(products, key=calculator.expected_loss)
    print_portfolio([riskiest_product], "Riskiest product by expected loss")

    # Exercise 2: Double and quadruple PDs without changing the original products.
    stressed = [replace(p, pd=min(1, p.pd * 2)) for p in products]
    stressed2 = [replace(p, pd=min(1, p.pd * 4)) for p in products]
    print_portfolio(stressed, "Stress PDx2 portfolio", baseline=products)
    print_portfolio(stressed2, "Stress PDx4 portfolio", baseline=products)

    # Alternative approach using a newly constructed stressed portfolio.
    print_portfolio(sample_portfolio_DoublePD(), "Recession stress", baseline=products)

    # Exercise 3: Both optimization approaches use the SAME budget.
    optimized_products = sample_portfolio_MinRWA(budget=optimization_budget, products=products)
    print_portfolio(optimized_products,
                    f"Portfolio after removing EUR {optimization_budget:,.0f} from highest RW first",
                    baseline=products)
    # Alternative approach: calculate RWA savings without creating a new portfolio.
    allocations, rwa_saved = ex4_capital_optimization(products, budget=optimization_budget)
    for name, allocation in allocations.items():
        print(f"  {name}: {allocation:,.0f} EUR removed")
    print(f"  RWA saved: {rwa_saved:,.0f} EUR")

    # Exercise 4: Run 20,000 simulations and plot the loss distribution.
    losses_20k = simulate_losses(products, scenarios=20_000, seed=42)
    stats = print_simulation(losses_20k)
    mean_loss_20k = stats["Mean loss"]
    quantile_99_20k = stats["99% loss quantile"]
    median_explanation = (
        f"{stats['Scenarios with zero loss']:,} of {len(losses_20k):,} simulations had EUR 0 loss. "
        "A EUR 0 median means at least half the scenarios had no losses; "
        "rare large losses can still make the mean higher."
    )
    print("  99% quantile: at least 99% of simulated losses are at or below this amount.")
    print(f"  Median explanation: {median_explanation}")

    plt.hist(losses_20k, bins=50, edgecolor="white")
    plt.axvline(mean_loss_20k, color="red", linestyle="--", linewidth=2,
                label=f"Mean: {mean_loss_20k:,.0f} EUR")
    plt.axvline(quantile_99_20k, color="blue", linestyle=":", linewidth=2,
                label=f"99% quantile: {quantile_99_20k:,.0f} EUR")
    plt.gca().xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    plt.title("Loss distribution (20,000 simulations)")
    plt.xlabel("Loss (EUR)")
    plt.ylabel("Number of simulations")
    plt.legend()
    plt.figtext(0.5, 0.01, median_explanation, ha="center", wrap=True)
    plt.tight_layout(rect=(0, 0.12, 1, 1))
    plt.show()

    # Exercise 5: Compare crisis simulation against the baseline simulation.
    losses_crisis = simulate_losses_crisis(products, scenarios=20_000, seed=42,
                                           crisis_probability=0.05, pd_multiplier=5)
    print_simulation(losses_crisis, "Monte Carlo with crisis", baseline=stats)


if __name__ == "__main__":
    main()
