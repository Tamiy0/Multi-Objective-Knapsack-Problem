# Step 4 — Metrics: scoring a front without knowing the true one

## Goal
**Where Step 3 left you.** NSGA-II found all 15 true-front points by generation 9 and kept them to the end, while the naive EA peaked at 10/15 and finished at 7/15. You measured this with `pareto_front_count`: the number of true-front points in the population.

**The problem.** That count needs the **true front**, which you only have because 10 items allow brute force on $2^{10}$ bit strings. The article uses 1000 items ($2^{1000}$ bit strings), so its true front is unknown. The count is also all-or-nothing: a point very close to the front scores 0, exactly like a bad one.

**What Step 4 does.** Step 4 implements the article's metrics (Section V.D), which only need the set of points an algorithm returns:
1. **Hypervolume (HV)**: the size of the objective-space region the front dominates (Table I).
2. **Spread (S)**: how wide the front is (Table II).
3. **Coverage (C)**: which of two fronts dominates the other's points (Tables V–VIII), plus each algorithm's **contribution** to the union front (Table IV).

You test each one on small hand examples, then rescore the Step 3 runs with them, comparing against the true front you still have.

## What the results should teach you
Read this before coding: each point is something to **check** on your output.
- **HV gives the same ranking as the count, without the true front.** No set can have a larger HV than the true front (it weakly dominates every feasible point). So the NSGA-II HV curve should climb to HV(true front) and stay there from the generation where your count reached 15. The naive HV curve should go up and down like its count did.
- **HV sees "almost" points.** Between two generations with the same count, HV can still rise: points moved closer to the front.
- **The reference point matters.** With $r = (0, \text{CAPACITY})$, the empty knapsack $(0, 0)$ lies on the boundary $f_1 = r_1$ and adds **0** to HV, even though it is a true-front point. The article never gives its reference point.
- **Spread is blind to the interior.** Two extreme points alone give the same S as the whole front. Look for a naive-EA generation whose spread equals the true front's spread while its HV is clearly lower. This is the article's own conclusion (Sec. VII: "the spread indicator may have little influence on the quality of the solution set").
- **Spread mixes scales.** Value spans hundreds, weight spans about 14: S is almost all value width.
- **Coverage is not symmetric.** At the last generation, C(naive, NSGA-II) should be 1: the NSGA-II set is the whole true front, which weakly dominates everything. C(NSGA-II, naive) should equal your Step 3 final naive count divided by 15.
- **Monte Carlo HV error shrinks like $1/\sqrt{n}$.** 100× more samples gives 10× less error. This is the method you will need for 3 and 5 objectives (Step 5), where the exact strip method no longer works.

## Theory (what you need)
All objectives are **minimised** (as in your code: $f_1 = -\text{value}$, $f_2 = \text{weight}$).

- **Weak dominance** $a \preceq b$: $a_j \le b_j$ for **every** objective $j$ (equal allowed). Your `pareto_front` uses strict dominance (all ≤ **and** at least one <). The coverage metrics use weak dominance.
- **Which points get scored.** All metrics are computed on the **distinct non-dominated** points of a set: remove dominated points and duplicates first (round to 6 decimals before comparing, as in Step 3).

### Hypervolume
- **Definition.** Reference point $r$ (worse than every point in every objective). $HV(X)$ = the area (volume for $k$ objectives) of the set of points $q$ with $x \preceq q \preceq r$ for at least one $x \in X$. It is the union of the boxes $[x, r]$, one per point.
- **Exact, 2 objectives: strip method** (you did it by hand in L2). Drop points with $f_j \ge r_j$ for some $j$ (they add nothing). Sort the remaining non-dominated points by $f_1$ ascending: $x^{(1)}, \dots, x^{(n)}$ (then $f_2$ is descending). Set $f_1^{(n+1)} = r_1$:
  $$HV = \sum_{i=1}^{n} \big(f_1^{(i+1)} - f_1^{(i)}\big)\,\big(r_2 - f_2^{(i)}\big)$$
  Strip $i$ runs from $x^{(i)}$ to the next point along $f_1$, and from $x^{(i)}$ up to $r$ along $f_2$.
- **Worked example A.** $X = \{(1, 8), (3, 5), (6, 2)\}$, $r = (10, 10)$:
  - (1, 8): width 3 − 1 = 2, height 10 − 8 = 2 → 4
  - (3, 5): width 6 − 3 = 3, height 10 − 5 = 5 → 15
  - (6, 2): width 10 − 6 = 4, height 10 − 2 = 8 → 32
  - $HV = 51$.
