# Step 7 — F-NSGA-II: the MOFEA framework with overlapping groups

> [!note] Status (2026-11-25): written by Claude so that I can focus on the presentation (to rewrite myself later)
> Code: `lib/mofea.py: linear_groups` (+ everything from Step 6), `step7.py`. Runs: `Step8-experiments/run_experiments.py` (seed 0 used here, decision D12). Every decision, with its basis: Multi-Objective Knapsack Problem/README.md, assumptions #38–39.

## Goal
**Where Step 6 left you.** `lib/mofea.py` contains the whole of Algorithm 1 (Optimise, Compete, Share, archive). With **disjoint** groups (contiguous blocks of 100 or 200 items) it is CC-NSGA-II. The cost is ≈ 100–200× NSGA-II's evaluations, because every subpopulation reuses the NSGA-II settings (500 individuals, 100 generations per call).

**The article's proposal.** The same framework with **overlapping** groups: "a 20 % overlap for F-NSGA-II, i.e. 20 variables and 40 variables overlap for each subpopulation of size 100 and 200" (Sec. V.C). An item in two groups is optimised by two subpopulations, each with a different context, and Compete gets candidates from both. The article's argument (Sec. IV): "if a single decision variable is represented by two subpopulations, each population is able to explore a different part of the space".

**What Step 7 does.**
1. Writes the overlapping groups (one function: nothing else in `mofea.py` changes, because `compete` already loops over every group containing an item).
2. Runs F-100 and F-200 on the 4 problems.
3. Compares them with NSGA-II, CC-100 and CC-200 (seed 0; the 10-run comparison is Step 8).

## What the results should teach you
Each point is something to **check** on your output (article values; your instance is different, so compare **rankings**, not numbers).
- **F has the best HV on 3 of the 4 problems** (Table I): balanced-3, multi-3, multi-5. On balanced-5, no significant difference (and NSGA-II is the highest there: 12.01 against 11.92 / 11.97).
- **F's spread lies between NSGA-II's and CC's** (Table II): NSGA-II always widest (30–38), CC narrowest (4–13), F in between (10–33).
- **F contributes most to the union front** (Table IV): multi-3 100 % (F-100), multi-5 98.67 % (F-100); on the balanced problems the contributions are shared (F-200 44 %, CC-100 43 % on balanced-3).
- **On the multi-knapsack the coverage is "binary"** (Tables VII–VIII): F-100 covers 100 % of everything; NSGA-II covers 100 % of the CC sets and 0 % of the F sets.
- **Front sizes go in opposite directions on the two problem types** (Table III): F has the **largest** sets on balanced (642 / 698 and 1334 / 1383) and the **smallest** on multi (8 / 5 and 14 / 9).
- **F costs more than CC**: 13 groups instead of 10 (F-100), 6 instead of 5 (F-200), so 1.3× and 1.2× CC's evaluations, and still no equal-budget comparison in the article.

## Theory (what you need)

### Linear grouping with overlap (thesis §5.2.1)
The article gives only the overlap size. The thesis defines **linear grouping** (§5.2.1, DTLZ chapter): "Linear grouping divides variables into groups based on their position in the variable space … To extend this to the case of overlapping groups, a parameter offset size is provided. For example, if the offset equals 5, the groups become: g0 = {x0 … x9}, g1 = {x5 … x14}, g2 = {x10 … x19}, etc." The thesis uses the same approach for F-NSGA2 in Ch. 7 ("linear grouping approach, where each group/factor has a size of 10 cells with 5 overlapping cells").

So group $k$ starts at $k \cdot \text{offset}$, with **offset = group size − overlap**:

```
F-200 (offset 160):  0 ─────── 199
                          160 ─────── 359
                                   320 ─────── 519   …   800 ─────── 999      6 groups of 200
F-100 (offset 80):   0 ── 99
                       80 ── 179  …  880 ── 979
                                           960 ─ 999                          13 groups, the last one has 40 items
```

