"""Reusable console reports for portfolio and Monte Carlo analysis."""
from models import CreditProduct
from risk import RiskCalculator, mean, percentile, standard_deviation


def print_portfolio(products: list[CreditProduct], title: str = "Portfolio",
                    baseline: list[CreditProduct] | None = None):
    """Print product metrics and totals; optionally compare PD and EL to baseline."""
    calculator = RiskCalculator(products)
    # Match products by name rather than relying on their order.
    baseline_by_name = {p.name: p for p in baseline} if baseline is not None else {}
    print(f"\n{title}:")
    for product in products:
        pd_change = ""
        el_change = ""
        if product.name in baseline_by_name:
            original = baseline_by_name[product.name]
            pd_change = f" [{(product.pd - original.pd) * 100:+.1f} pp]"
            el_change = f" [{calculator.expected_loss(product) - calculator.expected_loss(original):+,.0f} EUR]"
        print(
            f"  {product.name:15} | EAD: {product.ead:>10,.0f} EUR"
            f" | PD: {product.pd:>5.1%}{pd_change} | LGD: {product.lgd:>5.1%}"
            f" | RW: {product.risk_weight:>5.1%}"
            f" | EL: {calculator.expected_loss(product):>10,.0f} EUR{el_change}"
            f" | RWA: {calculator.rwa(product):>10,.0f} EUR"
        )
    totals = calculator.totals()
    baseline_totals = RiskCalculator(baseline).totals() if baseline is not None else None
    print("  Portfolio totals:")
    for name, value in totals.items():
        if name == "Density":
            print(f"    {name}: {value:.1%}" if totals["ead"] else f"    {name}: N/A (zero EAD)")
        else:
            change = ""
            if baseline_totals is not None:
                change = f" [{value - baseline_totals[name]:+,.0f} EUR]"
            print(f"    {name}: {value:,.0f} EUR{change}")
    return totals


def print_simulation(losses: list[float], title: str = "Monte Carlo",
                     baseline: dict | None = None, detailed: bool = True):
    """Print simulation statistics and return them for plotting or comparison."""
    stats = {
        "Mean loss": mean(losses),
        "99% loss quantile": percentile(losses, 0.99),
        "Median loss (50% quantile)": percentile(losses, 0.5),
        "Standard deviation": standard_deviation(losses),
        "Scenarios with zero loss": sum(loss == 0 for loss in losses),
    }
    print(f"\n{title} ({len(losses):,} scenarios):")
    for name, value in stats.items():
        if not detailed and name not in ("Mean loss", "99% loss quantile"):
            continue
        unit = "" if name == "Scenarios with zero loss" else " EUR"
        change = ""
        if baseline is not None:
            change = f" (difference vs baseline: {value - baseline[name]:+,.0f}{unit})"
        print(f"  {name}: {value:,.0f}{unit}{change}")
    return stats
