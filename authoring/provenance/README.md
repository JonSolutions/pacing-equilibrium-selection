# Provenance

The task inputs are deterministic synthetic auction markets. They do not reproduce proprietary platform data.

The scientific model is based on multiplicative pacing equilibria for repeated auction markets with budget-constrained buyers. The core definition used by the task is the second-price pacing equilibrium: paced bids, fractional allocation only among highest paced bidders, second-price payments, budget feasibility, and no unnecessary pacing.

Primary references:

1. Vincent Conitzer, Christian Kroer, Eric Sodomka, Nicolas E. Stier-Moses. "Multiplicative Pacing Equilibria in Auction Markets." Operations Research 70(2), 963-989, 2022. DOI: 10.1287/opre.2021.2167
   https://pubsonline.informs.org/doi/10.1287/opre.2021.2167

2. Xi Chen, Christian Kroer, Rachitesh Kumar. "The Complexity of Pacing for Second-Price Auctions." Mathematics of Operations Research 49(4), 2109-2135, 2024. DOI: 10.1287/moor.2022.0009
   https://pubsonline.informs.org/doi/10.1287/moor.2022.0009

3. Yonglei Yan, Zihe Wang, Zhengyang Liu. "Pacing Equilibria in Second-Price Auctions with Few Buyers." AAAI 2026.
   https://ojs.aaai.org/index.php/AAAI/article/view/38782

The first paper gives an equilibrium mixed-integer formulation and studies equilibrium-selection objectives. The second establishes computational hardness for second-price pacing equilibrium. The third studies exact computation with a constant number of buyers using cell decomposition.