| | groups | items in 2 groups | Σ group sizes | Compete candidates / iteration |
|---|---|---|---|---|
| CC-100 | 10 × 100 | 0 | 1000 | 2000 |
| F-100 | 12 × 100 + 1 × 40 | 12 × 20 = 240 | 1240 | 2480 |
| CC-200 | 5 × 200 | 0 | 1000 | 2000 |
| F-200 | 6 × 200 | 5 × 40 = 200 | 1200 | 2400 |

**The end of the range is not stated anywhere** (article or thesis). With offset 80, the 13th group starts at 960 and only 40 items remain. Options: keep it short (960–999), shift it (900–999, overlap 80 with the previous group), wrap around (960–999 + 0–59). **Our choice: keep it short** (D3), the plain reading of "start every offset, stop at the last variable". Its per-bit mutation is 1/40 (D4).

### Compete with two groups per item
For an item $i$ in groups $j_1$ and $j_2$ (Algorithm 1, lines 7–12):

```
X ← copy of a random global solution
j1:  N' ← N' ∪ {best[j1]};   X[i] ← best[j1][i];   N' ← N' ∪ {X}
j2:  N' ← N' ∪ {best[j2]};   X[i] ← best[j2][i];   N' ← N' ∪ {X}      (the same X, modified again)
```

That is why Step 6's `compete` appends `X.copy()`: without the copy, the second `X[i] ← …` would also change the row already stored for $j_1$.
The two subpopulations have **different contexts** (Share gives each a different global solution), so $best[j_1]$ and $best[j_2]$ are full solutions from different regions of the objective space.

### Cost
$S$ groups, $n$ individuals, `it` generations, $T$ iterations: init $Sn + 1$; per iteration $S\,n\,it + 2\sum_j |s_j| + S\,n$.

| | evaluations per run | × NSGA-II (50 500) | sub-generations per run |
|---|---|---|---|
| CC-100 | 10 145 001 | 201 | 20 000 |
| F-100 | 13 186 101 | 261 | 26 000 |
| CC-200 | 5 092 501 | 101 | 10 000 |
| F-200 | 6 111 001 | 121 | 12 000 |

## Tasks (for the rewrite)
**A. `lib/mofea.py`**
1. **`linear_groups(n_items, group_size, overlap)`** → list of index arrays: group $k$ = items $k \cdot \text{offset} \dots k \cdot \text{offset} + \text{group\_size} - 1$, stop once a group reaches the last item (the last group may be shorter). `overlap = 0` must give `contiguous_groups`.
2. **Per-bit mutation 1 / len(group)** for each group, inside `run_mofea` (`dict(settings["sub"], mutation_bit_prob=1 / len(group))`).

**B. `step7.py`**

