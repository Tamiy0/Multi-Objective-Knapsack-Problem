# Step 1 — True Pareto front of a tiny bi-objective knapsack (brute force)

## Goal
Take a knapsack with only **10 items**, evaluate **all 2¹⁰ = 1024** possible subsets, and find the **true Pareto front** for two objectives:
- **maximise** total value,
- **minimise** total weight,

subject to: total weight ≤ capacity.

With 10 items you can check everything. With the article's 1000 items there are 2¹⁰⁰⁰ subsets, which is why the article needs an MOEA. This front is the reference you'll compare NSGA-II against in step 3.

## Theory (what you need)
- **Objective vector** of a solution x: f(x) = (f₁(x), f₂(x)).
- **Turn everything into minimisation** (the article does this too: that's why its Fig. 2 has negative axes):
  f₁(x) = −value(x), f₂(x) = weight(x). Maximising the value is the same as minimising −value.
- **Dominance** (minimisation): a dominates b if fᵢ(a) ≤ fᵢ(b) for every i, **and** fⱼ(a) < fⱼ(b) for at least one j.
- **Pareto front**: the objective vectors of the feasible solutions that **no other feasible solution dominates**.
- **Feasible**: total weight ≤ capacity. Infeasible subsets are discarded before looking for the front.

## Tasks
1. **Instance.** 10 items, values ∈ [0.1, 100], weights ∈ [0.1, 5], capacity = total weight / 2 (same ranges as HW02 and the article). Generate it once and keep it fixed, as in HW02.
2. **Enumerate** all 1024 binary vectors of length 10.
   Hint: the integers 0 to 1023 written in binary are exactly all the bit strings of length 10.
3. **`evaluate(x)`** → returns (value, weight) of the subset x.
4. **`dominates(a, b)`** → True if objective vector `a` dominates `b` (minimisation, any number of objectives).
5. **`pareto_front(points)`** → returns the non-dominated points of a list. A double loop is fine (1024² ≈ 1 million comparisons).
6. **Plot**: x-axis = weight, y-axis = value. All feasible solutions in grey, Pareto front in red, vertical dotted line at the capacity.

## Checks
- `dominates((-10, 2), (-8, 3))` → True (more value **and** less weight)
- `dominates((-10, 3), (-8, 2))` → False, and the reverse is also False (a trade-off: neither wins)
- `dominates((-10, 2), (-10, 2))` → False (equal is not dominating)
- The **empty knapsack** (value 0, weight 0) must be on the front.
- The **feasible subset with the highest value** must be on the front.

## Report (fill in)
- Number of feasible solutions: …
- Number of solutions on the Pareto front: …
- The plot.