- **Estimate, $k$ objectives: Monte Carlo.** Box $B = [\ell_1, r_1] \times \dots \times [\ell_k, r_k]$ with $\ell_j = \min_{x \in X} f_j(x)$: the dominated region lies inside $B$. Draw $n$ points $y$ uniformly in $B$. $y$ is a hit if some $x \in X$ has $x \preceq y$. With $\hat p$ = fraction of hits:
  $$HV \approx \text{vol}(B)\,\hat p, \qquad \text{standard error} = \text{vol}(B)\sqrt{\frac{\hat p(1 - \hat p)}{n}}$$
  (each sample is a Bernoulli($p$) trial, $p = HV / \text{vol}(B)$).
  - Example A: $B = [1, 10] \times [2, 10]$, vol = 72, $p = 51/72 \approx 0.71$.
  - 3-D example: $X = \{(0, 0, 0.5), (0.5, 0.5, 0)\}$, $r = (1, 1, 1)$. Box volumes 0.5 and 0.25, overlap $[0.5, 1]^3$ = 0.125, so $HV = 0.5 + 0.25 - 0.125 = 0.625$ (inclusion–exclusion).
- **Article's formula** (V.D): $HV(X) = \lambda(\{q : \exists x \in X : x \preceq q \preceq r\})$, with λ = Lebesgue measure (area/volume). The printed version has typos (it writes $p$ for $x$, and a product starting at $i = 0$): same idea.

### Spread
$$S(X) = \sum_{i=1}^{k} \Big(\max_{x \in X} f_i(x) - \min_{x \in X} f_i(x)\Big)$$
The sum of the front's widths, one per objective. Example A: $(6 - 1) + (8 - 2) = 11$.

