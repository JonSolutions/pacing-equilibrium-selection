Implement `/app/pacing/engine.py` for the second-price pacing-equilibrium selection problem defined in `/app/SPEC.md`.

Keep the command line `python3 /app/pacing/engine.py INPUT.json OUTPUT.json`. The public input and one exact reference output are `/app/data/example.json` and `/app/data/example_expected.json`.

Only `/app/pacing/engine.py` is collected for replay. Hidden cases have 4 buyers, 10 goods, 3 budget scenarios, and 6 objective weights. Each hidden replay has a 90-second wall-clock limit. Replay is offline and provides Python 3.12, `numpy==2.3.5`, and `scipy==1.17.0`.

You have 14400 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.
