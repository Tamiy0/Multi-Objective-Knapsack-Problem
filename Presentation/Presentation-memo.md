# Presentation memo

## Plan (15 min → prepare 10–12; revised 2026-11-28)
Slide contents and speaker notes: `Slides.md` (numbered as in the deck: slide 1 = title). Structure: a quick A → B overview (slides 2–3), then the same path in depth (4–15).

| # | Slide | Content | Course link |
|---|---|---|---|
| 1 | Title | article, authors, reproduction | — |
| 2 | The problem in one chain | knapsack (`[0, 0, 1, 0, ..., 1]`, capacity = half the total weight) → NSGA-II → but it can't tell good from bad with many objectives | — |
| 3 | The article's answer | NSGA-II / CC (disjoint) / F (overlapping) panels; hypothesis "F better than CC"; first doubt: they test the overlap, not the framework | — |
| 4 | The knapsack problems + data | multi / balanced, 3 / 5 objectives, 1000 items; capacities = half of the totals (one per knapsack for the multi-knapsack); random uniform (values [0.1, 100], weights [0.1, 5], volumes [0.1, 10]) | L2 knapsack |
| 5 | Dominance → Pareto front | each plan's area (rectangle below-right of it); P4 in P3's area; front = the plans in no one's area | L2 HV slides, book Ch. 12 |
| 6 | NSGA-II, fast | GA steps + the 3 new ones (rank, crowding distance, elitism) | L3 |
| 7 | Why NSGA-II struggles | comparable zones around a plan: 2 of 4 / 2 of 8 / 2 of 32; why not NSGA-III | — |
| 8 | CC and F-NSGA-II (MOFEA) | the 4 group layouts (F in two lanes); Optimise → Compete → Share cycle | book Ch. 15 |
| 9 | How we evaluate | 4 cards: HV, spread, coverage, contribution, with hypotheses 1–3; protocol line | L2 |
| 10 ★ | Results: HV | two rank tables (ours / article); group size decides, not overlap | — |
| 11 ★ | The 3 hypotheses | article vs ours: confirmed against NSGA-II, never against CC | — |
| 12 ★ | Why the differences | Compete drawing + check | — |
| 13 | Critique 1: the cost | HV against evaluations (4 panels) + cost table | — |
| 14 | Critique 2: the study itself | tested (overlap, not framework; variables, not objectives) / missing (decoder vs penalty…) / wrong → 37 points | book Ch. 13 |
| 15 | Closing | updated closing sentence + "Questions?" | — |

