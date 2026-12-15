# Article ambiguities

"Basis" is what our choice rests on, since the article doesn't settle it.

**Source rule:** the article first; the thesis only where the article gives no information; when the article and the thesis contradict each other, decided together.

**Thesis** = A. Peerlinck, PhD thesis, Montana State ([PDF](https://www.cs.montana.edu/sheppard/theses/peerlinck-phd.pdf)). The article is its Chapter 3, almost word for word; "Thesis:" marks what the thesis adds or changes.

## 1. Errors or contradictions in the article
| # | Where | Problem | Our choice (basis) | Status |
|---|---|---|---|---|
| 1 | Definition 1 | Pareto-optimal written as "x\* dominates every x". Thesis (§2.2.2): relabelled "Pareto-dominance", but still quantified "∀x ∈ X, x ≠ x\*" (same error) | standard definition: no x dominates x\* (book) | ✓ |
| 2 | HV formula (V.D) | sum instead of product, i = 0…k, $p$ undefined, strict ≺ although the text says "weakly". Thesis (§2.2.3): no box formula, HV = "measure of the region dominated by X and bound by r", computed with the WFG recursion → the sum is very likely a typo of the article | product, weak dominance ([33], standard) | ✓ |
| 3 | Coverage (V.D) | formula = fraction of X′ covered by X″, but the captions say "row covers x % of column" | consistent with Tables IV and VII | ✓ |
| 4 | Contribution $C_p$ (V.D) | the printed formula always gives \|X′\|/\|X\*\|, never 0 | \|X′ ∩ X\*\| / \|X\*\| (Table IV has 0 % entries) | ✓ |
| 5 | Multi-knapsack (V.B) | equations: one capacity per knapsack; experiments: "a single weight constraint" | M constraints (equations, ZT) | ✓ noted |
| 6 | Balanced-3 (V.B) | first lists value / weight / weight balance, then "value, weight, and volume" | value, weight, volume (the explicit sentence) | ✓ |
| 7 | Table III | NSGA-II: 519 non-dominated points with a population of 500 | final population counted; theirs is unknown | ✓ noted |

## 2. Not stated: the problems (Step 5)
| # | Missing | Our choice (basis) | Status |
|---|---|---|---|
| 8 | constraint handling | left-to-right decoder, death penalty as comparison (DEAP example); ZT greedy repair possible | ✓ |
| 9 | distribution and rounding of the data | uniform, rounded to 2 decimals (our choice) | ✓ |
| 10 | one instance, or a new one per run | one instance per problem, seed 42 | ✓ |
| 11 | balance: over all D items or only the selected ones | as printed, all D (unselected items count as 0) | ✓ |
| 12 | balanced capacities | half the total ("the same method") | ✓ |
| 13 | initial population | random bit strings, p = 0.5 per bit (standard) | ✓ |

## 3. Not stated: NSGA-II (Step 5)
| # | Missing | Our choice (basis) | Status |
|---|---|---|---|
| 14 | "mutation rate 0.2": per bit or per individual | R2 per individual (symmetry with the crossover rate); R1 as comparison | ✓ |
| 15 | per-bit probability inside a mutated child (R2 only) | 1/D (book default) | ✓ |
| 16 | "algorithm runs 100" | = 100 generations | ✓ |
| 17 | what the tournament compares | rank, then crowding (Deb et al.) | ✓ |
| 18 | crowding with zero range, ties, duplicates | Multi-Objective Knapsack Problem/README #2–6 | ✓ |
| 19 | number of children per generation | N (original NSGA-II) | ✓ |
| 20 | grid search: which problem, which metric | not redone; we use their result | ✓ |

## 4. Not stated: metrics (Steps 4–5)
| # | Missing | Our choice (basis) | Status |
|---|---|---|---|
| 21 | HV reference point and normalisation | fixed instance bounds, ref = 1 (rankings identical to raw HV) | ✓ |
| 22 | how HV is computed | Monte Carlo, n = 100 000 | ✓ |
| 23 | scales of Tables I–II (and different for HV and spread) | none possible: rankings compared only | ✓ |
| 24 | which points are scored (final population? archive?) | distinct non-dominated points of the final population, rounded to 10 decimals | ✓ |

## 5. Not stated: CC-NSGA-II and F-NSGA-II (Steps 6–7, settled 2026-11-25; full basis in Multi-Objective Knapsack Problem/README.md #27–39)
| # | Missing | Possible bases |
|---|---|---|
| 25 | "subpopulation size 100 / 200": variables or individuals? | **Settled: variables per group** ("20 variables and 40 variables overlap for each subpopulation of size 100 and 200", same sentence in the thesis) |
| 26 | how many **individuals** each sub-NSGA-II has | **Settled (D1, 2026-11-25): 500**, literal reading of "the found hyperparameters were used in FEA and CCEA"; thesis Ch. 7 (another problem) also uses 500 for CC-NSGA2 and F-NSGA2 after a grid search |
| 27 | how variables are grouped (contiguous blocks? random?) and how the 20 % overlap is arranged | **Settled.** CC: contiguous blocks (Step 6). F (D2): **linear grouping** of thesis §5.2.1, group k starts at k · offset, offset = size − overlap (80 / 160); the thesis also uses it for F-NSGA2 in Ch. 7. End of the range (D3): **not stated anywhere**, F-100's last group kept short (960–999) |
| 28 | generations of each sub-NSGA-II per MOFEA iteration (`it` in Algorithm 1) | **Settled (D1): 100**, literal reading; thesis Ch. 7: "an iteration limit of 100 was chosen for both CC-NSGA2 and F-NSGA2" (grid search, other problem) |
| 29 | "select best" for NSGA-II: article "the non-dominated sorting principle" | **Thesis (§3.2, Fig. 3.1): the crowding distance**, applied to the subpopulation's non-dominated set N″ → pick the non-dominated solution with the largest crowding distance |
| 30 | stopping rule: "while N has not converged" vs "20 iterations" | 20 iterations (Sec. V.C) |
| 31 | what CC/F return (the archive N) vs NSGA-II (final population?); details of compete and share | archive for MOFEA (Algorithm 1); asymmetric with NSGA-II. **Compete: article vs thesis contradict twice → decided together (2026-11-18): article kept.** (a) Article: 2 solutions per (variable, subpopulation), n″ and X with bit i replaced; thesis (Alg. 3.1): 3, adding a random member of N″. (b) Article: X ← random global solution, drawn for every variable; thesis: X ← G_S, the subpopulation's own context. **Share: article silent → thesis**: global solutions assigned **without replacement** (restart if fewer than subpopulations), the subpopulation is **re-evaluated** with its new global solution, then its worst individual is replaced by it |
| 32 | CC-NSGA-II = MOFEA with 0 % overlap? | **Thesis (§3.2): yes**, the same MOFEA framework with disjoint subpopulations, following CCNSGA (thesis ref. [100]): crowding-based selection in compete, elitism through share (unique non-dominated solutions re-inserted) |
| 33 | equal budget (function evaluations) across algorithms | not equalised in the article; **not equalised here either**, HV plotted against evaluations (CC-100 201×, CC-200 101×, F-100 261×, F-200 121× NSGA-II) |

## 6. Not stated: protocol and statistics (Step 8, settled 2026-11-25)
| # | Missing | Our choice (basis) |
|---|---|---|
| 34 | seeds of the 10 runs | seeds 0–9, the same for every algorithm (D5; not stated) |
| 35 | paired t-test: paired on what? which pairs? multiple-comparison correction? | pairs = runs with the same seed; best mean vs each other algorithm; no correction (D8; not stated) |
| 36 | "underlined = significant": compared against which algorithm? | the best mean, tested against each other algorithm, after a significant ANOVA (D8; not stated). **Observation (screenshot of Tables I–II, 2026-11-25):** no CC value is ever underlined; NSGA-II and F values are (Table I: NSGA-II multi-3/5, F-100 balanced-3 + multi-3/5, F-200 balanced-3 + multi-3; Table II: all NSGA-II and F values). On balanced-3, CC-100 = 12.24 is not underlined but F-200 = 12.22 is → "underlined" ≠ "best"; it looks like "significantly different from CC", never stated |
| 37 | coverage: "one random run per algorithm, 5 times, averaged": which runs? Thesis (§3.3.2): "**10 times**" for the same tables (contradiction) | article kept: 5 repetitions, one random run per algorithm and per problem, generator seed 0 (D9) |

Items 1–24 were settled in Steps 1–5, items 25–37 in Steps 6–8 (2026-11-25). The thesis answers 29 and 32 and clarifies 27, 31. Items 26–28 (individuals, grouping, generations per call) define the algorithm the article proposes and are not given in the article: 26 and 28 follow the literal reading (supported by thesis Ch. 7), 27 the thesis' linear grouping, and the end of the range (F-100's short last group) is our own choice.
