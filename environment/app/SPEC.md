# Second-price pacing equilibrium selection

`/app/pacing/engine.py` must solve a family of equilibrium-selection problems for a finite second-price pacing market.

Run it as:

```text
python3 /app/pacing/engine.py INPUT.json OUTPUT.json
```

The model follows multiplicative pacing equilibria for repeated second-price auctions. Every good has unit supply and is divisible. Buyer `i` has a budget `B_i`, value `v[i][j]` for good `j`, and one pacing multiplier `alpha_i` in `[0,1]` that scales all of that buyer's bids.

For one scenario, an exact second-price pacing equilibrium consists of pacing multipliers `alpha`, an allocation `x`, and prices `p` satisfying all conditions below.

## Paced bids and market clearing

The paced bid of buyer `i` on good `j` is

```text
bid[i][j] = alpha[i] * values[i][j]
```

For every good, allocations are nonnegative and sum to one:

```text
x[i][j] >= 0
sum_i x[i][j] = 1
```

A buyer can receive positive allocation only if its paced bid is highest on that good.

## Second-price rule

For each good `j`, let `H_j = max_i bid[i][j]`.

If at least two buyers attain `H_j`, then

```text
p[j] = H_j
```

If exactly one buyer attains `H_j`, then `p[j]` is the second-highest paced bid on that good.

All verifier inputs have at least two buyers with positive value on every good.

## Budgets and no unnecessary pacing

Buyer `i` spends

```text
spend[i] = sum_j x[i][j] * p[j]
```

An equilibrium must satisfy

```text
spend[i] <= budget[i]
```

and the no-unnecessary-pacing condition

```text
spend[i] < budget[i]  =>  alpha[i] = 1
```

A buyer that spends its full budget is allowed to have `alpha[i] = 1`.

## Paced welfare

For an equilibrium define

```text
revenue = sum_j p[j]
paced_welfare = sum_j H_j
```

Because every good is fully allocated only to highest paced bidders, `paced_welfare` is also

```text
sum_i sum_j x[i][j] * alpha[i] * values[i][j]
```

up to numerical roundoff.

## Equilibrium selection problems

The input contains one valuation matrix shared by every scenario, several budget scenarios, and a list of integer objective weights.

For each scenario and each weight pair `[wr, ww]`, return an exact pacing equilibrium that maximizes

```text
wr * revenue + ww * paced_welfare
```

among all exact second-price pacing equilibria for that scenario.

Weights can contain a negative `wr`. In particular `[-1, 0]` asks for a minimum-revenue equilibrium. The verifier does not require a specific equilibrium when several equilibria attain the same optimum. It checks the submitted equilibrium itself and the optimal objective value.

## Input

Top-level fields are:

- `buyers`: canonical buyer ids.
- `goods`: canonical good ids.
- `values`: rectangular `len(buyers) x len(goods)` matrix of positive integer values.
- `scenarios`: budget scenarios in output order. Each has `id` and `budgets`, a positive integer vector in buyer order.
- `objective_weights`: integer `[wr, ww]` pairs in output order.

The public example is `/app/data/example.json`.

## Output

Write one JSON object with exactly one top-level field:

```text
results
```

`results` has one row per input scenario in the same order. Each row has exactly:

```text
scenario_id
objectives
```

`scenario_id` must equal the input scenario id. `objectives` has one row per input objective weight in the same order.

Every objective row has exactly:

```text
weight
objective_value
revenue
paced_welfare
alpha
prices
allocation
```

Requirements:

- `weight` is the exact input `[wr, ww]` pair.
- `alpha` has one finite number per buyer.
- `prices` has one finite number per good.
- `allocation` is a buyer-by-good matrix of finite numbers.
- `revenue`, `paced_welfare`, and `objective_value` are finite numbers.
- The submitted numerical fields must describe one equilibrium satisfying the model above.
- `revenue`, `paced_welfare`, and `objective_value` must agree with values recomputed from the submitted `alpha`, `prices`, and `allocation`.

## Numerical acceptance

The runtime verifier uses these absolute tolerances:

```text
equilibrium feasibility: 2e-6
price / highest-bid consistency: 2e-6
reported scalar consistency: 3e-6
optimal objective value: 1e-4
```

Values smaller than the feasibility tolerance are treated as zero when checking support. Paced bids within `2e-6` of the highest paced bid are treated as tied by the verifier.

The hidden cases are deterministic synthetic markets. Every hidden case has 4 buyers, 10 goods, 3 budget scenarios, and 6 objective weights. The reference solution has substantial runtime headroom. Each hidden replay of `engine.py` has a 90-second wall-clock limit.

Only `/app/pacing/engine.py` is collected. Replay is offline. The replay image provides Python 3.12, `numpy==2.3.5`, and `scipy==1.17.0`.
