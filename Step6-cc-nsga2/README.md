# Step 6 — CC-NSGA-II: the MOFEA framework with disjoint groups

> [!note] Status (2026-11-25): finished by Claude so that I can focus on the presentation (to rewrite myself later)
> - **Mine:** Tasks 1–6 in `lib/mofea.py` (`contiguous_groups` … `compete`), unchanged.
> - **Claude's** (marked `# Written by Claude`): `share`, `run_mofea` (Tasks 7–8), `count_evaluations`; `step6.py` (Tasks 10–16); `lib/experiment.py` (settings, runs, scoring, shared with Steps 7–8); `lib/nsga2.py: fitness_fast` (same ranks as `fitness`, 20–40× faster, now called by `run_nsga2`, `run_sub_nsga2`, `select_worst`; decision D13).
> - **Main runs** (Task 12) are made by `Step8-experiments/run_experiments.py`; `step6.py` loads seed 0 (decision D12).
> - **Changes to this README:** Task 9's check was too strict (see Task 9); per-bit mutation = 1 / len(group) for each group, set inside `run_mofea` (D4: the same as 1/100 here, since all groups have 100 items).
> - Every decision, with its basis: Multi-Objective Knapsack Problem/README.md, assumptions #27–37.

## Goal
**Where Step 5 left you.** NSGA-II runs on the article's 4 problems (1000 items) with the article's settings, through a small library in `lib/`. On all 4 problems the HV was **still rising at generation 100**: 1000 variables are too many for NSGA-II to converge in the article's budget. The final fronts were narrow (multi: tight clusters; balanced: only the heavy side).

