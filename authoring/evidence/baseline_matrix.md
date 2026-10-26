# Baseline matrix

The shipped starter preserves the CLI and output shape but does not solve the equilibrium-selection problem. It fails the scientific verifier on every sealed case.

The principal negative control is the simple unpaced equilibrium attempt highlighted during review. It fixes every pacing multiplier to `alpha = 1`, computes the exact second price of each good, and uses a linear program only to split goods tied at the highest bid while respecting buyer budgets. If no such split exists, the null is infeasible for that scenario. If it exists, its revenue and paced welfare are fixed, so each of the six objective rows can be checked directly against the sealed optimum.

Measured against the final sealed set, this null clears 9 of 90 objective rows and no complete hidden case:

| Case | Scenario | alpha=1 feasible | Objective rows cleared |
| --- | --- | ---: | ---: |
| 0 | base | no | 0/6 |
| 0 | budget-shift-a | no | 0/6 |
| 0 | budget-shift-b | yes | 3/6 |
| 1 | base | no | 0/6 |
| 1 | budget-shift-a | no | 0/6 |
| 1 | budget-shift-b | no | 0/6 |
| 2 | base | no | 0/6 |
| 2 | budget-shift-a | no | 0/6 |
| 2 | budget-shift-b | yes | 3/6 |
| 3 | base | no | 0/6 |
| 3 | budget-shift-a | no | 0/6 |
| 3 | budget-shift-b | no | 0/6 |
| 4 | base | no | 0/6 |
| 4 | budget-shift-a | no | 0/6 |
| 4 | budget-shift-b | yes | 3/6 |

On the three feasible rows, the null clears weights `[1,0]`, `[0,1]`, and `[-1,2]`; it misses `[-1,0]`, `[-2,1]`, and `[-3,2]`. The signed directions therefore distinguish equilibrium selection even when the unpaced equilibrium itself is feasible.

The five hidden valuation matrices are not a family of one-entry perturbations. Relative to case 0, the number of changed valuation entries and total absolute change are:

| Case | Changed entries out of 40 | L1 change from case 0 |
| --- | ---: | ---: |
| 0 | 0 | 0 |
| 1 | 14 | 23 |
| 2 | 19 | 33 |
| 3 | 16 | 29 |
| 4 | 12 | 19 |

Reference runtimes for the final five complete cases were measured at approximately 33.5 s, 25.4 s, 16.4 s, 20.3 s, and 18.6 s in the authoring environment, all below the disclosed 90-second per-case replay limit.

The verifier accepts any valid optimal equilibrium. It does not compare complete candidate JSON to a canonical witness and does not require repeated runs to emit identical co-optimal allocations.
