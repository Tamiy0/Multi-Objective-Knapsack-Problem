# Multi-Objective Knapsack Problem: reproducing MOFEA (Peerlinck & Sheppard, 2022)

Project for the Evolutionary Computing course (Lucian Blaga University of Sibiu, 2026): understand an article, present it, and **reproduce its experiments** from scratch in Python (numpy, matplotlib, scipy for the statistics).

## The article
A. Peerlinck & J. Sheppard (2022), *Multi-Objective Factored Evolutionary Optimization and the Multi-Objective Knapsack Problem* ([PDF on the authors' site](https://www.cs.montana.edu/sheppard/pubs/cec-2022.pdf)).

- **Idea (MOFEA):** split the 1000 decision variables into **groups that overlap**. Each group is optimised by its own NSGA-II subpopulation; the subpopulations are then merged through *compete* (build the best global solutions) and *share* (give each subpopulation the current global solutions as context).
- **Algorithms compared (5):** NSGA-II alone; CC-NSGA-II with disjoint groups of 100 or 200 variables (CC-100, CC-200); F-NSGA-II (= MOFEA) with groups of 100 or 200 variables and 20 % overlap (F-100, F-200).
- **Problems (4), 1000 items each:** the multi-knapsack of Zitzler & Thiele with 3 and 5 knapsacks (multi-3, multi-5), and the balanced single knapsack with 3 and 5 objectives (balanced-3, balanced-5). Item values and weights drawn uniformly at random.
- **Measures:** hypervolume (HV), spread, coverage between algorithms, contribution to the union front; 10 runs per algorithm, ANOVA + paired t-tests.
- **Claims (3 hypotheses):** F-NSGA-II gives the best HV, the best spread, and the largest share of the union front.

## What was done
1. Everything built from scratch, one step at a time (table below): Pareto front by brute force → naive MOEA → NSGA-II → metrics → the article's 4 problems → CC-NSGA-II → F-NSGA-II.
2. The article's full protocol: 10 seeds × 5 algorithms × 4 problems = **200 runs** (3.5 h on 14 processes), the article's Tables I–VIII rebuilt next to ours, ANOVA + paired t-tests, Fig. 2, and HV plotted against the number of evaluations.
3. Every point the article leaves open or gets wrong, written down with the choice made and its basis: [assumptions #1–49](#assumptions--deviations-from-the-article) below, and the 37 points of [Article-ambiguities.md](Article-ambiguities.md).

## Main results
Full numbers and discussion: the Report at the bottom of [Step8-experiments/README.md](Step8-experiments/README.md).

- **Group size decides, not overlap.** CC-200 and F-200 are the best on all 4 problems and are never significantly different from each other. At the same group size, the overlap brings no significant gain (one exception: F-100 > CC-100 on balanced-5, p = 0.03).
- **Hypotheses**, article vs ours:
  - H1 (F best HV): confirmed on 3 of 4 problems vs holds against NSGA-II (F-200 on all 4) but not against CC.
  - H2 (F best spread): rejected, NSGA-II widest vs the opposite: NSGA-II among the narrowest, F-200 the widest but tied with CC-200.
  - H3 (F contributes most to the union front): confirmed vs not confirmed: CC-200 contributes most, F-100 ≈ 0 %.
- **Agreement with the article:** the HV rankings agree on 30–60 % of the pairs of algorithms (50 % = chance). Only rankings can be compared, since the article's scales are unknown.
- **At equal cost, NSGA-II is ahead.** CC / F use 100–260× NSGA-II's evaluations; their wins in the tables are bought with this extra budget.
- **A likely cause, partly checked:** in *compete*, a solution is improved on only one group per iteration, so larger groups reach more variables, and overlap only adds evaluations. At equal reach (200-groups after 10 iterations vs 100-groups after 20), 66–90 % of the HV gap disappears.

## Repository layout
| Path | Content |
|---|---|
| [lib/](lib/) | the shared library: `problems.py` (the 4 problems, decoder), `nsga2.py`, `metrics.py` (HV, spread, coverage), `mofea.py` (CC and F), `experiment.py` (settings, one run, scoring), `article_values.py` (the article's tables) |
| `Step1-…` to `Step8-…` | one folder per step: `README.md` (goal, theory, tasks, checks, report), the script, its figures |
| [Step8-experiments/results/](Step8-experiments/results/) | the 200 saved runs (`.pkl`) + `log.txt`, so the analysis can be rerun without the 3.5 h of runs |
| [Presentation/](Presentation/) | slides (`Slides.md`, `Slides.pptx`), memo for questions, figure copies, raw outputs of the analysis |
| [Article-ambiguities.md](Article-ambiguities.md) | errors, contradictions and missing details of the article, with the thesis' input and our choice |
| [Summary.md](Summary.md) | summary of the article's introduction |
| [numpy-basics.md](numpy-basics.md) | numpy reminders used in the code |

## How to run
Python 3.12 with numpy, matplotlib and scipy. Scripts from Step 5 on are split into `# %%` cells (VS Code Interactive Window) and import `lib/` themselves.

- Steps 1–5: run `StepN-…/stepN.py`.
- All 200 runs (≈ 3.5–5 h, already saved in `results/`, so relaunching does nothing): `python run_experiments.py --workers 14` in `Step8-experiments/`. Options: `--seeds 0` (seed 0 only, enough for Steps 6–7), `--dev` (tiny settings, pipeline test in ≈ 1 min).
- Analysis: `Step6-cc-nsga2/step6.py`, `Step7-f-nsga2/step7.py` (read the seed-0 runs) and `Step8-experiments/step8.py` (all runs, ≈ 7 min).

## Steps

Each step is a small runnable project in its own folder `Step<N>-<name>/` with a `README.md` (goal + tasks + **what the results should teach me**). I write the code; Claude reviews. The next step's README is written once the previous step is done.

| Step | Semi-project | New idea | Article section | Est. hours | Status |
|---|---|---|---|---|---|
| 0 | Single-objective knapsack EA | — | — | — | ✅ (HW02) |
| 1 | Tiny bi-objective knapsack (10 items), brute force: true Pareto front | dominance, Pareto front | II.A | 2–3 | ✅ |
| 2 | Naive MOEA: HW02 EA with fitness = Pareto rank | non-dominated sorting | II.B | 3–4 | ✅ |
| 3 | Full NSGA-II (elitism + crowding distance), compared to the step 1 front | crowding distance | II.B, Fig. 1 | 4–6 | ✅ |
| 4 | Metrics: hypervolume, spread, coverage, tested on hand examples | scoring a front | V.D | 5–7 | ✅ |
| 5 | The article's problems: multi-knapsack (3, 5 obj.) and balanced knapsack (3, 5 obj.), 1000 items | problem definitions, constraint handling | V.B | 3–5 | ✅ |
| 6 | CC-NSGA-II: disjoint variable groups + shared global solution | cooperative co-evolution | II.C | 5–7 | Tasks 1–6 mine; rest by Claude (2026-11-25) |
| 7 | F-NSGA-II (MOFEA): overlapping groups + compete & share | Algorithm 1 | IV | 6–10 | by Claude (2026-11-25) |
| 8 | Experiments: 10 runs, tables, ANOVA + t-test, plots, comparison with the article | reproduction | V.C, VI, VII | 8–12 | by Claude (2026-11-25), 200 runs done, Reports of Steps 6–8 drafted (to validate) |

> [!note] Steps 6 (from Task 7) – 8 were written by Claude (2026-11-25) so that I can focus on the presentation; I'll rewrite them myself afterwards. Claude's code is marked `# Written by Claude`. Decisions D1–D14 were approved before coding; their basis is in the table below (#27–45).
| | **Total** | | | **≈ 36–54** | |

Hours = time spent working on the step (coding, debugging, review), not counting the computer running experiments in the background. Presentation slides are not included.

## Presentation outline
1. The problem: multi-objective optimisation and the Pareto front ← Step 1
2. NSGA-II ← Step 3
3. CC vs. F: disjoint vs. overlapping groups ← Steps 6–7
4. Problems, settings, metrics ← Steps 4–5
5. Results: mine vs. the article's ← Step 8
6. Differences and assumptions ← the table below

## Assumptions / deviations from the article
Things the article leaves unspecified or that I change. Each one is material for the "differences with the article" part of the presentation. Full list of the article's ambiguities (with what the thesis adds): [Article-ambiguities.md](Article-ambiguities.md).

| # | Topic | Article says | My choice | Step |
|---|---|---|---|---|
| 1 | Definition 1 (Pareto-optimal) | written as "x\* dominates every x" (wrong) | standard definition: no x dominates x\* | 1 |
| 2 | Crowding distance, division by zero | not specified (nor in the book) | if all points of a front have the same $f_j$ ($f_j^{\max} = f_j^{\min}$), that objective adds nothing to the interior points | 3 |
| 3 | Crowding distance, boundaries when the range is 0 | not specified | the two boundary points still get ∞ (which duplicates get ∞ depends on how `argsort` orders equal values) | 3 |
| 4 | Ties in the crowded tournament | not specified | same rank and same crowding (e.g. ∞ vs ∞): the first candidate wins | 3 |
| 5 | Crowded tournament implementation | rank first, then crowding (Deb et al.) | one key per individual, rank + 0.5 / (1 + d), minimised with `argmin`; equivalent because 0.5 / (1 + d) stays in [0, 0.5] | 3 |
| 6 | Duplicates (identical objective vectors) | not specified | treated as separate individuals, as in the original NSGA-II (in Step 3: 35 of the 50 final individuals are copies) | 3 |
| 7 | Random generator for the comparison | not specified (10 runs per algorithm) | `step3.py`: one shared `rng`, so the naive EA and NSGA-II start from different initial populations; `plots.py`: reset to the same seed before each run, so same initial population | 3 |
| 8 | HV reference point | not given | worst possible value of each objective; 2-objective knapsack: $r = (0, \text{CAPACITY})$ (empty knapsack, heaviest feasible). Points on the boundary add 0 | 4 |
| 9 | HV algorithm and normalisation | not given; Table I values (≈ 10–40 for 1000 items) suggest some normalisation | exact strip method for 2 objectives, Monte Carlo (hit-or-miss) for 3+; normalisation: see #24; $n = 10\,000$ samples from Step 5 on | 4 |
| 10 | Which points are scored | not specified | distinct non-dominated points of the final population, rounded to 6 decimals (10 decimals from Step 5 on) | 4 |
| 11 | Spread | sum of widths, as printed | as printed, on unnormalised objectives (Step 4); on normalised objectives from Step 5 on (#24) | 4 |
| 12 | Coverage direction in Tables V–VIII | formula: fraction of $X'$ covered by $X''$; captions: "row covers x % of column" | cell (row A, column B) = $C(B, A)$ in the formula's notation (consistent with Tables IV and VII) | 4 |
| 13 | Contribution formula (Table IV) | printed $C_p$ always gives $\lvert X' \rvert / \lvert X^* \rvert$, never 0 | $\lvert X' \cap X^* \rvert / \lvert X^* \rvert$ (Table IV has 0 % entries and columns summing to 100 %); a point found by two algorithms counts for both | 4 |
| 14 | Multi-knapsack constraints | contradictory: equations with $c_i$ "capacity of knapsack $i$" (Zitzler & Thiele), but the experiments paragraph says "a single weight constraint $c_k$" (also in the thesis) | one weight constraint per knapsack ($C = M$), as in the equations and in Zitzler & Thiele; a selected item goes into all knapsacks | 5 |
| 15 | Balanced, 3 objectives | lists value / weight / weight balance, then "value, weight, and volume" | value, weight, volume; the 5-objective version adds the two balances | 5 |
| 16 | Balance objective | $\sum_{j \ne k} \lvert b_j x_j - b_k x_k \rvert$ | as printed, over all D items (unselected items count as 0); computed by sorting, $2\sum_i (2i - D - 1) z_{(i)}$ | 5 |
| 17 | Capacities and data | "total weight / 2"; values, weights, volumes "randomly" in given ranges | every capacity = half the total of its row (balanced: weight and volume); uniform draws rounded to 2 decimals; one instance per problem (seed 42), the same for every run and algorithm | 5 |
| 18 | Constraint handling | not specified | left-to-right decoder (genotype unchanged, items removed until every capacity fits); death penalty (worst vector) as comparison: multi-3 final HV 0.2155 vs 0.2347 | 5 |
| 19 | Float tolerance on capacities | — | `load <= c + 1e-9` (sums of 2-decimal floats carry ≈ 10⁻¹³ rounding noise; the smallest real violation is 0.005) | 5 |
| 20 | "Mutation rate 0.2" with bit-flip | ambiguous (per bit or per individual); no library named (DEAP [9] is cited only for the balanced knapsack) | 0.2 per child, by symmetry with "crossover rate 0.95" (per couple); 1/D per bit in a mutated child (not given). Per-bit 0.2 as comparison: multi-3 final HV 0.1706 vs 0.2347. Per-child value 0.05–0.6: no clear effect | 5 |
| 21 | "Algorithm runs: 100" | grid-searched with the population size | = 100 generations | 5 |
| 22 | Tournament k = 5 | "tournament selection with k = 5" | crowded comparison (rank, then crowding) among 5 candidates | 5 |
| 23 | HV formula as printed | $\lambda(T) = \sum_{i=0}^{k}(b_i - a_i)$: a sum, k + 1 terms, $p$ undefined, strict $\prec$ (the text says "weakly"); the thesis has no such formula | standard definition of [33]: volume = product of the side lengths, weak dominance. If the sum was implemented, Table I measures extent (close to the spread), which would explain why its HV grows with the number of objectives | 5 |
| 24 | Normalisation and reference point | not given | fixed bounds from the instance: best = all profits / 0, worst = 0 / capacity / $2(D-1)c$; $f' = (f - \text{best})/(\text{worst} - \text{best})$, $r = (1, \dots, 1)$. HV rankings are identical to raw HV (constant factor); spread gives every objective the same weight | 5 |
| 25 | Scales of Tables I–II | not given | unknown, and not the same for HV and spread (one scaling $s$ multiplies the spread by $s$ and the HV by $s^M$): only rankings of algorithms are compared with the article | 5 |
| 26 | Table III (size of the non-dominated set) | "size of the non-dominated population"; NSGA-II reaches 519 > 500 = population size | what the article counts is unknown (an archive of the whole run?); here: distinct non-dominated points of the final population, not comparable with Table III | 5 |
| 27 | CC-NSGA-II | "a version of CCEA using NSGA-II", no pseudocode | MOFEA (Algorithm 1) with disjoint groups. Basis: abstract ("also allows for the creation of distinct subpopulations as in CCEA"), shared settings; thesis §3.2 (same framework, following CCNSGA) | 6 |
| 28 | "Subpopulation size 100 / 200" | variables or individuals? | variables per group. Basis: article and thesis, "20 variables and 40 variables overlap for each subpopulation of size 100 and 200" | 6 |
| 29 | Individuals per subpopulation $n$, generations per call `it` (D1) | not given; "the found hyperparameters for NSGA-II were used in the FEA and CCEA implementations" | $n = 500$, `it` = 100 (literal reading). Basis: that sentence; thesis Ch. 7 (another problem) chose by grid search "a population size of 500 … and an iteration limit of 100 … for both CC-NSGA2 and F-NSGA2". Cost: CC-100 201×, CC-200 101×, F-100 261×, F-200 121× NSGA-II's evaluations | 6 |
| 30 | Groups of CC | "static, pre-defined factor architectures" (thesis) | contiguous blocks of 100 / 200 items = linear grouping without overlap. Basis: thesis §5.2.1. With our left-to-right decoder, the position of a group decides how often its bits are dropped | 6 |
| 31 | Per-bit mutation in a subpopulation (D4) | not given | 1 / len(group) (1/100, 1/200, 1/40 for F-100's last group). Basis: same rule as #20 (1 / length of the chromosome mutated) | 6–7 |
| 32 | Compete | article (Algorithm 1) vs thesis (Alg. 3.1) contradict | article kept (decided together, 2026-11-18): 2 candidates per (item, subpopulation), $n''$ and $X$ with bit $i$ replaced, $X$ = a random global solution drawn for every item. Thesis: 3 candidates, $X = G_S$ | 6 |
| 33 | Share | article: "randomly" only | thesis §3.2: contexts drawn without replacement (restart if fewer global solutions than subpopulations); subpopulation re-evaluated with its new context; then its worst individual replaced | 6 |
| 34 | Select best / worst | "criteria of the chosen MOEA" | best = largest crowding distance in $N''_j$ (all rank 1; ties → first, always a boundary point); worst = highest rank, then smallest crowding. Basis: thesis §3.2 ("NSGA2: crowding distance") | 6 |
| 35 | Global set and archive | not given | distinct by objective vector (10 decimals), one genotype per vector; initial global set = one random solution, archive empty, subpopulations random. Basis: Algorithm 1 (initialise line) | 6 |
| 36 | What is scored | not stated | archive for CC / F (Algorithm 1 returns $N$), final population for NSGA-II. Asymmetric, as probably in the article (Ambiguities #31) | 6 |
| 37 | Budget | not equalised | not equalised (as in the article); HV also plotted against evaluations to compare at equal cost | 6 |
| 38 | F: arrangement of the 20 % overlap (D2) | only the overlap size ("20 variables and 40 variables overlap") | linear grouping, group $k$ starts at $k \cdot$ offset, offset = size − overlap = 80 / 160. Basis: thesis §5.2.1 ("a parameter offset size is provided … g0 = {x0 … x9}, g1 = {x5 … x14}"), and Ch. 7 (used for F-NSGA2) | 7 |
| 39 | F-100: the end of the range (D3) | not stated (article or thesis) | 13 groups, the last one kept short: 960–999 (40 items). F-200: exactly 6 groups of 200. Basis: our choice (plain reading of linear grouping); alternatives: shift to 900–999, or wrap around | 7 |
| 40 | Seeds of the 10 runs (D5) | not given | seeds 0–9, the same for every algorithm (pairs for the t-test), one instance (#17) | 8 |
| 41 | Statistics (D8) | "ANOVA with α = 5 %, followed by a paired t-test with p = 0.05"; "underlined = significant" | one-way ANOVA per (problem, metric) over the 5 algorithms; if p < 0.05, paired t-tests (pairs = seed) between the best mean and each other algorithm, 5 %, no multiple-test correction. Basis: article (vague), Ambiguities #35–36 | 8 |
| 42 | Coverage runs (D9) | "randomly pick a single representative run of each algorithm … 5 times and average"; thesis: "10 times" | 5 repetitions (article kept), one random run per algorithm and per problem, generator seed 0 | 8 |
| 43 | Table III (D10) | average of 10 runs | mean number of distinct non-dominated points of the scored set (#36) | 8 |
| 44 | Fig. 2 (D11) | "a randomly selected run of each of the algorithms" | the runs of the first coverage repetition | 8 |
| 45 | Implementation only, same results (D12–D13) | — | `fitness_fast` (dominance matrix computed once, same ranks as `fitness`); runs in parallel; Steps 6–7 read the seed-0 runs of Step 8 | 6–8 |
| 46 | Random generator of the Monte Carlo HV | not applicable (method not given) | every HV call uses a fresh `default_rng(0)`, as in Step 5. **Why:** an HV value is then the same number every time the analysis is rerun, and doesn't depend on the order in which the runs are scored. The noise remains (SE printed next to each HV): a difference of less than ≈ 2 SE between two sets means nothing | 6–8 |
| 47 | Which run is picked for the coverage tables | "randomly pick a single representative run of each algorithm" | drawn separately for each problem. **Why:** each problem has its own table (V–VIII), so each table gets its own random picks; with one draw for all problems, a single unlucky seed would weigh on all four tables at once | 8 |
| 48 | How our rankings are compared with the article's | — (scales unknown, #25) | for each (metric, problem): the fraction of the 10 pairs of algorithms ordered the same way as in the article. **Why:** only orders are comparable; a pair count tolerates small swaps (one swapped pair = 90 %) where "same full ranking: yes/no" would not. It is Kendall's τ rescaled: agreement $= (1 + \tau)/2$ | 8 |
| 49 | Step 6, Task 9 regression check | — | replaced "archive ⊆ true front after 10 iterations" by: (1) the archive never gets worse, (2) after 300 iterations it lies on the true front. **Why:** with tiny settings and 10 iterations MOFEA hasn't converged; the off-front points are found solutions dominated by true-front points not reached yet, which is slowness, not an error. (1) and (2) are the two properties a correct implementation must have: the archive keeps the non-dominated set of everything found, and it reaches the front given enough search | 6 |
