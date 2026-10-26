# Verification notes

The runtime verifier validates every submitted equilibrium witness before consulting the sealed optimum. Candidate-reported revenue, paced welfare, and objective values are recomputed from submitted multipliers, prices, and allocation.

There is deliberately no deterministic-output test. Multiple distinct pacing equilibria may attain the same optimal scalar, and the public contract allows any such witness.

The independent authoring oracle uses ordered winner/runner-up auction-state binaries plus independent tie-support binaries. The reference instead uses top, excluded-top, and second-price-witness blocks. Neither implementation imports the other.

Tolerance calibration used solver residuals from sealed calibration runs. On case_0 the largest reference second-price residual was about 1.0e-6, budget overshoot below 1.0e-10, positive-allocation support error below 1.0e-11, and scalar recomputation error below 6e-12. The 2e-6 feasibility/price tolerance and 3e-6 scalar tolerance clear those residuals while remaining small relative to unit-valued input scales. Representative max-revenue, min-revenue, max-welfare, and mixed-objective case_0 solves from the pair-state oracle matched the reference to floating-point precision. Hidden objective magnitudes are below 500 and both authoring solvers request a 1e-10 MIP relative gap, so the 1e-4 optimum tolerance is several orders above solver termination noise while remaining below 1e-6 relative error at the objective scale.
