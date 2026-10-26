# Pacing equilibrium selection

## Difficulty

This task uses the second-price multiplicative pacing-equilibrium model studied in online-advertising and market-design research. Buyers scale all bids by one pacing multiplier, auctions clear at second prices, budgets must be respected, and a buyer with slack budget cannot remain unnecessarily paced. The model can admit multiple equilibria, so the task asks for equilibrium selection under several revenue and paced-welfare objectives rather than a single feasibility witness.

Each hidden market requires six objective directions under three budget scenarios. The directions include maximum revenue, minimum revenue, maximum paced welfare, and mixed scalarizations. Every returned witness must satisfy auction ordering, second-price pricing, fractional market clearing, budget feasibility, and no-unnecessary-pacing complementarity, while attaining the sealed global objective value.

The hidden workload is disclosed in `/app/SPEC.md`: four buyers, ten goods, three budget scenarios, six objective weights, and a 90-second limit per candidate invocation. The difficulty comes from equilibrium-constrained optimization over a nonconvex union of auction active sets, not from an undisclosed timeout or hidden schema.

The sealed set was explicitly calibrated against the simple unpaced null used in review: `alpha = 1` for every buyer, second-price clearing, and an LP that may split tied top-bid goods to satisfy budgets. That null attains the sealed optimum on only 9 of 90 objective rows. It reaches three rows only in `budget-shift-b` for cases 0, 2, and 4, and reaches 0 of 6 rows in each of the other twelve case/scenario combinations. Because a hidden case requires all 18 scenario/objective rows, the null passes 0 of 5 hidden cases. The five valuation matrices are also materially distinct rather than single-entry perturbations: relative to case 0, cases 1 through 4 change 14, 19, 16, and 12 of the 40 valuation entries, with L1 changes 23, 33, 29, and 19. Exact negative-control details are recorded in `authoring/evidence/baseline_matrix.md`.

This is operations-research and market-design work associated with budget management and equilibrium computation in auction markets. The scientific basis and authoring cross-checks are documented under `authoring/provenance/` and `authoring/evidence/`.

## Reference solution

The reference solves a mixed-integer formulation of the second-price pacing-equilibrium conditions. It represents pacing multipliers, highest paced bids, second prices, bidder-good payments, highest-bid support, second-price witnesses, and budget-tightness complementarity. The requested revenue/welfare scalarization is linear in the price and highest-bid variables, so each scenario/objective pair is optimized directly. The reference does not hardcode sealed inputs or objective values.

## Verification

The verifier runs in a separate image with no network access. Candidate code runs as uid/gid 10001 with `no_new_privs`; `/tests` and `/logs/verifier` are root-only. Candidate process groups and residual uid-10001 processes are terminated after each replay.

For every submitted objective row, the verifier reconstructs paced bids from `alpha`, derives the highest paced bid and second price, checks fractional market clearing and highest-bid support, recomputes buyer spend, checks budgets and no-unnecessary-pacing, and recomputes revenue, paced welfare, and the requested scalar objective. Only that recomputed objective is compared with the sealed optimum. The verifier accepts any equilibrium witness attaining the optimum and does not impose run-to-run determinism or a canonical tie-breaking witness.

Sealed objective values are authored with `authoring/provenance/independent_oracle.py`. That oracle is structurally different from the reference: instead of the reference's top/excluded-top/second binary blocks, it selects one ordered winner/runner-up auction state for each good and separately models which bidders may receive payment by tying the selected high bid. It therefore gives an independent disjunctive formulation and does not import or execute the reference solver.

The numerical tolerances are calibrated against solver residuals rather than chosen as grading cliffs. On sealed case 0, the reference's largest second-price consistency residual was about `1.0e-6`, budget overshoot was below `1.0e-10`, allocation-support error was below `1.0e-11`, and reported-scalar recomputation error was below `6e-12`. The verifier therefore uses `2e-6` for equilibrium and price consistency and `3e-6` for reported scalars. For global optimality, representative max-revenue, min-revenue, max-welfare, and mixed-objective solves from the independent pair-state oracle agreed with the reference to floating-point precision. Hidden objective magnitudes are below 500 and both authoring solvers request a `1e-10` MIP relative gap, so a `1e-4` absolute optimum tolerance is several orders above solver termination noise while remaining below `1e-6` relative error at the task's objective scale.
