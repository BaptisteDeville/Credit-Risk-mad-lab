# Credit Risk Lab

A Python lab for exploring a small credit portfolio. It calculates expected losses and RWA, tests stressed default probabilities, optimizes risk-weighted asset reduction, and runs Monte Carlo simulations. Created with the help of Copilot.

```mermaid
flowchart LR
    A[Portfolio] --> B[Risk calculations]
    B --> C[PD stress tests]
    C --> D[RWA optimization]
    D --> E[Loss simulations]
    E --> F[Crisis scenarios]
```

Running `main.py` prints the portfolio results and opens a histogram of the simulated losses, with the mean and 99% quantile marked on the chart.

## Requirements

- Python 3.10 or newer
- The packages in `requirements.txt`

From the project folder:

```powershell
python -m pip install -r requirements.txt
python main.py
```

On Windows, use `py main.py` instead if `python` does not work.

## Exercises

The starter code includes the exercises directly in `main.py`. Complete them before opening `solutions.py`.

| Exercise | What to do |
|---|---|
| 1 | Find the product with the largest expected loss: `EAD x PD x LGD`. |
| 2 | Calculate RWA density and find the product with the highest risk weight. |
| 3 | Compare portfolio metrics after multiplying PDs by 2 and 4. |
| 4 | Allocate the EAD reduction budget to the products with the highest risk weights. |
| 5 | Simulate 20,000 independent default scenarios and calculate the mean loss and 99% quantile. |
| 6 | Run 20,000 scenarios with a 5% crisis probability and triple PDs during a crisis. |

The default optimization budget is EUR 1,500,000. Change `OPTIMIZATION_BUDGET` in `config.py` if needed.

## Project files

- `main.py`: runs the examples and opens the loss-distribution chart.
- `models.py`: defines the portfolio products and data.
- `risk.py`: contains the risk calculations and Monte Carlo simulations.
- `reporting.py`: formats portfolio and simulation reports.
- `solutions.py`: reference solutions. Try the exercises first.
- `config.py`: contains the optimization budget.

## Useful experiments

- Increase the number of scenarios in `main.py` and compare the results.
- Change the random seed to see how simulations vary.
- Increase a product's PD in `models.py` and rerun the project.
- Set a breakpoint on `loss = 0.0` in `risk.py` and debug `main.py` in VS Code.

## Limitations

This is a simplified learning model, not a regulatory implementation:

- RWA is calculated as `EAD x fixed risk weight`.
- Each simulation has one default event per aggregated exposure.
- The default model assumes independent defaults.
- The 99% quantile is a simulated loss, not regulatory capital.