**The idea of the article.** Split the 1000 variables into **groups**. Each group gets its own **subpopulation** that evolves only its own bits, so every subpopulation solves a small problem (100 or 200 bits instead of 1000). The pieces are then put back together into full solutions.
- Groups **disjoint** (no shared variable) → **CC-NSGA-II** (cooperative co-evolution).
- Groups **overlapping** (20 %) → **F-NSGA-II** (factored, the article's proposal, Step 7).

The article presents both as the **same MOFEA framework** (Algorithm 1): "Our framework … uses overlapping subpopulations …; however, it also allows for the creation of distinct subpopulations as in CCEA" (Abstract), with the same settings for both and "a 20 % overlap for F-NSGA-II" (Sec. V.C). So Step 6 writes **the whole of Algorithm 1** and runs it with disjoint groups. Step 7 only changes the groups, so any difference between CC and F comes from the overlap.

**What Step 6 does.**
1. Writes `lib/mofea.py`: groups, a sub-NSGA-II that evolves one group, Compete, Share, and the MOFEA loop.
2. Runs CC-NSGA-II with groups of 100 and of 200 variables (CC-100, CC-200) on the 4 problems.
3. Compares it with your Step 5 NSGA-II: HV, spread, number of non-dominated points, coverage, and **cost in function evaluations**.

## What the results should teach you
Read this before coding: each point is something to **check** on your output.
- **CC-NSGA-II costs far more evaluations.** With the article's settings reused inside every subpopulation (500 individuals, 100 generations per call, 20 iterations), CC-100 does about **200×** NSGA-II's evaluations, and CC-200 about **100×** (formula in Theory). The article doesn't equalise the budget. So plot HV against the **number of evaluations**, not only against iterations: compare the two algorithms at the same cost.
- **More evaluations ≠ better.** In the article, CC-NSGA-II is **worse** than NSGA-II on the multi-knapsack (HV 17.30 and 15.99 against 20.99 for multi-3; NSGA-II covers 100 % of the CC sets, Tables VII–VIII), about **equal** on balanced-3 (12.24 against 12.18), and always has a **much smaller spread** (4–13 against 30–38). Check whether your ranking agrees (rankings only, see Step 5).
- **A subpopulation only searches near its context.** During a call, the other 900 bits are frozen to the context solution. The subpopulation's non-dominated set is therefore a small cluster around the context's objective vector. Expected: a small spread, as in the article.
- **Compete makes mostly 1-bit variants.** For each variable, Compete copies a random global solution and changes **one** bit. Most new global solutions are close neighbours of the old ones. Watch the size of the global set per iteration.
- **The decoder bias now shows per group (prediction).** Contiguous groups + the left-to-right decoder: group 0 (items 0–99) is read first, so its 1-bits are almost never dropped. The last group is read last, so many of its 1-bits get dropped. Expected: the fraction of dropped 1-bits rises with the group index.
- **The number of points is now comparable in kind with Table III.** MOFEA returns an **archive** (all non-dominated solutions found during the run), and Table III's CC rows count it: balanced-3 482 / 156, balanced-5 521 / 476, multi-3 21 / 28, multi-5 61 / 53 (CC-100 / CC-200). Your instance is different, so compare orders of magnitude only.
- **CC-100 vs CC-200.** The article finds them "not significantly different from each other in the majority of cases".

## Theory (what you need)

### Cooperative co-evolution: evaluating a piece of a solution
A subpopulation of group $s_j$ holds individuals with $L = |s_j|$ bits only. The objectives need **all** $D$ bits. So each subpopulation keeps a **context**: one full solution $X$ (a global solution), and an individual is evaluated by putting its bits into a copy of the context:

```
context X         = 1 0 1 | 1 0 0          (D = 6, groups s0 = {0,1,2}, s1 = {3,4,5})
individual of s1  =       | 0 1 1
full solution     = 1 0 1 | 0 1 1          → evaluate_pop as usual (decoder, objectives)
```

The context is **problem data for the subpopulation** while it runs: the same for all its individuals, and not evolved by it.

### Algorithm 1 in three phases
MOFEA keeps three things:

| Name in Algorithm 1 | Here | What it is |
|---|---|---|
| subpopulations $s_j$ | `subpops[j]` | per group: $n$ individuals of $L$ bits, their objective vectors, their context |
| global solution set $\mathcal{X}$ | `global_pop` | full solutions (D bits) used as contexts |
| archive $N$ | `archive_pop` | every non-dominated full solution found so far: **what MOFEA returns** |

**Initialisation:** one random full solution $X$; $\mathcal{X} = \{X\}$; every subpopulation gets $n$ random $L$-bit individuals and the context $X$; the archive is empty.

**One iteration** (repeated 20 times):

```
1. OPTIMISE   for each subpopulation j:  run `it` generations of NSGA-II on its L bits, with its context
              → N''_j = its rank-1 individuals (as full solutions, with its context)
2. COMPETE    for each variable i = 0 … D-1:
                  X ← a random global solution (a copy)
                  for each subpopulation j that contains i:          (CC: exactly one)
                      add to N':  the best member n'' of N''_j
                                  X with bit i replaced by n''[i]
              evaluate N', keep its distinct non-dominated solutions → new global set
              archive ← non-dominated(archive ∪ new global set)
3. SHARE      for each subpopulation j:
                  give it a random global solution as its new context (without replacement)
                  re-evaluate its individuals with that context
                  replace its worst individual by the context's bits on s_j
```

Where each line comes from. Rule: the article first; the thesis (Ch. 3 = the article) only where the article gives no information; contradictions decided together.
- **2 candidates** per (variable, subpopulation), *article*: "Each potential solution for every decision variable is then saved in a temporary solution set N′. **The original chosen solution is also added**" (Algorithm 1, lines 9–12: $N' \leftarrow N' \cup n''$, $X(i) \leftarrow n''_i$, $N' \leftarrow N' \cup X$). *Contradiction*: the thesis adds a 3rd one, a random member of $N''$ → article kept.
- **X = a random global solution, drawn again for every variable**, *article* (line 7: $X \leftarrow \text{random}(\mathcal{X})$). *Contradiction*: the thesis uses $X \leftarrow G_S$, the context of the subpopulation being examined → article kept.
- **Random context for each subpopulation, without replacement**: the article only says "randomly" → *thesis*: "selected at random without replacement, unless there are less found non-dominated solutions than there are subpopulations. In this case, the random selection process will restart after all global solutions have been assigned at least once."
- **Re-evaluation**: not in the article → *thesis*: "The individuals in the subpopulations are re-evaluated based on the new global solution", then the worst is replaced.
- **Best and worst**: *article* "according to the criteria of the chosen MOEA" / "according to the selection procedure of the implemented MOEA", i.e. NSGA-II's crowded comparison (next section); the thesis names the criterion for NSGA-II: "crowding distance".

**Why the per-variable loop?** In the original FEA (single objective), Compete builds one global solution variable by variable, keeping for each variable the value of the subpopulation that does best. With several objectives there is no single "best", so MOFEA instead keeps **all** the candidates in $N'$ and lets non-dominated sorting decide.

### Worked example of Compete
$D = 4$, groups $s_0 = \{0, 1\}$, $s_1 = \{2, 3\}$, global set $\{X = 1010\}$ (iteration 1: both contexts are $X$).
After OPTIMISE: $N''_0$ = sub-individuals $\{01, 11\}$ → full solutions $\{0110, 1110\}$; best (both have crowding ∞, the first wins) = $0110$. $N''_1 = \{11\}$ → $\{1011\}$, best = $1011$.

| variable $i$ | owner | X (copy) | best $n''$ | X with bit $i$ ← $n''[i]$ |
|---|---|---|---|---|
| 0 | $s_0$ | 1010 | 0110 | **0**010 |
| 1 | $s_0$ | 1010 | 0110 | 1**1**10 |
| 2 | $s_1$ | 1010 | 1011 | 10**1**0 (unchanged) |
| 3 | $s_1$ | 1010 | 1011 | 101**1** |

$N'$ = 8 candidates (2 per row), distinct: $\{0110, 0010, 1110, 1011, 1010\}$ → evaluate → the non-dominated ones form the new global set. (Here the global set has one solution, so "random global solution" is always $X$.)

Two things to see:
- The best member of $N''_j$ doesn't depend on $i$: compute it **once per subpopulation**, before the variable loop.
- "X with bit $i$ replaced" differs from a global solution in at most one bit.

### Select best, select worst
The article: "the best solution according to the criteria of the chosen MOEA" and "the worst solution, according to the selection procedure of the implemented MOEA". For NSGA-II that is the crowded comparison (rank, then crowding), so both reuse your key `rank + 0.5 / (1 + d)` from Step 3:
- **Best** of $N''_j$ (all rank 1, so the rank can't decide): the largest crowding distance computed **inside** $N''_j$, i.e. `argmax(crowding_dist(N''_j))`. The boundary points have $d = \infty$, so the best is **always a boundary point** (an extreme of some objective). With `argmax`, ties go to the first one, so it is deterministic.
- **Worst** of a subpopulation: the highest rank, then the smallest crowding → the **largest** key, `argmax(rank + 0.5 / (1 + d))` (inside a rank, a smaller $d$ gives a larger $0.5/(1+d)$).

### Settings
Article (Sec. V.C, same sentence in the thesis): "The found hyperparameters for NSGA-II were used in the FEA and CCEA implementations … run for 20 iterations, with two different sizes of subpopulations: 100 and 200".
- **Subpopulation size = variables per group** ("20 variables and 40 variables overlap for each subpopulation of size 100 and 200"). CC-100: 10 groups of 100; CC-200: 5 groups of 200.
- **Groups: contiguous blocks** (our choice): group $j$ = items $jL, \dots, jL + L - 1$.
- **$n$ (individuals) and `it` (generations per call)** are not given. They are **arguments**: `pop_size` and `n_generations` of the sub-NSGA-II settings. The literal reading of "the found hyperparameters were used" is $n = 500$, `it` = 100.
- **Per-bit mutation probability inside a subpopulation: $1/L$** (our choice). Step 5's $1/D$ was "1 / length of the chromosome being mutated", and here the chromosome has $L$ bits. With $1/1000$ on 100 bits, a mutated child would flip 0.1 bit on average.

```python
SUB_SETTINGS = dict(ARTICLE_SETTINGS, mutation_bit_prob=1 / 100)   # pop_size = n, n_generations = it
CC_SETTINGS = {"n_iterations": 20, "sub": SUB_SETTINGS}
CC200_SETTINGS = {"n_iterations": 20, "sub": dict(SUB_SETTINGS, mutation_bit_prob=1 / 200)}   # 1/L with L = 200
DEV_SETTINGS = {"n_iterations": 3, "sub": dict(SUB_SETTINGS, pop_size=50, n_generations=5)}   # for debugging
```

### Cost in evaluations
With $S$ groups, $n$ individuals, `it` generations, $D$ variables, $T$ iterations:

| Phase | Evaluations |
|---|---|
| initialisation | $S \cdot n$ (+ 1 for $X$) |
| OPTIMISE, per iteration | $S \cdot n \cdot it$ (the children; the starting population was evaluated by Share) |
| COMPETE, per iteration | $2D$ for disjoint groups (2 candidates per variable) |
| SHARE, per iteration | $S \cdot n$ |

CC-100 with $n = 500$, `it` = 100: per iteration $10 \cdot 500 \cdot 100 + 2000 + 5000 = 507\,000$, so ≈ **10.1 M** for 20 iterations. NSGA-II (Step 5): $500 + 100 \cdot 500 = 50\,500$. Ratio ≈ 200.
Time: one OPTIMISE call costs about one Step 5 NSGA-II run (the ranking of $2n$ points dominates, whatever $L$ is), so one CC-100 iteration ≈ 10 Step 5 runs ≈ 80 s, and one CC-100 run ≈ **27 min**. One CC-200 run ≈ 13 min.

### numpy you will need
- **Repeat a row:** `np.tile(context, (n, 1))` stacks $n$ copies of a 1-D array as rows. `np.tile([1, 0, 1], (2, 1))` → `[[1, 0, 1], [1, 0, 1]]`.
- **Write a set of columns:** `full[:, group] = sub_bits` writes column `group[k]` of `full` with column `k` of `sub_bits`. With `full = [[1, 0, 1, 1], [1, 0, 1, 1]]`, `group = [2, 3]`, `sub_bits = [[0, 0], [1, 0]]` → `[[1, 0, 0, 0], [1, 0, 1, 0]]`. Reading works the same way: `X[group]` = the bits of `X` on the group.
- **Distinct rows and where they come from:** `np.unique(a, axis=0, return_index=True)` returns `(distinct_rows, idx)` with `a[idx] == distinct_rows`. With `a = [[2, 1], [0, 3], [2, 1]]` → `([[0, 3], [2, 1]], [1, 0])`. You need `idx` to keep the **bit strings** that go with the distinct objective vectors.
- **Random indices:** `rng.integers(5)` → one index in 0…4, e.g. `3` (for X in Compete). **Without replacement:** `rng.choice(5, size=3, replace=False)` → e.g. `[4, 0, 2]` (3 different indices). `rng.permutation(3)` → e.g. `[2, 0, 1]` (all indices, shuffled).
- **Copies in a list:** `X = global_pop[k]` is a **view**: `X[i] = 0` would change the global set. And `cands.append(X)` stores the object itself, so if you modify `X` after appending it, the stored row changes too. Use `X = global_pop[k].copy()` and `cands.append(X.copy())` when `X` is modified again afterwards (it will be, in Step 7, when two groups contain $i$).

## Tasks
**Setup.**
```
Multi-Objective Knapsack Problem/
├── lib/
│   ├── problems.py, nsga2.py, metrics.py     (Step 5, unchanged)
│   └── mofea.py                              ← new: imports problems as pb, nsga2 as ns
└── Step6-cc-nsga2/
    ├── README.md
    └── step6.py                              ← same imports as step5.py, plus `import mofea as mf`
```
Same rule as Step 5: no function in `lib/` reads a global variable.

A subpopulation is a dict, one per group, in a list `subpops`:

| key | shape | content |
|---|---|---|
| `"bits"` | (n, L) | the individuals (genotypes of the group's bits) |
| `"objectives"` | (n, M) | raw objective vectors of the individuals **with the current context** |
| `"ranks"` | (n,) | Pareto ranks after the last OPTIMISE |
| `"context"` | (D,) | the global solution used to evaluate them |

Global solutions and the archive store **genotypes** (as in Step 5: the decoder is used for evaluation only).

### A. `lib/mofea.py`
1. **`contiguous_groups(n_items, group_size)`** → list of index arrays. `(10, 4)` → `[0 1 2 3]`, `[4 5 6 7]`, `[8 9]` (the last group is shorter when `group_size` doesn't divide `n_items`).
2. **`insert(context, group, sub_bits)`** → full solutions, shape (n, D): `context` in every row, columns `group` replaced by `sub_bits`. `context` must not change.
3. **`run_sub_nsga2(sub_pop, sub_objectives, context, group, problem, settings, rng)`** → `(sub_pop, sub_objectives, ranks)` after `settings["n_generations"]` generations. The same loop as your `run_nsga2`, with two differences: it **starts from** `sub_pop` / `sub_objectives` (compute their ranks and crowding first), and the children are evaluated with `pb.evaluate_pop(insert(context, group, children), …)`. No histories.
4. **`select_best(objective_vectors)`** → index of the row with the largest crowding distance (all rows are one front). **`select_worst(objective_vectors)`** → index of the row with the largest crowded key (rank, then crowding, computed on all the rows).
5. **`nondominated_solutions(pop, objective_vectors)`** → `(pop, objective_vectors)` of the non-dominated rows, distinct **by objective vector** rounded to 10 decimals (one bit string kept per distinct vector), via `np.unique(…, return_index=True)` then `ns.pareto_front`.
6. **`compete(subpops, groups, global_pop, problem, settings, rng)`** → `(global_pop, global_objectives)`, the new global set. First, for each subpopulation: its $N''_j$ as full solutions, and the index of its best member. Then the loop over variables. To find the subpopulations that contain $i$: build `owners` once, a list with, for every variable, the list of the groups containing it. Evaluate all the candidates in **one** `evaluate_pop` call at the end.
7. **`share(subpops, groups, global_pop, global_objectives, problem, settings, rng)`** → nothing (it modifies `subpops`). Contexts without replacement: if there are at least as many global solutions as subpopulations, `rng.choice(…, replace=False)`; otherwise concatenate `rng.permutation`s until there are enough, and take the first $S$ (e.g. 3 global solutions, 7 subpopulations: `[2, 0, 1] + [1, 2, 0] + [0, 2, 1]` → first 7). Then for each $j$: the new context, re-evaluate `"bits"`, then replace row `select_worst(…)` of `"bits"` by `context[group]` and its objective vector by the context's.
8. **`run_mofea(problem, groups, settings, rng)`** → `(archive_pop, archive_objectives, archive_history, global_sizes)`. `archive_history[t]` = raw objective vectors of the archive after iteration $t + 1$; `global_sizes[t]` = size of the global set after Compete of iteration $t + 1$.

### B. `step6.py`
Instance seed 42, run seed 0. Scores on **normalised** points, `ref = np.ones(M)`, `n_samples = 10_000`.

9. ~~Regression check~~ (**checked by Claude** once A is done): `make_multi_knapsack(10, 3, 42)`, 2 groups of 5, small settings: every archive point lies on the 12-point true front.
   **Result (2026-11-25):** with n = 20, it = 10 and **10 iterations**, the archive is *not* inside the true front (2/7 … 5/11 points on it): MOFEA hasn't converged yet, the other points are found solutions dominated by true-front points not reached yet. So the check was too strict. What must hold, and holds: (1) the archive never gets worse (every archive point of iteration t is weakly dominated by a point of iteration t + 1: 10/10 runs); (2) after **300 iterations** every archive point is on the true front (10/10 runs), and the whole front (12 points) is found in 8/10 runs (11/12 in the other 2). Same with overlapping groups (0–4, 4–8, 8–9). Also checked: the evaluations counted inside the run = `count_evaluations` (4641 for CC, 6901 for F).
10. **Debug run**: `DEV_SETTINGS`, CC-100, multi-3. Checks below.
11. **Timing**: time **one** iteration of CC-100 on multi-3 with `CC_SETTINGS` (`n_iterations = 1`). Extrapolate to one 20-iteration run and to the 8 main runs (CC-100 and CC-200 × 4 problems). Then **choose** `n` and `it` for the main runs. Literal reading (500 / 100) if the time is acceptable (≈ 2.7 h in total, can run overnight). Otherwise a smaller `it`, recorded as a deviation.
12. **Main runs**: CC-100 and CC-200 on the 4 problems, plus NSGA-II from Step 5 (rerun, ≈ 8 s each). **Save each result to disk** as soon as it finishes, so that a crash or a closed window doesn't cost hours. The `pickle` module writes any Python object (tuples, lists of arrays) to a file and reads it back:
    ```python
    import pickle
    with open(HERE / "results" / "cc100_multi-3.pkl", "wb") as f:   # "wb" = write binary
        pickle.dump(result, f)
    with open(HERE / "results" / "cc100_multi-3.pkl", "rb") as f:   # "rb" = read binary
        result = pickle.load(f)
    ```
    (`with` closes the file at the end of the block. Create the `results/` folder first: `(HERE / "results").mkdir(exist_ok=True)`.)
13. **Main table**, one row per (problem, algorithm): number of distinct non-dominated points (archive for CC, final population for NSGA-II) with Table III's value, HV ± SE, spread, evaluations (formula above), time.
14. **Coverage** per problem: $C(\text{CC-100}, \text{NSGA-II})$, $C(\text{NSGA-II}, \text{CC-100})$, same for CC-200 (normalised points).
15. **Plots** (one panel per problem): (a) HV against the **number of evaluations** (log x-axis): NSGA-II's rank-1 points per generation (generation $t$ → $500 + 500t$ evaluations), CC-100's and CC-200's archive per iteration; (b) global set size per iteration, CC-100 and CC-200.
16. **Decoder bias per group** (multi-3, CC-100, final archive): for each group, the fraction of its 1-bits that the decoder drops, over all archive solutions: `dropped = (pop == 1) & (pb.decode(pop, problem) == 0)`, then count on the group's columns divided by the number of 1-bits there. Bar plot, one bar per group.

## Checks
- `contiguous_groups(1000, 100)`: 10 groups of 100, `np.concatenate(groups)` = `np.arange(1000)`. `(10, 4)` → sizes 4, 4, 2.
- `insert`: the example above (`group = [2, 3]`) gives `[[1, 0, 0, 0], [1, 0, 1, 0]]`; `context` unchanged after the call.
- `run_sub_nsga2`: returns `n` individuals of `L` bits; in `insert(context, group, sub_pop)`, every column outside `group` equals `context`.
- `select_best` on a front always returns a point with crowding ∞. `select_worst` on `[[0, 0], [1, 1], [2, 2]]` → 2.
- `nondominated_solutions`: no two output rows with the same rounded objective vector; no output row dominated by another one.
- Compete on the worked example: 8 candidates, distinct = $\{0110, 0010, 1110, 1011, 1010\}$.
- Share: every context is a row of the global set; when the global set has at least $S$ solutions, the $S$ contexts are all different; the injected row of each subpopulation equals `context[group]`.
- Debug run (Task 10): archive non-dominated and without duplicates; every decoded archive solution feasible; archive HV per iteration never decreases (up to Monte Carlo noise); every subpopulation keeps `n` individuals.
- Task 9 (checked by Claude): archive ⊆ true front.

## Assumptions (add them to the project table)
- **Subpopulation size** = variables per group ("20 variables and 40 variables overlap for each subpopulation of size 100 and 200", article and thesis).
- **CC-NSGA-II** = MOFEA (Algorithm 1) with disjoint groups. The article says "a version of CCEA using NSGA-II" without pseudocode; the abstract ("the framework … also allows for the creation of distinct subpopulations as in CCEA") and the shared settings support this reading. Alternative: classic CCEA (Potter & De Jong) without Compete / Share.
- **Compete** (article vs thesis, decided together: article): 2 candidates per (variable, subpopulation), $n''$ and $X$ with bit $i$ replaced, with $X$ a random global solution drawn for every variable (Algorithm 1). The thesis (Algorithm 3.1) adds a random member of $N''$ and uses $X = G_S$, the subpopulation's own context.
- **Share** (article silent → thesis): contexts drawn without replacement (restart when the global set is smaller than the number of subpopulations); subpopulation re-evaluated with its new context before its worst individual is replaced.
- **Groups**: contiguous blocks of 100 or 200 items. Not given ("static, pre-defined factor architectures"). With our left-to-right decoder, the position of a group decides how often its bits are dropped. Alternative: a fixed random partition.
- **Individuals per subpopulation ($n$) and generations per call (`it`)**: not given; arguments. Main runs: the value chosen in Task 11 (literal reading of "the found hyperparameters were used": 500 / 100).
- **Per-bit mutation probability** in a subpopulation: $1/L$ (1 / chromosome length, as $1/D$ in Step 5).
- **Select best**: NSGA-II's criterion ("criteria of the chosen MOEA") → largest crowding distance in $N''_j$ (all rank 1); ties → first (always a boundary point).
- **Select worst**: highest rank, then smallest crowding, on the re-evaluated subpopulation.
- **Global set and archive**: distinct by objective vector (10 decimals), one genotype kept per vector. Initial global set: one random solution; initial archive: empty; initial subpopulations: random bits.
- **What is scored**: the archive for CC (Algorithm 1 returns $N$), the final population for NSGA-II (Step 5). Asymmetric, as in the article (Article-ambiguities #31).
- **Budget**: not equalised (≈ 200× NSGA-II's evaluations for CC-100 with the literal settings); HV also plotted against evaluations.

## Report
*(draft by Claude, 2026-11-25, from `step6.py` on seed 0; to validate)*
- Timing (Task 11, 2026-11-25, Claude): with `fitness_fast`, one sub-NSGA-II generation ≈ 60–130 ms alone (the decoder is ≈ 75 % of it; the CPU mixes fast and slow cores, so times vary). One CC-100 iteration on multi-3 = 167 s measured (with other jobs running), 65.4 s in a second measurement. With 14 processes in parallel: ≈ 65 ms per sub-generation per process, ≈ 200 sub-generations/s in total. Real mean time per CC-100 run (200-run batch, 14 processes): 13–27 min. Chosen (D1): `n` = 500, `it` = 100 (literal reading). Evaluations per run: NSGA-II 50 500; CC-100 10 145 001 (201×); CC-200 5 092 501 (101×).

| Problem | Algorithm | non-dom. points | Table III | HV ± SE | spread | evaluations | time |
|---|---|---|---|---|---|---|---|
| balanced-3 | NSGA-II | 494 | 166 | 0.0965 ± 0.0005 | 1.100 | 50 500 | 0.1 min |
| | CC-100 | 666 | 482 | 0.0761 ± 0.0005 | 1.143 | 10 145 001 | 15.8 min |
| | CC-200 | 540 | 156 | 0.1908 ± 0.0020 | 2.019 | 5 092 501 | 6.7 min |
| balanced-5 | NSGA-II | 497 | 519 | 0.0288 ± 0.0002 | 1.554 | 50 500 | 0.1 min |
| | CC-100 | 624 | 521 | 0.0136 ± 0.0001 | 1.321 | 10 145 001 | 26.0 min |
| | CC-200 | 474 | 476 | 0.0432 ± 0.0004 | 2.042 | 5 092 501 | 11.2 min |
| multi-3 | NSGA-II | 127 | 16 | 0.2347 ± 0.0001 | 0.083 | 50 500 | 0.1 min |
| | CC-100 | 80 | 21 | 0.3124 ± 0.0002 | 0.167 | 10 145 001 | 22.0 min |
| | CC-200 | 117 | 28 | 0.3470 ± 0.0003 | 0.223 | 5 092 501 | 9.9 min |
| multi-5 | NSGA-II | 493 | 38 | 0.0696 ± 0.0001 | 0.420 | 50 500 | 0.1 min |
| | CC-100 | 496 | 61 | 0.0769 ± 0.0001 | 0.374 | 10 145 001 | 27.8 min |
| | CC-200 | 487 | 53 | 0.0989 ± 0.0002 | 0.510 | 5 092 501 | 14.0 min |

- Debug run (Task 10): all checks True (no duplicates, non-dominated, feasible, objectives match, archive never gets worse).
- **Coverage (Task 14)**, "A covers x % of B":

  | | balanced-3 | balanced-5 | multi-3 | multi-5 |
  |---|---|---|---|---|
  | NSGA-II covers CC-100 / CC-200 | 99 % / 20 % | 100 % / 80 % | 0 % / 0 % | 0 % / 0 % |
  | CC-100 / CC-200 cover NSGA-II | 0 % / 64 % | 0 % / 0 % | 100 % / 100 % | 88 % / 100 % |
  | article: NSGA-II covers CC-100 / CC-200 | 83.5 % / 97.2 % | 99.2 % / 99.5 % | 100 % / 100 % | 100 % / 100 % |

  Close to the article for "NSGA-II covers CC" on balanced-5, and for CC-100 on balanced-3. **Reversed on the multi-knapsack**: our NSGA-II set is covered by both CC sets, the article's NSGA-II covers both CC sets.
- **HV against evaluations (Task 15a)**: at NSGA-II's budget (50 500 evaluations) CC has **not finished its first iteration** (first point at 254 501 evaluations for CC-200, 507 001 for CC-100). At that first point, CC's HV is below NSGA-II's final HV on all 4 problems. Final ranking (seed 0): balanced CC-200 > NSGA-II > CC-100; multi CC-200 > CC-100 > NSGA-II. Article: CC-100 > CC-200 everywhere, NSGA-II first on balanced-5 and the multi-knapsack. Ours agrees on 1 of the 12 pairs (NSGA-II > CC-100 on balanced-5). The 10-run comparison is in Step 8.
- **Global set size per iteration (Task 15b)**: it grows over the 20 iterations, from ≈ 10–70 to ≈ 300–500 (balanced, multi-5). On multi-3 it stays under ≈ 30 for the first 10 iterations, then reaches 80 (CC-100) / 117 (CC-200).
- **Decoder bias per group (Task 16)**: dropped fraction from group 0 to group 9 = 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.013. The prediction ("rises with the group index") holds only for the last group. The archive's genotypes are almost feasible as they are, and the decoder only trims a few of the last items.
- **Predictions of "What the results should teach you"**:
  - Cost 201× / 101×: ✓.
  - "More evaluations ≠ better": ✗ on the multi-knapsack (CC beats NSGA-II); on balanced only CC-100 is below NSGA-II.
  - "Small spread for CC": ✗ (CC-200 has the widest spread of the three on all 4 problems; CC-100 is close to NSGA-II, except on multi-3 where it is 2× wider).
  - Table III: same order of magnitude on balanced; on the multi-knapsack our sets are much larger (80–496 against 16–61).
  - CC-100 vs CC-200: see Step 8 (significantly different).
