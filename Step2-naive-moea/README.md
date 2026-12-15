# Step 2 — Naive MOEA: the HW02 EA with fitness = Pareto rank

## Goal
Make your HW02 knapsack EA **multi-objective** by changing only one thing: the fitness. Instead of "total value", each individual gets its **Pareto rank** in the population. Run it on the **same 10-item instance as Step 1** (seed 42) and compare what it finds with the true front you computed by brute force.

This is the first half of NSGA-II (the "non-dominated sorting" part). Step 3 adds the two missing pieces, and this step shows you why they are needed.

## Theory (what you need)
- **Non-dominated sorting** of a population (minimisation, as in Step 1):
  1. Front 1 = the points that no other point of the population dominates.
  2. Remove front 1. Front 2 = the non-dominated points among what is left.
  3. Repeat until every point has a front.
- **Pareto rank** of a point = the number of its front (1 = best). Lower rank = better.
- The rank is **one number per individual**, so any single-objective selection operator works on it unchanged. Tournament: the individual with the **lower** rank wins (equal ranks → either one).
- **Article link (II.B, Fig. 1):** NSGA-II sorts its population "into different non-domination sets": these sets are exactly your fronts 1, 2, 3, …
- **Constraint handling:** an EA creates infeasible children (too heavy). Step 1 just threw them away; an EA can't, because every individual needs objective values. Use your **HW02 decoder** (read bits left to right, take an item only if it still fits): every genotype then has a feasible phenotype, and `evaluate` returns the objectives of that phenotype.

## Tasks
1. **Setup.** New file `step2.py` in this folder. Copy from Step 1: `generate_instance`, `generate_all_pop`, `dominates`, `pareto_front`. Same instance: 10 items, seed 42.
2. **`evaluate(ind)`** → `(-value, weight)` of the **decoded** phenotype (HW02 decoder).
3. **True front.** Apply `evaluate` to all 1024 bit strings, then `pareto_front` → the true front (the decoder makes every point feasible, so no filtering is needed). It must have the same points as in Step 1.
4. **`pareto_ranks(points)`** → a list with the rank of each point, in the same order as `points`.
5. **EA.** Copy the HW02 EA and change only:
   - fitness = Pareto rank, computed on the **whole population** once per generation (a rank only makes sense relative to the others);
   - tournament of 2: the **lower** rank wins;
   - termination: fixed `GENERATIONS = 50` (HW02 stopped when the best fitness stagnated, but there is no single "best" any more).
   Other settings as in HW02: `POP_SIZE = 50`, one-point crossover 0.7, bit-flip 1/n, generational replacement.
6. **Tracking.** At each generation, count how many points of the true front appear among the rank-1 points of the population.
   Hint: turn each objective vector into a tuple and put them in a `set`. A set keeps each value only once, and `set_a & set_b` gives the elements in both.
7. **Plots.**
   - (a) Final population: all individuals in grey, rank-1 in red, true front as black hollow circles (`facecolors="none", edgecolors="black"`). Axes as in Step 1: x = weight, y = value.
   - (b) The count from task 6 against the generation, with a horizontal line at the size of the true front.
8. Run with `POP_SIZE = 50`, then `POP_SIZE = 20`.

## Checks
- `pareto_ranks([(1, 5), (2, 2), (5, 1), (3, 3), (4, 4), (6, 6), (6, 2)])` → `[1, 1, 1, 2, 3, 4, 2]`
- On the initial population: the rank-1 points are exactly the points returned by `pareto_front`.
- Every evaluated individual has weight ≤ capacity.
- The true front has the same number of points as in Step 1.

## What the results should teach you
- **Rank = fitness works.** Only the fitness changed, yet the EA moves towards the front: the rest of the EA (crossover, mutation, selection) doesn't care how many objectives there are.
- **Without elitism, the EA forgets.** Plot (b) goes up **and down**: a true-front point found at generation 20 can be gone at generation 40, because generational replacement throws away all parents, including the rank-1 ones. → NSGA-II fix (Step 3): merge parents and offspring, $R_t = P_t \cup Q_t$, and keep the best ranks (article Fig. 1).
- **Rank alone doesn't spread the population.** All rank-1 points are equally good for selection, so nothing pushes the population to cover the whole front: look in plot (a) for gaps and for several individuals stacked on the same point. → NSGA-II fix (Step 3): **crowding distance** (prefer isolated points).
- **Population size vs front size.** With `POP_SIZE = 20` and a 15-point front, the population can barely hold the front. This is why the article uses a population of 500 for 1000 items.

## Report (fill in)
- True front size: …
- Max count reached in plot (b), and the count at the last generation (POP_SIZE = 50): …
- Same with POP_SIZE = 20: …
- Plots (a) and (b).