### Coverage and contribution
- **Coverage** (article's formula): the fraction of $X'$ that is weakly dominated by some point of $X''$:
  $$C(X', X'') = \frac{|\{x' \in X' : \exists x'' \in X'' : x'' \preceq x'\}|}{|X'|}$$
  0 = $X''$ covers none of $X'$, 1 = $X''$ covers all of $X'$. Compute both directions: $C(X', X'') \ne C(X'', X')$ in general.
- **Union front** $X^* = \text{nondom}(X'_1 \cup \dots \cup X'_g)$: the best points found by all algorithms together.
- **Contribution** of $X'$: the fraction of $X^*$ made of points of $X'$, i.e. $|X' \cap X^*| / |X^*|$ (Table IV). The article's printed formula is different (see assumptions).
- **Worked example B.** $X' = A = \{(1, 8), (3, 5), (6, 2)\}$, $X'' = \{(2, 6), (3, 5), (7, 3)\}$.
  - $C(X', X'')$: (1, 8) not covered, (3, 5) covered by itself, (6, 2) not covered → 1/3.
  - $C(X'', X')$: (2, 6) not covered, (3, 5) covered, (7, 3) covered by (6, 2) → 2/3.
  - $X^* = \{(1, 8), (2, 6), (3, 5), (6, 2)\}$ ((7, 3) is dominated, (3, 5) appears once).
  - Contributions: $X'$ 3/4 = 75%, $X''$ 2/4 = 50%. Total 125% > 100%, because the shared point (3, 5) counts for both.

## Tasks
1. **Setup.** New file `step4.py` in this folder: copy `step3.py` **without** the two plot calls at the bottom (keep the functions, the instance, the two runs and the true front). Then add a `# METRICS` section below. Write every metric so it takes the points (and `ref`) as arguments and uses no global variable: Steps 5–8 will reuse them on other problems.
2. **`nondominated_unique(points)`** → the distinct non-dominated rows of `points` (2-D array). Every metric below calls it first.
3. **`hypervolume_2d(points, ref)`** → exact HV for 2 objectives (strip method).
4. **`hypervolume_mc(points, ref, n_samples)`** → `(estimate, standard_error)` for any number of objectives. Use your `rng`.
5. **`spread(points)`** → S.
6. **`coverage(X1, X2)`** → $C(X1, X2)$, article's formula.
7. **`union_front(fronts)`** (a list of 2-D arrays) → $X^*$, and **`contribution(X, X_star)`** → $|X \cap X^*| / |X^*|$.
8. **Rescoring Step 3**, with `ref = (0, CAPACITY)`:
   - (a) Plot HV against the generation for both algorithms (rank-1 points of each generation, from the two histories), with a horizontal line at HV(true front).
   - (b) Same plot for the spread, with a line at S(true front).
   - (c) Print a table for the **last** generation of each algorithm and for the true front: number of distinct non-dominated points (Table III), exact HV, Monte Carlo HV ± standard error (`n_samples = 100_000`), spread.
   - (d) Print C(naive, NSGA-II), C(NSGA-II, naive), and each algorithm's contribution to the union of their two final fronts.

## Checks
- `nondominated_unique` on A + [(7, 7), (3, 5)] → the 3 points of A.
- `hypervolume_2d(A, (10, 10))` → **51**.
- Same with (7, 7) (dominated), a second (3, 5) (duplicate), (12, 1) and (10, 0) (outside or on the boundary) added → still **51**.
- `hypervolume_2d([(5, 5)], (10, 10))` → **25**.
- `hypervolume_mc(A, (10, 10), n)` for n = 1 000, 10 000, 100 000: standard error ≈ 1.0, 0.33, 0.10, and each estimate within 3 standard errors of 51.
- `hypervolume_mc([(0, 0, 0.5), (0.5, 0.5, 0)], (1, 1, 1), 100_000)` → ≈ 0.625 (standard error ≈ 0.0015).
- `spread(A)` → **11**; `spread([(1, 8), (6, 2)])` → **11** too.
- Example B: `coverage(A, B)` → 1/3, `coverage(B, A)` → 2/3, `coverage(A, A)` → 1; union front = the 4 points above; contributions 0.75 and 0.5.
- Step 3 instance (`ref = (0, CAPACITY)`, CAPACITY ≈ 14.005): HV(true front) ≈ **4171.11**, S(true front) ≈ **499.13**; the Monte Carlo HV of the true front lies within 3 standard errors of the exact value.
- No HV value in plot (a) is above HV(true front).

## Assumptions (add them to the project table)
- **HV reference point**: not given in the article. Here $r = (0, \text{CAPACITY})$: the worst possible value (empty knapsack) and the worst feasible weight. Points on the boundary (the empty knapsack) add 0.
- **HV algorithm and normalisation**: not given. Here exact strip method for 2 objectives, Monte Carlo with $n = 100\,000$ for 3 and more. Objectives are not normalised. The article's Table I values (about 10–40 for 1000-item problems) suggest some normalisation: to be decided in Step 5.
- **Which points are scored**: not specified. Here the distinct non-dominated points of the final population (rounded to 6 decimals).
- **Spread**: the plain sum of widths, as printed, on unnormalised objectives.
- **Coverage direction**: the formula gives the fraction of $X'$ covered by $X''$, but the table captions say "the row algorithm's solution set covers x% of the column algorithm's". So a table cell (row A, column B) = $C(B, A)$ in the formula's notation. Check: in Table VII, F-NSGA-II (100) contributes 100% of the union front (Table IV), and the cell (row F-NSGA-II, column NSGA-II) is 100%.
- **Contribution formula**: as printed, $C_p(X', X^*)$ counts every $x'$ weakly dominated by a point of $X^*$. That is every point of $X'$ (a point is either in $X^*$ or dominated by one of its points), so it always gives $|X'| / |X^*|$, which is never 0. Table IV has several 0.00% entries and its columns sum to 100%, so the article must compute $|X' \cap X^*| / |X^*|$: this is what I use. (Probably a slip: writing $x' \preceq x^*$ instead of $x^* \preceq x'$ would give exactly this. Example B: the printed formula gives 3/4 for $X''$, counting the dominated (7, 3), while only 2 of the 4 points of $X^*$ come from $X''$.) A point found by two algorithms counts for both, so the total can exceed 100%.

## Report
Fill in after running `step4.py` (seed 42).
- HV at the last generation: naive EA **3710.99**, NSGA-II **4171.11**, true front **4171.11**.
- First generation where the NSGA-II HV reaches HV(true front): **9** (Step 3 count reached 15 at generation 9). It never goes above it.
- A naive-EA generation with spread = S(true front) but HV < HV(true front): generation **19**, HV **3862.42** (309 below). NSGA-II shows the same at generations 6–8: S = 499.13 already, HV 4136.73.
- Monte Carlo HV of the true front: **4173.02 ± 10.47** (exact 4171.11, i.e. 0.18 SE away). Plotted per generation, the Monte Carlo HV of NSGA-II goes above HV(true front) (up to 4191.78): estimation noise, which is why plot (a) uses the exact method.
- Last generation, distinct non-dominated points: naive EA 8 (7 on the true front), NSGA-II 15. Spread: naive 216.37, NSGA-II 499.13.
- C(naive, NSGA-II) = **1.00**, C(NSGA-II, naive) = **0.47** (= 7/15); contributions: naive **46.7 %**, NSGA-II **100 %** (total **146.7 %**: the 7 shared points count for both).
