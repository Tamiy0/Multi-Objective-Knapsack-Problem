# Step 8 — Experiments: 10 runs, the article's tables, statistics, comparison

> [!note] Status (2026-11-25): written by Claude so that I can focus on the presentation (to rewrite myself later)
> Code: `run_experiments.py` (all the runs, in parallel, terminal), `step8.py` (analysis, `# %%` cells), `lib/experiment.py` (settings, one run → one file, scoring), `lib/article_values.py` (the article's Tables I–VIII). Every decision, with its basis: Multi-Objective Knapsack Problem/README.md, assumptions #40–45.

## Goal
**Where Steps 6–7 left you.** The 5 algorithms of the article run on the 4 problems: NSGA-II (Step 5), CC-100 / CC-200 (MOFEA, disjoint groups, Step 6), F-100 / F-200 (MOFEA, 20 % overlap, Step 7). Steps 6–7 look at **one run** (seed 0).

**What the article does with them** (Sec. VI): "We ran each algorithm ten times on each of the problem sets and averaged the hypervolume and spread indicator results, as well as the size of the non-dominated population … we performed an ANOVA test with α = 5 %, followed by a paired t-test with p = 0.05". Coverage: "we randomly pick a single representative run of each algorithm … we perform this process 5 times and average".

**What Step 8 does.** The same protocol: 10 runs × 5 algorithms × 4 problems = 200 runs, our Tables I–VIII next to the article's, the statistical tests, Fig. 2, HV against evaluations, and the comparison (which hypotheses we confirm, where we differ, and why).

## What the results should teach you
The article's claims, to check one by one on our tables (**rankings** only: the article's scales are unknown, assumption #25).
- **Hypothesis 1 (HV)**: "can only be confirmed for three of the four problems": F best on balanced-3, multi-3, multi-5; "no statistically significant differences" on balanced-5.
- **Hypothesis 2 (spread)**: rejected, "single-population NSGA-II has a higher spread indicator for each of them", and the spread differences are "largely statistically significant".
- **Hypothesis 3 (contribution to the union front)**: confirmed, "F-NSGA-II contributes a larger percentage to each problem's combined Pareto front".
- **CC-100 vs CC-200**: "not found to be significantly different from each other in the majority of cases, with the exception of the 3 objective single knapsack". F-100 vs F-200: "significantly different from each other and the results of the other algorithms in most cases".
- **Not posed by the article, but in its tables**: CC is **worse than NSGA-II** on 3 of 4 problems (HV) with ≈ 100–200× its evaluations. Our HV-against-evaluations plot shows what each algorithm has reached at **the same cost**.
- **Variance between runs**: with 10 runs, a difference is significant only if it is large compared with the run-to-run spread. Look at the std next to every mean before reading a ranking.

## Theory (what you need)

### Protocol
| | Choice | Basis |
|---|---|---|
| runs | seeds 0–9, `np.random.default_rng(seed)`, the **same seeds for every algorithm** (pairs for the t-test) | D5, Ambiguities #34 |
| instance | one per problem (seed 42), the same for all 200 runs | Step 5 (#17) |
| settings | NSGA-II: Step 5. MOFEA: 20 iterations, n = 500, it = 100 (literal reading) | D1 |
| scored set | NSGA-II: final population; CC / F: the archive | D6, Algorithm 1 |
| HV | Monte Carlo, 10 000 samples, normalised objectives, ref = (1, …, 1), generator `default_rng(0)` for every call | D7, Step 5 |

### One-way ANOVA (are the 5 means different?)
For one problem and one metric: $k = 5$ groups (algorithms) of $r = 10$ values. $H_0$: the 5 means are equal.
$$F = \frac{\text{between-group variance}}{\text{within-group variance}} = \frac{\sum_a r(\bar x_a - \bar x)^2 / (k - 1)}{\sum_a \sum_s (x_{a,s} - \bar x_a)^2 / (k(r - 1))}$$
Under $H_0$ (normal values, equal variances), $F \sim F(k - 1, k(r - 1)) = F(4, 45)$. Small p-value → at least one mean differs. `scipy.stats.f_oneway(*samples)` returns $(F, p)$.

### Paired t-test (is the best algorithm different from this one?)
For runs with the same seed, the differences $d_s = x_{\text{best}, s} - x_{a, s}$ ($s = 0 \dots 9$). $H_0$: mean difference 0.
$$t = \frac{\bar d}{s_d / \sqrt r} \sim t(r - 1) = t(9)$$
Pairing by seed removes the part of the variance shared by the two runs (same seed = same initial random draws: CC and F also start from the same random X). `scipy.stats.ttest_rel(a, b)` returns $(t, p)$, two-sided.
**Our reading** (D8, the article doesn't say which pairs or how "underlined" is decided): the t-tests are done only if the ANOVA is significant, between the algorithm with the best mean and each of the other 4, at 5 %, with no correction for multiple tests.

### Coverage and contribution (Tables IV–VIII)
5 repetitions (article; the thesis says 10). In each one, for each problem, one random seed per algorithm (`default_rng(0)`, so the choice is reproducible), then the 5 × 5 coverage matrix (cell [row a, column b] = fraction of b's points weakly dominated by a's points, assumption #12) and each algorithm's share of the union front (#13). Average over the 5 repetitions.

### Running 200 runs: in parallel, saved one by one
- The runs are independent, so they run **in parallel**, one per process (`multiprocessing.Pool`). With 14 processes: ≈ 200 sub-generations/s in total (measured), and the 200 runs total 2.72 M sub-generations → **≈ 4–5 h**. With 8 processes (keeps the PC usable): ≈ 6–8 h.
- Each process is limited to one thread (`OMP_NUM_THREADS=1`…), otherwise numpy's own threads would compete for the same cores.
- On Windows a process pool needs a real script with `if __name__ == "__main__":`. That's why `run_experiments.py` is run from a terminal, not from the Interactive Window.
- Each finished run is saved immediately (`pickle`, written to a `.tmp` file and then renamed, so a crash never leaves a broken file). A run that is already saved is skipped, so the script can be stopped and started again.
- Order: seed 0 first (Steps 6–7 need only seed 0), and within a seed the longest runs first.

## How to run
```
cd "Multi-Objective Knapsack Problem/Step8-experiments"
python run_experiments.py --workers 14             # everything (≈ 4–5 h), results/ + results/log.txt
python run_experiments.py --seeds 0 --workers 14   # only seed 0 (≈ 40 min): enough for step6.py / step7.py
python run_experiments.py --dev --workers 4        # tiny settings, results-dev/ (test of the pipeline, ≈ 1 min)
```
Keep the PC plugged in and prevent sleep while it runs. Then open `step8.py` in the Interactive Window and run the cells. The statistics cell needs `scipy` (`pip install scipy`).

## Tasks (for the rewrite)
1. `run_one(algorithm, problem, seed)`: one run → dict (scored set, its objectives, history, evaluations, sizes, time, settings); `save_result` / `load_result` with `pickle`.
2. `run_experiments.py`: list the missing runs, run them with `Pool(workers).imap_unordered`, save each one, log progress.
3. `step8.py`, scoring: for every run, number of non-dominated points, HV ± SE, spread.
4. Tables I–III: mean ± std over the 10 runs, rank, next to the article's value and rank.
5. Ranking agreement: for each (metric, problem), the fraction of the 10 pairs of algorithms ordered as in the article.
6. ANOVA + paired t-tests (D8).
7. Coverage Tables V–VIII and Table IV (D9).
8. Fig. 2: 3-D scatter of the 3-objective fronts (the runs of the first coverage repetition: D11).
9. HV against evaluations: mean ± std over the 10 runs, log x-axis.
10. Cost: evaluations (× NSGA-II) and mean time per run.

## Checks
- Pipeline test (Claude, 2026-11-25): `--dev` with 2 seeds, 40 runs in 0.6 min; every cell of `step8.py` (except the statistics: scipy not installed) runs and prints/plots.
- 200 files in `results/` after the full run; `step8.py` prints "0 missing".
- Every coverage matrix entry in [0, 100]; Table IV columns sum to ≥ 100 % (a point found by two algorithms counts for both, #13).
- NSGA-II seed 0 = the Step 5 run (same settings, same seed, `fitness_fast` gives the same ranks).

## Assumptions (in the project table)
- **#40 Seeds**: 0–9, the same seeds for every algorithm, one instance. Basis: not stated (Ambiguities #34).
- **#41 Statistics**: ANOVA per (problem, metric) on HV and spread; if significant, paired t-tests (pairs = seed) best vs each other, 5 %, no correction. Basis: article (vague: "ANOVA … followed by a paired t-test"), Ambiguities #35–36.
- **#42 Coverage runs**: 5 repetitions, one random run per algorithm and per problem, generator seed 0. Basis: article ("5 times"); the thesis says 10 (Ambiguities #37, article kept).
- **#43 Table III**: mean number of distinct non-dominated points of the scored set over the 10 runs (archive for CC / F, final population for NSGA-II).
- **#44 Fig. 2**: the runs picked in the first coverage repetition. Basis: article ("a randomly selected run of each of the algorithms").
- **#45 Settings**: literal reading n = 500, it = 100 (D1), no reduced budget.
- **#46 HV generator**: `default_rng(0)` for every HV call. Why: reproducible values, independent of the scoring order (the Monte Carlo noise stays, see the SE).
- **#47 Coverage picks**: drawn separately for each problem. Why: one table per problem, so one random choice per table; one unlucky seed can't weigh on all four tables.
- **#48 Ranking agreement**: fraction of the 10 algorithm pairs ordered as in the article. Why: only orders are comparable (unknown scales), and a pair count tolerates small swaps. Equals $(1 + \tau)/2$ with Kendall's τ.

> [!note] The underlines of Tables I–II (screenshot `Multi-Objective Knapsack Problem/article's tables.png`; the text extraction loses them)
> Table I (HV): underlined = NSGA-II on multi-3 and multi-5; F-100 on balanced-3, multi-3, multi-5; F-200 on balanced-3 and multi-3. **No CC value is underlined**, and on balanced-3 CC-100 (12.24) is not underlined although it is above F-200 (12.22). Table II (spread): every NSGA-II, F-100 and F-200 value is underlined, no CC value.
> So "underlined" is **not** "the best, significantly better than the others". The pattern suggests "significantly different from CC-NSGA-II", but the article never says it (Ambiguities #36).

## Report
*(draft by Claude, 2026-11-25, from `step8.py` on the 200 runs; to validate)*

Runs: 200 / 200, one session of 3.48 h with 14 processes (`results/log.txt`). `step8.py`: "200 runs loaded, 0 missing".

**Table I, HV**: ours = mean ± std over the 10 runs (normalised, ref = 1), rank 1 = best.

| Problem | | NSGA-II | CC-100 | CC-200 | F-100 | F-200 |
|---|---|---|---|---|---|---|
| balanced-3 | HV ours (rank) | 0.0856 ± 0.0080 (4) | 0.0836 ± 0.0142 (5) | 0.1605 ± 0.0257 (2) | 0.0935 ± 0.0230 (3) | **0.1621 ± 0.0325 (1)** |
| | HV article (rank) | 12.18 (4) | 12.24 (2) | 9.42 (5) | 12.28 (1) | 12.22 (3) |
| balanced-5 | HV ours | 0.0251 ± 0.0040 (3) | 0.0156 ± 0.0060 (5) | 0.0477 ± 0.0167 (2) | 0.0202 ± 0.0096 (4) | **0.0522 ± 0.0184 (1)** |
| | HV article | 12.01 (1) | 10.87 (4) | 10.40 (5) | 11.92 (3) | 11.97 (2) |
| multi-3 | HV ours | 0.2366 ± 0.0043 (5) | 0.3190 ± 0.0050 (3) | 0.3374 ± 0.0068 (2) | 0.3141 ± 0.0057 (4) | **0.3386 ± 0.0058 (1)** |
| | HV article | 20.99 (3) | 17.30 (4) | 15.99 (5) | 23.09 (1) | 22.72 (2) |
| multi-5 | HV ours | 0.0697 ± 0.0016 (5) | 0.0778 ± 0.0039 (3) | **0.0973 ± 0.0089 (1)** | 0.0748 ± 0.0030 (4) | 0.0940 ± 0.0036 (2) |
| | HV article | 34.16 (3) | 28.76 (4) | 28.31 (5) | 39.63 (1) | 38.56 (2) |

**Spread ranks**, ours (article): balanced-3 NSGA-II 5 (1), CC-100 4 (4), CC-200 2 (5), F-100 3 (3), F-200 1 (2); balanced-5 4 (1), 5 (5), 2 (4), 3 (3), 1 (2); multi-3 5 (1), 3 (4), 2 (5), 4 (2), 1 (3); multi-5 3 (1), 5 (4), 2 (5), 4 (2), 1 (3).

**Pairs ordered as in the article** (#48; 50 % = chance): HV 40 / 60 / 40 / 30 %, spread 40 / 60 / 20 / 50 %, size 90 / 70 / 60 / 10 % (balanced-3 / balanced-5 / multi-3 / multi-5). **Our HV and spread rankings are unrelated to the article's.**

- **The main pattern: group size, not overlap.** On every problem the two algorithms with 200-variable groups (CC-200, F-200) are on top, and they are **never significantly different from each other** (HV p = 0.92 / 0.62 / 0.68 / 0.33; spread p = 0.89 / 0.56 / 0.49 / 0.32). They are significantly better than NSGA-II, CC-100 and F-100 on all 4 problems (HV and spread, except the spread on multi-3, where CC-200 and F-200 tie CC-100 and F-100).
- **Statistics (D8)**: ANOVA p < 10⁻⁸ for every (problem, metric). Best mean: F-200 (HV on balanced-3, balanced-5, multi-3; spread everywhere), CC-200 (HV on multi-5).
- **Hypothesis 1 (HV, F better)**: article: confirmed on 3 of 4 problems (F-100 first), no significant difference on balanced-5. Ours: **F > NSGA-II** holds for F-200 on all 4 problems (p ≤ 1.1·10⁻³, balanced-5 included) and for F-100 on the multi-knapsack (on balanced F-100 vs NSGA-II is not significant). **F > CC is not confirmed**: at the same group size the overlap makes no significant difference (F-200 vs CC-200 ×4; F-100 vs CC-100: only balanced-5 is significant, p = 0.030).
- **Hypothesis 2 (spread)**: article: rejected, NSGA-II widest everywhere. Ours: the opposite. NSGA-II is the narrowest or nearly (ranks 5 / 4 / 5 / 3), and F-200 is the widest everywhere, significantly wider than NSGA-II (p ≤ 1.2·10⁻⁴) but tied with CC-200. So in ours H2 holds for F-200 against NSGA-II, not against CC-200. F-100 vs NSGA-II is mixed: wider on balanced-3 and multi-3, not significant on balanced-5, narrower on multi-5.
- **Hypothesis 3 (contribution, Table IV)**: article: confirmed (F-100 ≈ 100 % on the multi-knapsack). Ours: **not confirmed**.

  | % of the union front | balanced-3 | balanced-5 | multi-3 | multi-5 |
  |---|---|---|---|---|
  | NSGA-II | 34.35 | **50.69** | 0.00 | 0.00 |
  | CC-100 / CC-200 | 0.05 / **43.24** | 0.03 / 26.00 | 0.06 / **63.79** | 3.11 / **48.35** |
  | F-100 / F-200 | 0.06 / 22.29 | 0.02 / 23.25 | 2.02 / 34.14 | 0.77 / 47.77 |
  | article F-100 / F-200 | 12.20 / 44.47 | 32.85 / 24.26 | 100.00 / 0.00 | 98.67 / 1.13 |

  F-100 contributes ≈ 0 % everywhere. CC-200 contributes the most on 3 problems (on multi-5 F-200 is level with it), and NSGA-II on balanced-5.
- **CC-100 vs CC-200**: article: "not significantly different in the majority of cases" (except balanced-3). Ours: **significantly different on all 4 for HV** (p ≤ 2.5·10⁻⁴, CC-200 better), and on 3 of 4 for spread (not multi-3). Disagrees.
- **F-100 vs F-200**: significantly different on all 4 for HV (p ≤ 1.7·10⁻⁴) and on 3 of 4 for spread (multi-3 p = 0.089). Agrees with "significantly different in most cases", but in the **opposite direction**: F-200 better in ours, F-100 better in the article (HV on 3 of 4).
- **All-pairs p-values vs the underlines (#36)**: our HV results form two groups, {CC-200, F-200} above {NSGA-II, CC-100, F-100}. Every pair across the two groups is significant; inside the top group nothing is. On the multi-knapsack NSGA-II is significantly below everything. Our CC values fall in both groups, so the article's pattern (no CC value ever underlined) can't appear in ours under any reading.
- **Table III (size)**: balanced: same order of magnitude (484–832 points against 156–1383), and F has the largest sets in both (ranks agree on 90 % / 70 % of the pairs). Multi-knapsack: ours are **much larger** (95–561 against 5–61). NSGA-II on multi-5 keeps 495 of its 500 individuals non-dominated (5 objectives).
- **Coverage (Tables V–VIII)**: multi-knapsack: NSGA-II covers 0–8 % of every set. CC-200 covers 89–100 % of NSGA-II, CC-100 and F-100, and 43–45 % of F-200; F-200 covers 84–100 % of the first three and 6–21 % of CC-200. Article: F-100 covers 100 % of everything, NSGA-II covers 100 % of the CC sets. Balanced: NSGA-II covers 98–100 % of CC-100 and 84–99 % of F-100 (article: 83–99 % / 28–96 %).
- **At equal cost (HV against evaluations)**: MOFEA's first point (after one iteration) is at 2.5–6.6 × 10⁵ evaluations, 5–13× NSGA-II's whole budget, and its HV there is **below NSGA-II's final HV on all 4 problems**. Read on the plot: CC-200 / F-200 pass NSGA-II's final HV only after ≈ 0.7–3 × 10⁶ evaluations (14–60× NSGA-II's budget). CC-100 / F-100 pass it after ≈ 1.5–7 × 10⁶ on the multi-knapsack, and on balanced they end at NSGA-II's level (only F-100 on balanced-3 ends above it). At the same group size the F curve is the CC curve shifted to the right (≈ 1.2–1.3× more evaluations). **Every MOFEA win in our tables is bought with 100–260× NSGA-II's evaluations.**
- **Cost**: evaluations 201× (CC-100), 101× (CC-200), 261× (F-100), 121× (F-200). Mean time per run 13–35 min against 0.1–0.2 min for NSGA-II.

**Differences with the article and possible reasons** (hypotheses; only reason 1 checked, see below; numbers = Article-ambiguities):
1. **Group size dominates, overlap does nothing.** Possible cause, Compete (#31): in Algorithm 1 (article), and also in the thesis' Algorithm 3.1, every candidate is either $best[j]$ (its context with group $j$ re-optimised) or a global solution with **one** bit changed. No candidate combines the improvements of two groups. So in one iteration a solution can be re-optimised on one group only: over 20 iterations, about 20 × 100 bits for CC-100 / F-100 against 20 × 200 for CC-200 / F-200. The overlap adds groups (and evaluations) but not this reach. That fits 200 > 100, F ≈ CC at the same group size, and the F curves to the right of the CC curves. (The original single-objective FEA builds one global solution variable by variable from all the subpopulations, so it does combine groups.) The article finds the reverse (F > CC, CC-100 > CC-200), so its implementation must differ somewhere the text doesn't show.
   **Check (Claude, 2026-11-26, saved runs only):** if "reach" is the cause, the 200-groups after **10** iterations (10 × 200 = 2000 bit positions) should match the 100-groups after **20** (20 × 100 = 2000). HV, mean ± std over the 10 runs, paired t-test by seed:

   | | balanced-3 | balanced-5 | multi-3 | multi-5 |
   |---|---|---|---|---|
   | CC-200 after 10 it. (2.55 M ev.) | 0.1069 ± 0.0300 | 0.0265 ± 0.0117 | 0.3252 ± 0.0085 | 0.0808 ± 0.0056 |
   | CC-100 after 20 it. (10.14 M ev.) | 0.0836 ± 0.0142 | 0.0156 ± 0.0060 | 0.3190 ± 0.0050 | 0.0778 ± 0.0039 |
   | p | 0.05 | 0.01 | 0.15 | 0.02 |
   | *CC-200 after 20 it.* | *0.1605* | *0.0477* | *0.3374* | *0.0973* |
   | F-200 after 10 it. (3.05 M ev.) | 0.1091 ± 0.0238 | 0.0233 ± 0.0120 | 0.3202 ± 0.0074 | 0.0804 ± 0.0027 |
   | F-100 after 20 it. (13.18 M ev.) | 0.0935 ± 0.0230 | 0.0202 ± 0.0096 | 0.3141 ± 0.0057 | 0.0748 ± 0.0030 |
   | p | 0.05 | 0.44 | 0.01 | < 0.01 |
   | *F-200 after 20 it.* | *0.1621* | *0.0522* | *0.3386* | *0.0940* |

   At the same reach, **most of the gap disappears**: 66–90 % of the final gap (200-groups after 20 iterations − 100-groups after 20), although the 200-groups have used 4× fewer evaluations. A small advantage of the 200-groups remains (significant at 5 % in 4 of 8 cases, borderline p = 0.05 in 2). Reading: the reach per iteration explains **most** of the group-size effect, **not all** of it. This supports the hypothesis without proving it, since another mechanism could give the same numbers.
2. **NSGA-II last on the multi-knapsack.** Our MOFEA budget comes from the literal reading (500 individuals, 100 generations per call: #26, #28) and is 100–260× NSGA-II's. At equal cost NSGA-II is ahead. The article's NSGA-II beats CC on the multi-knapsack, which would fit a MOFEA budget much smaller than ours, but the article doesn't give it.
3. **Spread.** Our NSGA-II front stays narrow after 100 generations on 1000 variables (Step 5), and it is scored as one final population, while the MOFEA archive accumulates 20 iterations (#24, #31). The article's spread formula and scale are unknown (#23), and its NSGA-II count (519 > 500 individuals, #7) suggests it doesn't score the final population as we do.
4. **Table III on the multi-knapsack** (ours 5–60× larger): constraint handling (#8: with the decoder every genotype is feasible, so many trade-offs survive) and the scored set (#24).
5. **Instance** (#9, #10): one random instance per problem, different from the article's.