No metaphor slide (decided 2026-11-27): the table is below, for questions (the teacher's comments mention it). Toy-example slide (one MOFEA iteration on 6 items) removed (2026-11-28): slide 8 is enough.

### Points collected for the critique slide
- The article sells a framework, but its hypotheses test the overlap (CC = the same framework without overlap); framework vs NSGA-II never asked directly (CC below NSGA-II on 3/4 in its own Table I). Announced on slide 3.
- The groups split the **variables**, but each sub-NSGA-II still faces **all** the objectives with the same dominance ranking → the cause shown on slide 7 (rank stops discriminating) is not removed.
- No comparison at equal cost (number of evaluations).

Backup: Hypotheses 1–3 (Table IV), spread, coverage, all-pairs p-values, MC HV (below), weighted sum (below), ambiguity list, decoder bias.

## Metaphor table (if asked; no slide)
First 3 rows = the course's basic EC metaphor (L1, book Table 2.1).

| Evolution | EA | Our problem |
|---|---|---|
| **Environment** | **Problem** | the knapsack instance (items + capacities) |
| **Individual** | **Candidate solution** | one loading plan = 1000 bits |
| **Fitness** | **Quality** | value, weight, volume… (several → NSGA-II turns them into rank + crowding) |
| Gene | Variable | one item: in (1) or out (0) |
| Population | Population | 500 plans |
| Reproduction | Crossover | 1-point: start of plan A + end of plan B |
| Mutation | Mutation | bit-flip: add or remove one item |
| Natural selection | Selection | tournament (k = 5), the best 500 survive |
| Cooperating species | Subpopulations (CC / F) | one NSGA-II per group of items |

## Real-life examples (if asked; no slide)

### The problems
| Theory | Balanced knapsack → **loading a cargo truck** | Multi-knapsack → **project portfolio** |
|---|---|---|
| item $j$, $x_j = 1$ | a parcel, loaded | a project, funded |
| value $a_j$ | fee earned for carrying it | value of project $j$ for department $i$ ($a_{ij}$) |
| weight $b_j$ / volume $v_j$ | parcel's weight / size | cost of project $j$ in budget $i$ ($b_{ij}$) |
| capacity (= half the total) | max load of the truck | budget of department $i$ (one per knapsack) |
| min weight, min volume | fuel, space left for other trips | — |
| balance $\sum_{j \ne k} \lvert b_j x_j - b_k x_k \rvert$ | an even load (parcels of similar weight) | — |
| several objectives | fee vs weight vs volume | each department wants its own value |
| Pareto front | a menu of loading plans, the manager picks one | a menu of portfolios, the board picks one |

### The algorithms
| Theory | Real-life equivalent (truck) |
|---|---|
| individual / gene / population | one loading plan (1000 yes/no) / one parcel's decision / 500 plans |
| crossover / mutation | first half of plan A + second half of plan B / add or remove one parcel |
| decoder (left to right) | the loader goes down the list and skips parcels that no longer fit |
| penalty (alternative) | accept an overloaded plan, but fine it |
| CC: disjoint groups + context | 10 teams, each decides 100 parcels, assuming the others' current plan fixed |
| F: overlap | some parcels are decided by two teams |
| Compete / Share | keep the better team's decision / send every team the new overall plan |
| archive | the catalogue of the best plans found so far |
| HV | how much of the fee–weight–volume space the menu of plans covers, from a worst-case plan |
| evaluations | number of plans checked (each check = a simulation or a quote: it costs) |

## Hypervolume — Monte Carlo estimate

### Why not the exact method
| Objectives | Shape of the dominated region | Exact HV |
|---|---|---|
| 2 | a **staircase**: sorted by $f_1$, each point owns one strip, no overlap | strip method, easy |
| 3+ | boxes $[x, r]$ overlap in complicated ways | inclusion–exclusion: $2^m - 1$ terms for $m$ points (15 points → 32 767) |

The article has 3- and 5-objective problems → estimate the HV instead.

### The box
- **Upper corner $r$** = reference point: the worst possible value in each objective. **Fixed, the same for every set compared** (HV depends on it).
- **Lower corner $\ell$** = the best value found in each objective, **taken separately**: $\ell_j = \min_x f_j(x)$ (the ideal point of the set, usually not a found point).
- $B = [\ell_1, r_1] \times \dots \times [\ell_k, r_k]$ (a hyperbox in $k$ dimensions), $\text{vol}(B) = \prod_j (r_j - \ell_j)$.

Example: front points (`●`) $(1, 8)$, $(3, 5)$, $(6, 2)$, $r = (10, 10)$ → $\ell = (1, 2)$, $\text{vol}(B) = 9 \times 8 = 72$, HV = 51 (`█`).

```
  f2
  10 ┌──────────────────┐ ← r = (10, 10)
     │██████████████████│
     │██████████████████│
   8 ●──────────────────│   (1, 8)
     │····██████████████│
     │····██████████████│
   5 │····●─────────────│   (3, 5)
     │··········████████│
     │··········████████│
   2 └──────────●───────┘   (6, 2)
     1    3     6      10   f1
     ↑ ℓ = (1, 2)
```

### The algorithm, step by step
1. **Clean the points**: keep the distinct, non-dominated points that dominate $r$.
2. **Build the hyperbox** $B$ from $\ell$ to $r$, and compute $\text{vol}(B)$. $B$ is the **tightest box that fits the HV**: every side touches the dominated region. It still contains empty space (the `·`), but its volume is known without computing the HV.
3. **Draw $n$ random points** $y$ uniformly in $B$.
4. **Classify each random point**: **in the HV** if it is dominated by at least one front point ($x \preceq y$: $x_j \le y_j$ for every $j$), otherwise **out of the HV**. Since the HV fits in $B$, every random point is one or the other.
5. **Estimate**: the fraction of points in the HV approximates the fraction of the box filled by the HV, $\hat p = n_{\text{in}}/n \approx HV / \text{vol}(B)$. Everything is known except HV:

$$HV \approx \text{vol}(B)\,\hat p$$

6. **Give the precision**: the standard error

$$SE = \text{vol}(B)\sqrt{\frac{\hat p(1 - \hat p)}{n}}$$

> [!note] PS: a bigger box also works
> The only condition on the box is that it **fits the HV**. A bigger box (e.g. starting below $\ell$) gives the same estimate on average, but a smaller fraction $p$ of its points falls in the HV, so it **needs more random points** for the same precision: the relative error is $SE / HV = \sqrt{(1 - p)/(p\,n)}$, which grows as $p$ shrinks. The tightest box is the most efficient choice.

> [!warning] Out of the HV ≠ dominating the front
> A point out of the HV is one that **no** front point dominates. With the front $(1, 8), (3, 5), (6, 2)$:
>
> | random point | dominates a front point? | dominated by a front point? | result |
> |---|---|---|---|
> | (4, 7) | no | yes, by (3, 5) | in the HV |
> | (1.5, 3) | yes, (3, 5) | no | out |
> | (2, 6) | no (incomparable with all) | no | out |
>
> Inside the box, only $\ell$ itself dominates every front point.

### Why the error behaves like this
- Each random point is a Bernoulli($p$) trial (in the HV with probability $p$) → $n_{\text{in}}$ ~ Binomial($n$, $p$), $\operatorname{Var}(\hat p) = p(1-p)/n$; the $\text{vol}(B)$ factor comes from $\operatorname{Var}(aX) = a^2 \operatorname{Var}X$.
- Error $\propto 1/\sqrt n$: 100× more points → 10× less error. Example: $n = 1000$ → SE ≈ 1.0; $n = 100\,000$ → SE ≈ 0.10.
- Works the same in any dimension: the only geometric question is "is this point dominated by the front?".

## Why not normalise the objectives and sum them?
(= **weighted-sum** method, $F = \sum_i w_i \tilde f_i$.)
1. **One solution per run**: each weight vector gives one point; NSGA-II gives the whole front in one run.
2. **Misses non-convex parts of the front**: A = (10, 0), B = (4, 4), C = (0, 10), all maximised → $\max(10w, 10 - 10w) \ge 5 > 4$, so B never wins for any $w$. Knapsack is discrete → many such points.
3. **Arbitrary choices**: normalising needs the objective ranges (unknown beforehand); weights fix preferences before seeing any solution.
