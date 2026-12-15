# Step 3 — NSGA-II: Step 2 + elitism + crowding distance

## Goal
**Where Step 2 left you.** You took your HW02 EA and changed only the fitness: each individual got its **Pareto rank** in the population (1 = not dominated by anyone). The EA did move towards the true front, but your count plot showed two problems:
- **It forgets.** The count went up to 10 of the 15 true-front points, then fell back to 5 a few generations later. Generational replacement throws away **all** parents, including the rank-1 ones, so a point found at generation t can be gone at t + 3.
- **It doesn't spread.** All rank-1 individuals are equally good for the tournament, so nothing pushes the population to cover the **whole** front. You get gaps, and several individuals stacked on the same point.

**What Step 3 does.** NSGA-II (Deb et al. 2002) is exactly Step 2 plus one fix for each problem:
1. **Elitism**: parents and children compete together for survival ($R_t = P_t \cup Q_t$, keep the best fronts), so a good point can only be replaced by something at least as good.
2. **Crowding distance**: inside a front, prefer **isolated** points, both when choosing survivors and in the tournament, so the population spreads along the front.

Same 10-item instance (seed 42), same 15-point true front, same settings as Step 2: you can put both count curves on one plot and compare.

## What the results should teach you
Read this before coding: each point is something to **check** on your plots.
- **Elitism stops the forgetting.** A true-front point is never dominated by anything, so it is always in front 1 of $R_t$. It can only be lost when front 1 of $R_t$ has **more than `POP_SIZE`** individuals (then crowding decides who stays). → Your Step 3 count curve should (almost) never go down. If it does, print the size of front 1 of $R_t$ at that generation: it must be > `POP_SIZE`, otherwise your survivor selection has a bug.
- **Crowding spreads the population.** In the final population, the rank-1 points should cover the front much more evenly than in Step 2, with fewer stacked individuals.
- **The extremes are always kept.** The boundary points of a front get crowding distance ∞, so once the EA finds the empty knapsack and the maximum-value knapsack, it never loses them. Check that both are in the final population.
- **Duplicates are NSGA-II's weak spot.** Copies of the same point are equally good and all sit in front 1. Watch how many of your 50 individuals are copies: they take places that could hold different points.
- **Article link (II.B, Fig. 1).** This is the "NSGA-II selection procedure" of the article's Fig. 1, and NSGA-II is the optimiser **inside** every algorithm the article compares (NSGA-II, CC-NSGA-II, F-NSGA-II). Steps 6–7 will run this code on subpopulations.

## Theory (what you need)
- **(μ + λ) survivor selection** (book §5.3.2, §12.3.2): with μ = λ = N (`POP_SIZE`):
  1. $P_t$ = parents (N individuals), $Q_t$ = their children (N individuals). Merge: $R_t = P_t \cup Q_t$ (2N individuals).
  2. Sort $R_t$ into fronts $F_1, F_2, \dots$ (your `fitness` function: rank r = front $F_r$).
  3. Fill $P_{t+1}$ with **whole fronts** in order ($F_1$, then $F_2$, …) as long as the whole front fits.
  4. The first front that does **not** fit entirely: compute its crowding distances and take its points with the **largest** distance until $P_{t+1}$ has N individuals.
- **Crowding distance** of a point inside **one front** (m objectives):
  - For each objective $j$: sort the front's points by $f_j$. The two boundary points (smallest and largest $f_j$) get $d = \infty$. Every other point $i$ adds
    $$\frac{f_j(\text{next}) - f_j(\text{previous})}{f_j^{\max} - f_j^{\min}}$$
    where *next* / *previous* are its neighbours in that sorted order, and $f_j^{\max}$, $f_j^{\min}$ are the largest and smallest $f_j$ in the front.
  - $d_i$ = the sum over all objectives. **Large d = isolated point** (good for diversity). Dividing by $f_j^{\max} - f_j^{\min}$ puts all objectives on the same scale (value ~ hundreds, weight ~ units).
  - The book describes it as "the average side length of the cuboid defined by its nearest neighbours": same idea, the box around a point between its neighbours.
- **Worked example** (front of 4 points, minimisation): A = (0, 10), B = (2, 6), C = (3, 5), D = (10, 0).
  - $f_1$ sorted: A 0, B 2, C 3, D 10 (range 10) → A, D = ∞; B gets (3 − 0)/10 = 0.3; C gets (10 − 2)/10 = 0.8.
  - $f_2$ sorted: D 0, C 5, B 6, A 10 (range 10) → B gets (10 − 5)/10 = 0.5; C gets (6 − 0)/10 = 0.6.
  - Result: A = ∞, B = 0.8, C = 1.4, D = ∞. C is more isolated than B (B and C are close, but C is far from D).
