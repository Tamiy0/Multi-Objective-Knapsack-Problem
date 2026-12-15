# Step 5 — The article's problems: 4 knapsacks, 1000 items, 3–5 objectives

## Goal
**Where Step 4 left you.** You can now score a front without knowing the true one. On the 10-item instance, the NSGA-II HV reached HV(true front) = 4171.11 at generation 9 and stayed there, while the naive EA ended at 3710.99. Spread turned out blind to the interior: naive generation 19 had S = S(true front) but HV 309 lower. Monte Carlo HV was within 0.2 standard errors of the exact value, but its noise was larger than the real differences between late generations.

**The problem.** Everything so far ran on a **toy**: 10 items, 2 objectives, 1 constraint, and functions that read global variables (`VALUES`, `WEIGHTS`, `CAPACITY`, `N_ITEMS`, `POP_SIZE`, `rng`). The article uses **4 problems with 1000 items**, 3 or 5 objectives and 2 to 5 constraints. Your code can't run any of them without changes, and Steps 6–8 will need to run several algorithms on the **same** instances.

**What Step 5 does.**
1. Builds the article's 4 problems (Sec. V.B): multi-knapsack with 3 and 5 objectives, balanced knapsack with 3 and 5 objectives.
2. Moves your code into a small reusable library (`Multi-Objective Knapsack Problem/lib/`) with **no global variables**: each function gets the problem, the settings and the random generator as arguments.
3. Settles what the article leaves open: constraint handling, the meaning of "mutation rate 0.2", the normalisation and reference point for HV.
4. Runs NSGA-II with the article's settings on the 4 problems. This gives **your NSGA-II row of Tables I–III**, the baseline that CC-NSGA-II and F-NSGA-II (Steps 6–7) are compared against.

