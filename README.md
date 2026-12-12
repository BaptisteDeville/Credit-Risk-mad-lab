# Credit Risk Lab - 6 Progressive Exercises

Python 3.10+ mini-project for introductory credit-risk, statistics, and Monte Carlo concepts. Install the project dependencies with:

```powershell
python -m pip install -r requirements.txt
```

## Run

From the `credit_risk_lab` folder in the VS Code terminal:

```powershell
python main.py
```

If `python` does not work on Windows, try `py main.py`. Python must be installed.

## Important Assumptions

The RWA calculations are **pedagogical approximations**: RWA = EAD x a fixed risk weight. This is not a Basel 3.1 implementation. Each portfolio line represents an aggregated exposure with one default event in the simulation. Base-model defaults are independent. The VaR value shown here is a simulated-loss quantile, not regulatory capital.

## Exercises - Try Before Opening solutions.py

1. **Easy - descriptive statistics**: identify the product with the highest Expected Loss (EL = EAD x PD x LGD). Use `max(..., key=...)`. Then calculate total EL manually.
2. **Easy/medium - capital efficiency**: calculate RWA density = total(RWA) / total(EAD). Interpret the result and identify the product with the highest risk weight.
3. **Medium - stress testing**: multiply every PD by 2 and cap it at 100%, then recalculate portfolio EL without modifying the original objects. Compare the stressed EL with the initial EL.
4. **Medium/difficult - RWA optimization**: allocate the budget defined in `config.py` (EUR 1,500,000 by default) of divisible EAD mitigation across products. Each euro removed reduces EAD by one euro and RWA by the product risk weight. Which allocation maximizes RWA savings? Implement a greedy algorithm with `sorted`.
5. **Difficult - Monte Carlo**: simulate 20,000 default scenarios and calculate mean loss and the 99% loss quantile. Compare simulated mean loss with theoretical EL. Explain why the quantile can be unstable when defaults are rare.
6. **Difficult+ - systemic factor**: in 5% of scenarios, trigger a crisis that triples PDs. Simulate total loss and compare mean loss and the 99% quantile with the base model. Explain why this creates default dependence without changing each product's individual default test.

## Reporting and optimization settings

- `config.py`: change `OPTIMIZATION_BUDGET` once to update both optimization approaches and the exercise solution.
- `reporting.py`: `print_portfolio(products, title, baseline=None)` and `print_simulation(losses, title, baseline=None, detailed=True)` handle reusable reports. Both return dictionaries of calculated metrics.
- The optional portfolio comparison matches products by name (assumed unique).

## What to Learn

- `models.py`: `Enum`, `@dataclass`, and objects.
- `risk.py`: `class`, `self`, methods, `for`, `if`, `return`, and statistical functions.
- `main.py`: module imports and real program execution.
- `solutions.py`: exercise solutions. Call the functions in `main.py` only after completing the exercises yourself.

## Quick Verification

Initial totals are: EAD = EUR 4,300,000, EL = EUR 47,100, and RWA = EUR 2,475,000. RWA density is approximately 57.56%. With the default EUR 1,500,000 budget, removing EUR 1,000,000 of SME loans and EUR 500,000 of Cards saves EUR 1,375,000 of RWA.

## Commented Version - Reading Guide

This edition preserves the original executable code and provides English comments about instructions, parameters, types, structures, and assumptions. Read `main.py`, `models.py`, `risk.py`, and `solutions.py` in that order. Comments start with `#` and Python ignores them. Docstrings in triple quotes document modules or functions. English names are preserved.

### Test Every Solution

From the terminal, without modifying `main.py`:

```powershell
python -c "from models import sample_portfolio; from solutions import *; p=sample_portfolio(); print(ex1_largest_expected_loss(p)); print(ex2_rwa_density(p)); print(ex3_stress_pd(p)); print(ex4_capital_optimization(p)); print(ex5_monte_carlo(p)); print(ex6_correlated_stress(p))"
```

Alternatively, add the following inside `main()`:

```python
from solutions import ex3_stress_pd
print(ex3_stress_pd(products))
```

### Mathematics

For each exposure i, loss is L_i = EAD_i x LGD_i x D_i, where D_i follows Bernoulli(PD_i). Total loss L is the sum of all L_i.

E[L] = sum(EAD_i x LGD_i x PD_i), even with dependent defaults.

Under independence:

Var(L) = sum((EAD_i x LGD_i)^2 x PD_i x (1 - PD_i)).

The simulation estimates the distribution of L. The 99% quantile is not regulatory capital. The optimization is a linear problem:

- maximize sum(RW_i x mitigation_i)
- 0 <= mitigation_i <= EAD_i
- sum(mitigation_i) <= budget

Real guarantees can follow much more complex rules.

### Quick Experiments

- In `main.py`, replace `scenarios=10_000` with `100_000` and compare the mean.
- Change `seed=42` to `seed=43`: the simulated result changes, but theoretical EL does not.
- In `models.py`, double the PD for Cards and observe the effect on EL and RWA.
- To inspect variables in VS Code, place a breakpoint on `loss = 0.0` in `risk.py`, start the Python debugger (F5), and step through with F10/F11.