3. Print, for F-100 and F-200: number of groups, sizes, first / second / last group, items in 1 and in 2 groups, candidates and evaluations per run. Bar picture of the groups.
4. Debug run: `DEV_MOFEA_SETTINGS`, F-100, multi-3, the Step 6 checks.
5. Load seed 0 of the 5 algorithms (made by Step 8's runner).
6. Main table: non-dominated points, HV, spread, evaluations, time, next to Tables I–III.
7. Coverage matrix of seed 0 next to Tables V–VIII (row covers x % of column).
8. Plots: HV against evaluations (log x), global set size per iteration.

## Checks
- `linear_groups(1000, 100, 20)`: 13 groups, the second starts at 80, the last is 960–999 (40 items), consecutive groups share exactly 20 items, every item in at least one group. `(1000, 200, 40)`: 6 groups of 200, ends at 999, consecutive groups share 40. `overlap = 0` → `contiguous_groups`. (All checked by Claude, 2026-11-25.)
- `run_sub_nsga2` on the short group (40 bits): returns $n$ individuals of 40 bits; outside the group every column equals the context (checked).
- Regression (Claude): 10 items, groups 0–4, 4–8, 8–9: the archive never gets worse; after 300 iterations every archive point is on the true front (5/5 runs, 12/12 found in 4/5).
- Debug run: same checks as Step 6.

## Assumptions (in the project table)
- **#38 Overlap arrangement**: linear grouping, offset = group size − overlap (80 / 160). Basis: thesis §5.2.1 (definition) and Ch. 7 (used for F-NSGA2); the article gives only the overlap size.
- **#39 Short last group**: F-100's 13th group = 960–999 (40 items), per-bit mutation 1/40. Basis: not stated anywhere; plain reading of linear grouping.
- All the Step 6 assumptions (#27–37) apply unchanged.

## Report
*(draft by Claude, 2026-11-25, from `step7.py` on seed 0; to validate)*
- Groups: F-100 13 groups (sizes 100 and one of 40, 240 items in 2 groups), F-200 6 groups of 200 (200 items in 2 groups). Evaluations per run 13 186 101 / 6 111 001, as computed in Theory. Debug run: all checks True.
- **Main table (seed 0)**, the F rows (NSGA-II and CC rows: Step 6 Report):

  | Problem | Algorithm | non-dom. points | Table III | HV | spread | time |
  |---|---|---|---|---|---|---|
  | balanced-3 | F-100 | 794 | 642 | 0.0599 | 0.986 | 19.2 min |
  | | F-200 | 513 | 698 | 0.1307 | 1.532 | 8.1 min |
  | balanced-5 | F-100 | 705 | 1334 | 0.0109 | 1.202 | 31.8 min |
  | | F-200 | 775 | 1383 | 0.0386 | 1.931 | 13.2 min |
  | multi-3 | F-100 | 69 | 8 | 0.3084 | 0.173 | 30.2 min |
  | | F-200 | 136 | 5 | 0.3438 | 0.215 | 12.9 min |
  | multi-5 | F-100 | 364 | 14 | 0.0743 | 0.416 | 36.4 min |
  | | F-200 | 668 | 9 | 0.0942 | 0.533 | 16.9 min |

- **HV order of the 5 algorithms (seed 0)**: CC-200 > F-200 > … > CC-100 > F-100 on all 4 problems (NSGA-II 3rd on balanced, last on the multi-knapsack). So the **group size** sorts the algorithms (200 above 100), and at the same group size **CC ≥ F**. Article: F-100 first on balanced-3 and on the multi-knapsack, CC-200 last on all 4.
- **Coverage (seed 0) vs Tables V–VIII**: on the multi-knapsack, CC-200 covers 100 % of NSGA-II, CC-100 and F-100 on multi-3 (86–100 % on multi-5), and 67 % / 24 % of F-200. F-100 covers mainly NSGA-II (100 % / 52 %; at most 14 % of the others). NSGA-II covers 0 % of every set. Article: F-100 covers 100 % of everything, and NSGA-II covers 100 % of the CC sets. On balanced, NSGA-II covers ≈ 99 % of CC-100 and F-100, and CC-200 covers 100 % of CC-100 and F-100 on balanced-3.
- **HV against evaluations**: at the same group size, the F curve lies **to the right** of the CC curve: similar HV levels, reached with ≈ 1.2–1.3× more evaluations (F has more groups). The overlap costs evaluations without a clear HV gain (over 10 runs, only F-100 > CC-100 on balanced-5 is significant: Step 8).
- **Agreement with the article's rankings**: low (seed 0 here; 10-run numbers in Step 8: 30–60 % of the HV pairs ordered as in the article, where 50 % = chance).
- **Predictions of "What the results should teach you"**:
  - F best HV on 3 of 4: ✗ (CC-200 first and F-200 second on all 4).
  - F's spread between NSGA-II's and CC's: ✗ (the 200-groups are widest, the order follows the group size).
  - F contributes most to the union front: ✗ (Step 8).
  - Coverage "binary" on the multi-knapsack: partly (many 0 % / 100 % entries), but with CC-200 / F-200 on top and NSGA-II at the bottom.
  - Front sizes (balanced largest, multi smallest for F): ✓ for F-100 on the multi-knapsack (smallest), ✗ for F-200 (largest on multi-3 and multi-5).
  - F costs more than CC: ✓, 1.30× (F-100) and 1.20× (F-200) CC's evaluations; mean time per run (10 runs) 1.29–1.35× and 1.20–1.22×.
