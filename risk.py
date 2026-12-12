# Import the standard random module for pseudo-random number generation.
import random
# Import the square root function used to calculate standard deviation.
from math import sqrt

# Import the CreditProduct model for type annotations and calculations.
from models import CreditProduct


# Class that groups risk calculations for a portfolio.
class RiskCalculator:
    # __init__ is called automatically when RiskCalculator(products) is created.
    def __init__(self, products: list[CreditProduct]):
        # Store the list reference in an instance attribute.
        self.products = products

    # Calculate the expected loss for one exposure.
    def expected_loss(self, product: CreditProduct) -> float:
        # EL = EAD x PD x LGD.
        return product.ead * product.pd * product.lgd

    # Calculate risk-weighted assets for one exposure.
    def rwa(self, product: CreditProduct) -> float:
        # RWA = EAD x fixed risk weight.
        return product.ead * product.risk_weight

    # Return the portfolio totals in a dictionary.
    def totals(self) -> dict[str, float]:
        return {
            # Sum all exposure amounts.
            "ead": sum(p.ead for p in self.products),
            # Sum the expected loss for every product.
            "expected_loss": sum(self.expected_loss(p) for p in self.products),
            # Sum RWA across all products.
            "rwa": sum(self.rwa(p) for p in self.products),
            "Density": sum(self.rwa(p) for p in self.products) / sum(p.ead for p in self.products)
            if sum(p.ead for p in self.products) else 0.0,
        }


# Independent function that accepts exposures, a scenario count, and a random seed.
def simulate_losses(products: list[CreditProduct], scenarios=10_000, seed=42) -> list[float]:
    # Model one independent Bernoulli default event per aggregated exposure.
    """Independent Bernoulli defaults; each row represents one aggregated exposure."""
    # At least one scenario is required.
    if scenarios < 1:
        # Raise an explicit value error.
        raise ValueError("scenarios must be at least 1")
    # A fixed seed makes the generated sequence reproducible.
    rng = random.Random(seed)
    # Store one total loss per scenario.
    losses = []
    # Each iteration represents one possible scenario.
    for _ in range(scenarios):
        # Reset total loss for the current scenario.
        loss = 0.0
        # Test default status for every exposure in this scenario.
        for p in products:
            # A uniform draw below PD triggers a default.
            if rng.random() < p.pd:
                # Add EAD x LGD to the scenario loss.
                loss += p.ead * p.lgd
        # Include the scenario result even when it is zero.
        losses.append(loss)
    # The sample mean converges to total expected loss as scenarios increase.
    return losses


# Simulate losses with an annual crisis probability and PD multiplier.
def simulate_losses_crisis(products: list[CreditProduct], scenarios=10_000, seed=42, crisis_probability=0.05, pd_multiplier=3) -> list[float]:
    """Conditionally independent Bernoulli defaults with a shared crisis factor."""
    if scenarios < 1:
        raise ValueError("scenarios must be at least 1")
    rng = random.Random(seed)
    losses = []

    for _ in range(scenarios):
        crisis = rng.random() < crisis_probability
        loss = 0.0

        for p in products:
            effective_pd = min(p.pd * pd_multiplier, 1.0) if crisis else p.pd
            if rng.random() < effective_pd:
                loss += p.ead * p.lgd

        losses.append(loss)

    return losses

# Calculate an empirical quantile using the nearest-rank method.
def percentile(values: list[float], q: float) -> float:
    # Reject empty lists and quantiles outside [0, 1].
    if not values or not 0 <= q <= 1:
        raise ValueError("values must be non-empty and q between 0 and 1")
    # Sort without modifying the original list.
    ordered = sorted(values)
    # Convert the quantile rank to a zero-based index.
    index = max(0, min(len(ordered) - 1, int(q * len(ordered) + 0.999999999) - 1))
    return ordered[index]


# Calculate the arithmetic mean.
def mean(values: list[float]) -> float:
    # Division by the number of observations.
    return sum(values) / len(values)


# Calculate population standard deviation (divide by N, not N-1).
def standard_deviation(values: list[float]) -> float:
    # Calculate the mean once.
    avg = mean(values)
    # Return dispersion in the same unit as the losses.
    return sqrt(sum((x - avg) ** 2 for x in values) / len(values))