- **Crowded tournament** (parent selection): draw 2 candidates; the **lower rank** wins; if the ranks are equal, the **larger crowding distance** wins.
- **Which rank and crowding does the tournament use?** The ones computed in $R_t$ during survivor selection: keep them for the survivors, no need to recompute. For the initial population $P_0$, compute ranks and crowding on $P_0$ itself.

## Tasks
1. **Setup.** New file `step3.py` in this folder. Copy from Step 2: the instance (10 items, seed 42), `generate_all_pop`, `decode`, `evaluate_pop`, `pareto_front`, `fitness`, `recombination`, `mutation`, `pareto_front_count`, the true front, and your `run_ea` (rename it `run_naive_ea`: you need it for the comparison plot).
2. **`crowding_distance(points)`** → one distance per point, for points that all belong to **the same front**.
3. **`crowding_all(points, ranks)`** → one distance per point, computing `crowding_distance` **front by front** (rank 1 points together, rank 2 points together, …).
4. **`survivor_selection(objective_vectors, ranks, crowding)`** → the indices of the N survivors among the 2N individuals of $R_t$, following steps 3–4 of the theory.
5. **`parents_selection`**: change your Step 2 tournament to the crowded tournament (rank first, then crowding). It now needs the crowding distances as an extra argument.
6. **`run_nsga2()`**: same structure as `run_ea`, with the new loop:
   parents → children (`recombination` + `mutation`) → $R_t$ = parents + children → `evaluate_pop` → `fitness` → `crowding_all` → `survivor_selection` → $P_{t+1}$, and keep the survivors' ranks and crowding for the next tournament.
   Return the same history as Step 2 (the rank-1 points of each generation), so `pareto_front_count` works unchanged.
7. **Plots.**
   - (a) Your Step 2 comparison plot (3 panels: generations 1, 10, 50) for NSGA-II.
   - (b) The count against the generation for **both** `run_naive_ea` and `run_nsga2` on the same axes, with the horizontal line at the true front size (15).

Settings: same as Step 2 (`POP_SIZE = 50`, one-point crossover 0.7, bit-flip 1/n, tournament of 2, 50 generations).

## Checks
- `crowding_distance([(0, 10), (2, 6), (3, 5), (10, 0)])` → `[inf, 0.8, 1.4, inf]` (the worked example).
- `crowding_distance([(1, 5), (2, 2), (5, 1)])` → `[inf, 2.0, inf]`.
- `crowding_distance([(1, 5), (5, 1)])` → `[inf, inf]` (with 2 points, both are boundaries).
- Survivor selection on the points `[(1, 5), (2, 2), (5, 1), (3, 3), (4, 4), (6, 6)]` (ranks `[1, 1, 1, 2, 3, 4]`):
  - N = 4 → indices 0, 1, 2, 3 (front 1 fits, then front 2 fits exactly);
  - N = 2 → indices 0 and 2 (front 1 doesn't fit: the two boundary points, crowding ∞, win over (2, 2)).
- The population has exactly `POP_SIZE` individuals at every generation.
- The Step 3 count curve never goes down, except at generations where front 1 of $R_t$ has more than `POP_SIZE` individuals.

## Assumptions (add them to the project table)
- **Division by zero in the crowding distance**: if all points of a front have the same $f_j$ ($f_j^{\max} = f_j^{\min}$), that objective adds nothing (the article and the book don't say).
- **Ties in the crowded tournament** (same rank and same crowding): the first candidate wins.
- **Duplicates** (identical objective vectors) are treated as separate individuals, as in the original NSGA-II.

## Report
Run of `step3.py` (seed 42; the naive EA runs first, then NSGA-II with the same `rng`, so they start from different initial populations).
- Step 2 vs Step 3: naive EA max count **10/15** (generation 41), **7/15** at the last generation; NSGA-II max **15/15**, **15/15** at the last generation. The NSGA-II count never goes down.
- First generation where Step 3 finds all 15 points: **generation 9**, and it keeps them until the end.
- Number of distinct points in the final NSGA-II population: **15 distinct points out of 50 individuals**, all of rank 1: the whole true front, plus 35 duplicates.
- Plots (a) and (b): shown by `step3.py`. Extra plots in `plots.py`: duplicates, size of front 1 of $R_t$ (above `POP_SIZE` from about generation 6), 5 seeds (same initial population for both algorithms), survivor selection on the course example.