## What the results should teach you
Read this before coding: each point is something to **check** on your output.
- **Constraints are correlated.** A random bit string violates one capacity half of the time (load ≈ total / 2 = capacity). With several constraints you might expect $1 - 0.5^C$ infeasible (88 % for 3 constraints), but all loads grow with the **number** of selected items, so they are strongly correlated (≈ 0.77). Expected: ≈ 61 % infeasible (balanced, 2 constraints), ≈ 67 % (multi-3), ≈ 73 % (multi-5). After decoding: 0 %.
- **The repair is biased towards the left.** The decoder reads bits left to right, so item 0 is always kept if its bit is 1, while the last items are kept only if room is left. Zitzler & Thiele's repair (by profit/weight ratio) has no such bias. Material for the "differences" part.
- **More objectives → more non-dominated points.** In 5 objectives, almost every solution is best at something, so front 1 of $R_t$ goes above `POP_SIZE` early and survivor selection works almost only through crowding. This is why NSGA-II weakens on many-objective problems. A front size close to `pop_size` is a warning sign (ranking no longer selects), not a sign of quality: read it together with HV.
- **Balanced fronts are large, multi-knapsack fronts are small.** In the balanced knapsack, value fights weight and volume over the whole range, from the empty knapsack to a full one. In the multi-knapsack, all objectives want **more** items: they only disagree on **which** items fill the capacity. Check it on the spread and on the per-objective ranges of the final fronts.
- **1000 items is large-scale.** Look whether the HV curve is still rising at generation 100. If it is, NSGA-II has not converged in the article's budget, and that is exactly the motivation for splitting the variables into subpopulations (CC and F, Steps 6–7).
- **"Mutation rate 0.2" per bit is random search.** 200 flipped bits out of 1000 per child destroys what crossover and selection built. Elitism still keeps the best points, so the HV of that reading can rise, but it should rise much more slowly than with the DEAP reading. (The reading itself is chosen from the text, see Theory, not from these results.)
- **Constraint handling matters most on the multi-knapsack.** The good solutions all sit at the capacity limit, so about half of their children are infeasible. The death penalty throws them away, the decoder turns them into feasible neighbours. Expected: lower HV with the death penalty.
- **Absolute values can't be compared with the article.** The article's HV (12–39) and spread (4–38) use unknown scales, and not the same one for both (one scaling factor can't explain both tables). Table III can't be compared either: NSGA-II reaches 519 non-dominated points with a population of 500, so it doesn't count the final population. In Step 8 you will compare **rankings** of algorithms, not raw numbers.

## Theory (what you need)

### The four problems
All with $D = 1000$ items and a bit string $x \in \{0, 1\}^D$. The data is drawn uniformly at random (rounded to 2 decimals, as in your Step 3–4 instance): values and profits in $[0.1, 100]$, weights in $[0.1, 5]$, volumes in $[0.1, 10]$. **Every capacity = half the total of its row** (Zitzler & Thiele).

| Problem | Data | Objectives (article's form) | Constraints |
|---|---|---|---|
| multi-3, multi-5 | profits $a_{ij}$ and weights $b_{ij}$, $M \times D$ each ($M$ = 3 or 5) | $\max \sum_j a_{ij} x_j$, for each knapsack $i = 1..M$ | $\sum_j b_{ij} x_j \le c_i$, for each $i$ ($C = M$) |
| balanced-3 | values $a_j$, weights $b_j$, volumes $v_j$ ($D$ each) | $\max \sum_j a_j x_j$, $\min \sum_j b_j x_j$, $\min \sum_j v_j x_j$ | $\sum_j b_j x_j \le c_w$, $\sum_j v_j x_j \le c_v$ ($C = 2$) |
| balanced-5 | same | the 3 above + $\min \text{bal}(b \circ x)$ + $\min \text{bal}(v \circ x)$ | same |

($b \circ x$ = the vector $(b_1 x_1, \dots, b_D x_D)$; bal is defined below.)

**Multi-knapsack** (Zitzler & Thiele): one bit string, $M$ knapsacks. $x_j = 1$ puts item $j$ in **all** knapsacks at once, and each knapsack sees the item with its own profit and weight:

```
x            = 1  0  1  1  0  …        one choice of items (the individual)
knapsack 1:  a_1j, b_1j  →  profit_1 = Σ a_1j x_j,  load_1 = Σ b_1j x_j ≤ c_1
knapsack 2:  a_2j, b_2j  →  profit_2,               load_2 ≤ c_2
knapsack 3:  a_3j, b_3j  →  profit_3,               load_3 ≤ c_3
```

The tables $a$, $b$, $c$ are **problem data** (the same for every individual); the individual is only $x$.

**In code, everything is minimised:** multi: $f_i = -\text{profit}_i$; balanced: $(-\text{value}, \text{weight}, \text{volume}\,[, \text{bal}_w, \text{bal}_v])$.

### Constraint handling
The article doesn't say how infeasible bit strings are handled. Three common options:

| Method | What it does | Used by |
|---|---|---|
| **Decoder** (yours, Steps 2–4) | read the bits left to right; take item $j$ only if it fits in **every** constraint; the genotype is not changed, only the decoded bits are evaluated | — |
| Greedy repair | remove selected items by increasing profit/weight ratio until feasible | Zitzler & Thiele (1999) |
| **Death penalty** | an infeasible string gets the worst possible objective vector, so every feasible solution dominates it | DEAP's knapsack example |

**Decoder with $C$ constraints.** Keep one load per constraint. Item $j$ (with bit 1) is taken if $\text{load}_k + w_{kj} \le c_k$ for **every** $k$; then all loads increase. The output is a **feasible bit string**, not objective values: the balance objective needs to know **which** items are in, not only the totals. So the pipeline becomes genotype → `decode` → feasible bits → `objectives`, for any problem.

**Worked example** ($D = 5$, $C = 2$): $w = \begin{pmatrix} 2 & 3 & 1 & 4 & 1 \\ 1 & 1 & 5 & 1 & 1 \end{pmatrix}$, $c = (6, 4)$, genotype $(1, 1, 1, 1, 1)$:

| item | $w_{\cdot j}$ | loads if taken | fits? | loads after |
|---|---|---|---|---|
| 0 | (2, 1) | (2, 1) | yes | (2, 1) |
| 1 | (3, 1) | (5, 2) | yes | (5, 2) |
| 2 | (1, 5) | (6, 7) | no (7 > 4) | (5, 2) |
| 3 | (4, 1) | (9, 3) | no (9 > 6) | (5, 2) |
| 4 | (1, 1) | (6, 3) | yes | (6, 3) |

→ decoded $(1, 1, 0, 0, 1)$. Item 2 is rejected by the 2nd constraint, item 3 by the 1st, and item 4 still fits after them.

**Death penalty in our setting:** the worst vector is the reference point of the next section in raw units (`problem["worst"]`): every feasible solution weakly dominates it.

### The balance objective
**As printed** (Sec. V.B), with $z_j = b_j x_j$:
$$\text{bal}(z) = \sum_{j, k = 1,\ j \ne k}^{D} \lvert z_j - z_k \rvert$$
The sum runs over **all** $D$ items, and an unselected item has $z_k = 0$. Splitting the pairs (S = selected items, $n_0$ = number of unselected items):
$$\text{bal}(z) = 2\Big[\underbrace{\sum_{\{j, k\} \subset S} \lvert b_j - b_k \rvert}_{\text{differences among selected items}} + \underbrace{n_0 \sum_{j \in S} b_j}_{\text{unselected} \times \text{weight}}\Big]$$
(factor 2: the sum counts $(j, k)$ and $(k, j)$). With ~500 items in (weight ≈ capacity), the second term is about 3× the first ($500 \times 1275$ against $\binom{500}{2} \times 1.63$, where 1.63 = 4.9/3 is the mean $\lvert b_j - b_k \rvert$ for weights uniform on $[0.1, 5]$): the printed objective mostly measures "weight × number of items left out". The reading "differences among selected items only" is also possible: an assumption to list. Use the printed one.

**Computing it fast.** Brute force over all pairs is $D^2 = 10^6$ terms per individual, and a broadcast array of shape (500, 1000, 1000) would need 4 GB. Instead, sort each row: $z_{(1)} \le z_{(2)} \le \dots \le z_{(D)}$. In the pairs $i < j$, $z_{(i)}$ is the **larger** value $i - 1$ times (against $z_{(1)}, \dots, z_{(i-1)}$) and the **smaller** one $D - i$ times, so
$$\sum_{i < j} \big(z_{(j)} - z_{(i)}\big) = \sum_{i=1}^{D} (2i - D - 1)\, z_{(i)}, \qquad \text{bal}(z) = 2 \sum_{i=1}^{D} (2i - D - 1)\, z_{(i)}$$
Cost: one sort per row ($D \log D$) and one sum.
- Example: $z = (0, 1, 3)$, $D = 3$: coefficients $(-2, 0, 2)$ → $2 \times (0 + 0 + 6) = 12$. By hand: $|0-1| + |0-3| + |1-3| = 6$, both orders → 12.
- Example: $b = (2, 5, 1, 4)$, $x = (1, 0, 1, 1)$ → $z = (2, 0, 1, 4)$, sorted $(0, 1, 2, 4)$, coefficients $(-3, -1, 1, 3)$ → $2 \times (0 - 1 + 2 + 12) = 26$. Split: among selected $|2-1| + |2-4| + |1-4| = 6$, plus $n_0 \times 7 = 7$ → $2 \times 13 = 26$.
- Sorting each row: `np.sort(z, axis=1)` sorts every row separately: `[[3, 0, 1], [2, 2, 0]]` → `[[0, 1, 3], [0, 2, 2]]`.

**Upper bound** (needed for the normalisation): $\lvert z_j - z_k \rvert \le z_j + z_k$ (all $z \ge 0$). Summed over the ordered pairs, each $z_j$ appears $2(D-1)$ times, so $\text{bal}(z) \le 2(D-1) \sum_j z_j \le 2(D-1)\,c$ for a feasible solution.

### Normalisation and reference point
- **NSGA-II doesn't need it.** Ranks only compare objectives one by one, and the crowding distance already divides by the front's range. Run the EA on the **raw** objectives.
- **The metrics do.** Raw scales: balance ~$10^6$, value ~$10^4$, weight ~$10^3$. The spread is a **sum** of widths, so raw spread ≈ the balance width only, and changing the units can change which algorithm has the larger spread. (HV rankings don't depend on the scaling: multiplying objective $j$ by $s_j$ multiplies every HV by the same $\prod_j s_j$. But the HV values become readable.)
- **Fixed bounds, from the instance only** (the same for every algorithm and every run; bounds taken from the fronts found would change with the algorithms compared):

| Objective (minimised, raw) | best bound → 0 | worst bound = reference → 1 |
|---|---|---|
| −profit$_i$ / −value | −(sum of all profits of that row) | 0 (empty knapsack) |
| weight | 0 | $c_w$ |
| volume | 0 | $c_v$ |
| bal$_w$ / bal$_v$ | 0 | $2(D-1)\,c_w$ / $2(D-1)\,c_v$ |

  $$f'_j = \frac{f_j - \text{best}_j}{\text{worst}_j - \text{best}_j}$$
  Every feasible solution lands in $[0, 1]^M$, the reference point is $r = (1, \dots, 1)$ for every problem, HV ∈ [0, 1] (the fraction of the box dominated) and spread ∈ [0, M].
- Example (balanced-3): total value 100, $c_w = 10$, $c_v = 20$. A solution with value 60, weight 5, volume 20 → raw $(-60, 5, 20)$ → normalised $(0.4, 0.5, 1.0)$. The empty knapsack → $(1, 0, 0)$: non-dominated (lightest), but on the boundary $f'_1 = r_1$, so it adds 0 to HV (as in Step 4).
- **Rounding.** `nondominated_unique` rounds to 6 decimals. In normalised units, $10^{-6}$ of value is $10^{-6} \times 50\,000 = 0.05$, while two raw values can differ by 0.01: two different solutions would merge. Use **10 decimals**: $10^{-10} \times 50\,000 = 5 \cdot 10^{-6} < 0.01$, and the floating-point errors of a 1000-term sum (~$10^{-13}$ relative) stay below it.

### NSGA-II settings (Sec. V.C)

| Setting | Article | Here |
|---|---|---|
| population | 500 | 500 |
| "algorithm runs" | 100 | 100 generations |
| parent selection | tournament, k = 5 | crowded tournament among **5** candidates (rank, then crowding). Your key `rank + 0.5 / (1 + d)` + `argmin(axis=1)` works for any number of columns |
| crossover | single-point, 0.95 | your `recombination`, rate 0.95 |
| mutation | "bit-flip, mutation rate 0.2" | see below |

**Three readings of "mutation rate 0.2":**

| Reading | P(child is mutated) | P(a bit flips, in a mutated child) | flips per child (average) |
|---|---|---|---|
| R1: per bit | 1 | 0.2 | 200 |
| **R2: DEAP** | **0.2** | **1/D** | **0.2** |
| R3: textbook (your Steps 2–4) | 1 | 1/D | 1 |

**Why R2 (chosen), and why it stays an assumption.**
- *For R2*: in the same sentence, "a crossover rate of 0.95" is a probability **per couple**; reading "a mutation rate of 0.2" as a probability **per individual** gives both rates the same meaning. A grid of 0.10–0.25 (Sec. V.C) is a usual range for a per-individual probability, and 0.2 is the value of DEAP's knapsack example (`MUTPB = 0.2`). The article cites DEAP [9], but only as the source of the balanced knapsack: **nothing says the code used DEAP**.
- *Against R2*: it needs a second, unstated parameter (the per-bit probability in a mutated child; 1/D is our choice).
- *For R1*: the literal reading: for bit-flip, the "mutation rate" is the per-bit probability $p_m$ (book §4.2.1), and it needs no extra parameter.

One function covers the three readings: `mutation(pop, ind_prob, bit_prob, rng)`. R1 is run as a comparison (Task 17 (i)).

(DEAP's knapsack example is 2-objective, min weight / max value, with a death penalty: the balance objectives are the authors' own extension.)

### Two random generators
- **Instance generator:** each `make_*` function creates its own `np.random.default_rng(seed)`. Same seed → same instance, whatever the algorithms do before or after. Steps 6–8 compare 5 algorithms on the **same** 4 instances.
- **Run generator:** `rng = np.random.default_rng(run_seed)`, passed as an argument to every function that draws random numbers. Run $r$ of Step 8 = seed $r$, reproducible on its own. (Steps 2–4 used one global `rng`, which is why the naive EA and NSGA-II started from different initial populations: assumption #7.)
- Monte Carlo HV gets its own generator too, so scoring a front never changes the runs.

### Memory-safe Monte Carlo HV
Your Step 4 `hypervolume_mc` builds a boolean array of shape (m front points, n samples, k objectives). Table III has fronts of up to 1383 points: $1383 \times 100\,000 \times 5$ bytes = **691 MB**. Instead, loop over the $m$ front points and keep one boolean per sample: `hit |= (x is ⪯ sample)`. Each step builds an $(n, k)$ array (0.5 MB). Same samples, same hit test → **exactly the same estimate**, about the same time (we benchmarked it in Step 4).

## Tasks
**Setup.** New folders and files:
```
Multi-Objective Knapsack Problem/
├── lib/                          ← reusable code: Steps 5–8 import it
│   ├── problems.py               ← instances, decoder, objectives, normalisation
│   ├── nsga2.py                  ← NSGA-II without globals
│   └── metrics.py                ← Step 4 metrics
└── Step5-article-problems/
    ├── README.md
    └── step5.py                  ← this step's experiments
```
At the top of `step5.py`, to import from `lib/`:
```python
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1] / "lib"))
```
Python looks for modules in the folders listed in `sys.path`. `Path(__file__).resolve()` is the full path of `step5.py`; `.parents[0]` is its folder `Step5-article-problems`, `.parents[1]` is `Multi-Objective Knapsack Problem`; `/ "lib"` appends the subfolder. After that, `from problems import make_multi_knapsack` works.

**Rule for `lib/`:** no function reads a global variable. Everything comes in as an argument: `problem` (a dict), `settings` (a dict), `rng`.

### A. `lib/problems.py`
1. **`make_multi_knapsack(n_items, n_knapsacks, seed)`** and 2. **`make_balanced_knapsack(n_items, n_objectives, seed)`** (3 or 5) → a dict with these keys. The bold ones have the same name and form in both, so `decode` and `normalise` never need to know the kind:

   | key | multi-knapsack | balanced knapsack |
   |---|---|---|
   | `"name"` | `"multi-3"` / `"multi-5"` | `"balanced-3"` / `"balanced-5"` |
   | `"kind"` | `"multi"` | `"balanced"` |
   | `"n_objectives"` | M | 3 or 5 |
   | `"profits"` | (M, D), one row per knapsack | – |
   | `"values"`, `"weights"`, `"volumes"` | – | (D,) each (always drawn, in this order) |
   | **`"constraints"`** | (M, D) = the knapsacks' weights | (2, D) = row 0 weights, row 1 volumes |
   | **`"capacities"`** | (M,) | (2,) = $(c_w, c_v)$ |
   | **`"best"`**, **`"worst"`** | (M,) | (3,) or (5,) |

   Who reads what: `decode` → `constraints`, `capacities`; `normalise` → `best`, `worst`; `objectives` → `kind`, then `profits` (multi) or `values` / `weights` / `volumes` (balanced).
3. **`decode(pop, problem)`** → feasible bit strings, same shape as `pop`. Rows that are already feasible come back unchanged; the others go through the left-to-right decoder with all C constraints. `pop` itself must not change (careful: a slice or an assignment can be a view, not a copy).
4. **`balance(z)`** → one value per row of z (shape (n, D)), with the sorting formula.
5. **`objectives(bits, problem)`** → (n, M) raw minimised objective vectors, for both kinds.
6. **`evaluate_pop(pop, problem, constraint_handling)`**: `"decoder"` → `objectives(decode(pop, problem), problem)`; `"penalty"` → `objectives(pop, problem)` with the infeasible rows replaced by `problem["worst"]`.
7. **`normalise(points, problem)`** → the normalised points (formula above).

### B. `lib/nsga2.py`
8. Move your NSGA-II functions from Step 4 (`pareto_front`, `fitness`, `crowding_dist`, `crowding_all`, `survivor_selection`, `parents_selection`, `recombination`, `mutation`, `run_nsga2`). Replace every global by an argument (`pop_size`, `crossover_rate`, `rng`, …). `pareto_front`, `fitness` and the crowding functions already use none.
9. **`parents_selection(pop, ranks, crowding, k, rng)`**: crowded tournament among k candidates.
10. **`mutation(pop, ind_prob, bit_prob, rng)`**: each row is mutated with probability `ind_prob`; in a mutated row, each bit flips with probability `bit_prob`.
11. **`run_nsga2(problem, settings, rng)`** → `(population, objective_vectors, rank1_history, front1_sizes)`. `rank1_history` as before (raw objective vectors of the rank-1 individuals, one array per generation); `front1_sizes[t]` = number of rank-1 individuals in $R_t$ at generation t. `settings` is a dict:
    ```python
    ARTICLE_SETTINGS = {
        "pop_size": 500,
        "n_generations": 100,
        "tournament_size": 5,
        "crossover_rate": 0.95,
        "mutation_ind_prob": 0.2,       # reading R2 (DEAP)
        "mutation_bit_prob": 1 / 1000,
        "constraint_handling": "decoder",
    }
    ```

### C. `lib/metrics.py`
12. Move the Step 4 metrics (`nondominated_unique`, `hypervolume_2d`, `hypervolume_mc`, `spread`, `coverage`, `union_fronts`, `contribution`). Change the rounding to 10 decimals. Rewrite **`hypervolume_mc(points, ref, n_samples, rng)`** with the loop over the front points.

### D. `step5.py`
Instance seed 42 for the four problems, run seed 0. All scores on **normalised** points, `ref = np.ones(M)`.

13. ~~Regression check of the refactor~~ (**checked by Claude**, 2026-11-16): on `make_multi_knapsack(10, 3, 42)`, the brute-force true front has 12 points; NSGA-II with the Step 3 settings (pop 50, 50 generations, k = 2, crossover 0.7, `ind_prob` 1, `bit_prob` 1/10) finds all 12, for 5 seeds out of 5; population size 50, all decoded solutions feasible.
14. **Timing.** For each of the 4 problems (1000 items), time one full run with `ARTICLE_SETTINGS` (`time.perf_counter()` before and after: the difference is in seconds). Estimate the cost of Step 8 (5 algorithms × 4 problems × 10 runs, assuming each algorithm costs about one NSGA-II run).
15. **Main table.** The final population of each problem: number of distinct non-dominated points (with Table III's NSGA-II value next to it), MC HV with `n_samples = 100_000` ± standard error, spread.
16. **Plots** (one panel per problem): (a) MC HV of the rank-1 points per generation (`n_samples = 10_000`); (b) `front1_sizes` per generation, with a horizontal line at `pop_size`.
17. **Settings comparison on multi-3**: two more runs, each changing one setting only: (i) mutation reading R1 (`ind_prob` 1, `bit_prob` 0.2); (ii) `"constraint_handling": "penalty"`. Plot their HV per generation on the same axes as the main multi-3 run.

## Checks
- `make_multi_knapsack(1000, 3, 42)` called twice → identical arrays (`np.array_equal`). Capacities ≈ 1275 (total weight ≈ 1000 × 2.55), sum of profits per knapsack ≈ 50 000. Balanced: $c_w$ ≈ 1275, $c_v$ ≈ 2525.
- Decoder example: $(1,1,1,1,1)$ → $(1,1,0,0,1)$; $(0,0,1,0,1)$ → $(0,0,0,0,1)$; $(1,0,0,1,0)$ (loads (6, 2), feasible) → unchanged. `pop` is unchanged after the call.
- 500 random bit strings (1000 items): infeasible fraction ≈ 61 % (balanced), 67 % (multi-3), 73 % (multi-5). After `decode`: 0 infeasible, and `np.all(decoded <= pop)` (the decoder only removes items).
- `balance([[0, 1, 3]])` → 12; `balance([[2, 0, 1, 4]])` → 26; equal to the direct sum over all pairs on random z of shape (20, 30) (checked by Claude).
- Empty knapsack, normalised: multi → $(1, \dots, 1)$ = ref; balanced-5 → $(1, 0, 0, 0, 0)$. All normalised feasible objective vectors lie in $[0, 1]^M$.
- New `hypervolume_mc` = the Step 4 version **exactly**, when both get a generator with the same seed. Step 4 checks still pass (A: ≈ 51; 3-D example: ≈ 0.625).
- Task 13 (checked by Claude): NSGA-II finds all 12 true-front points, 5 seeds out of 5.
- Every population has exactly `pop_size` individuals, and every decoded final solution is feasible.

## Assumptions (add them to the project table)
- **Multi-knapsack constraints** (ambiguous): Sec. V.B defines $b_{ij}$ "weight of item $j$ inside knapsack $i$", $c_i$ "capacity of knapsack $i$", "as per the original problem by Zitzler and Thiele", but the experiments paragraph says "3 and 5 objectives with a **single weight constraint** $c_k$" (repeated in the thesis, §3.3.1.1), and items are "split" across knapsacks. Here: Zitzler & Thiele's version, one weight constraint per knapsack ($C = M$), each knapsack with its own profits and weights, a selected item goes into all knapsacks. Alternative: M profit vectors, one weight vector, one capacity.
- **Balanced, 3 objectives**: the text first lists value, weight and weight balance, then says "the 3 base objectives (value, weight, and volume)". Here: value, weight, volume; the 5-objective version adds the two balances.
- **Balance objective**: as printed, summed over all D items (unselected items count as $z = 0$). Alternative: differences among selected items only.
- **Balanced constraints**: weight and volume, each with capacity = half the total ("the same method as the multi-knapsack").
- **Constraint handling**: not specified. Here the left-to-right decoder (for evaluation only, the genotype is unchanged). Compared with the death penalty on multi-3.
- **Mutation rate 0.2** (ambiguous): read as a per-individual probability (R2), by symmetry with "crossover rate 0.95" (per couple); per-bit probability 1/D inside a mutated child (not given). The literal per-bit reading (R1) is run as a comparison. DEAP [9] is cited only for the balanced knapsack: no library is named for the implementation.
- **Tournament k = 5**: crowded comparison (rank, then crowding) among the 5 candidates.
- **Normalisation and reference point**: fixed bounds from the instance (best: all profits / 0; worst: 0 / capacity / $2(D-1)c$), $r = (1, \dots, 1)$. Spread is now computed on normalised objectives (replaces assumption #11). Absolute HV and spread values can't be compared with Tables I–II.
- **Instances**: one random instance per problem (seed 42), data rounded to 2 decimals, the same for every run and algorithm. The article doesn't say whether instances change between runs.
- **Points scored and rounding**: distinct non-dominated points of the final population, normalised, rounded to 10 decimals (replaces the 6 decimals of assumption #10).
- **Monte Carlo HV**: $n = 10\,000$ samples for every estimate (final fronts and per-generation curves): the standard error (≤ 5·10⁻⁴) is far below the differences compared.
- **HV formula as printed**: $\lambda(T) = \sum_{i=0}^{k}(b_i - a_i)$ (a sum, k + 1 terms, $p$ undefined, strict $\prec$ although the text says "weakly dominated"). Here: the standard definition of [33], volume = **product** of the side lengths, weak dominance. If the sum was really implemented, Table I measures extent (close to the spread) rather than volume, which would explain why the article's HV grows with the number of objectives (multi-5 34.16 > multi-3 20.99).
- **Scales of Tables I–II**: not given, and not the same for HV and spread (one axis scaling $s$ multiplies the spread by $s$ and the HV by $s^M$: no single $s$ fits both tables). Only rankings of algorithms are compared.
- **Table III (size of the non-dominated set)**: what is counted is not stated; NSGA-II's 519 > 500 = population size, so it is not the final population (an archive of the whole run? MOFEA returns one, Algorithm 1). Here: distinct non-dominated points of the final population.

## Report
Article settings (pop 500, 100 generations, k = 5, crossover 0.95, mutation: 0.2 per child and 1/1000 per bit, decoder), instance seed 42, run seed 0, HV with $n = 10\,000$, one run per problem (2026-11-17).
- Task 13 (10 items, 3 knapsacks): true front **12** points; NSGA-II found **12** (5 seeds out of 5, checked by Claude).
- Infeasible fraction of 500 random strings: balanced **60.4 %**, multi-3 **67.0 %**, multi-5 **72.8 %**. After decoding: **0 %**.
- Every final population has 500 individuals, all feasible after decoding.

| Problem | time per run (s) | distinct non-dom. points | Table III (NSGA-II) | HV ± SE (normalised) | spread (normalised) | HV still rising at gen. 100? |
|---|---|---|---|---|---|---|
| balanced-3 | 6.1 | 494 | 166 | 0.0965 ± 5.0·10⁻⁴ | 1.10 / 3 | yes |
| balanced-5 | 7.1 | 494 | 519 | 0.0270 ± 1.6·10⁻⁴ | 1.54 / 5 | yes |
| multi-3 | 11.0 | 127 | 16 | 0.2347 ± 5.8·10⁻⁵ | 0.08 / 3 | yes |
| multi-5 | 8.1 | 494 | 38 | 0.0687 ± 1.2·10⁻⁴ | 0.44 / 5 | yes |

(Times vary with the machine load: up to ×7 observed on the same run. Table III counts something else than the final population, see Assumptions: the two columns can't be compared.)

- First generation where front 1 of $R_t$ exceeds `pop_size`: balanced-3 **36**, balanced-5 **21**, multi-3 **never** (100–300 all run long), multi-5 **17**. Afterwards it stays at ≈ 620–700 out of 1000: survivor selection works through crowding only.
- Final fronts (normalised ranges): multi = a tight cluster (each profit within ≈ 0.38–0.41 for multi-3, 0.41–0.50 for multi-5); balanced = a long trade-off but only on the heavy side (value 0.36–0.61, weight 0.56–0.98 of capacity): light knapsacks are never reached.
- Multi-3, final HV: main settings **0.2347**, every child mutated with 0.2 per bit **0.1706**, death penalty **0.2155** (gain over the 100 generations: +0.090, +0.026, +0.075). Per-child probability swept from 0.05 to 0.6 (1/1000 per bit): final HV 0.225–0.25 with no trend (one run per value).
- Estimated Step 8 compute time: 5 algorithms × 4 problems × 10 runs = 200 runs × ≈ 8–10 s ≈ **30–35 min**, a lower bound (CC and F run NSGA-II inside every subpopulation).
