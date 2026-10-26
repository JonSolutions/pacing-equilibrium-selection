# Validation status

Verified in the authoring environment:

- `task.toml` parses as schema 1.4.
- The reference solves the public example and all five final sealed markets under the disclosed replay contract. Direct measured runtimes were about 33.5 s, 25.4 s, 16.4 s, 20.3 s, and 18.6 s for cases 0 through 4.
- Runtime verification reconstructs each submitted equilibrium witness rather than trusting reported statistics.
- The deterministic-output assertion is absent because the contract permits any co-optimal equilibrium.
- The authoring oracle is a distinct ordered winner/runner-up disjunctive model and does not import the reference solver.
- The final hidden matrices differ in 12 to 19 entries from the base matrix rather than being single-entry perturbations.
- The `alpha = 1` LP-split null clears only 9 of 90 final objective rows and 0 of 5 complete hidden cases.
- The public reference output is regenerated from `environment/app/data/example.json`; its scalar objectives agree with the independent pair-state oracle to about `2.3e-12` on the public scenarios.
- Python sources compile and shell scripts pass syntax checks.

The replay contract allows 90 seconds per hidden case and states this limit to the agent.
