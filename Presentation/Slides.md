# Slides: content for the .pptx

## Instructions for the deck generator
- Build a **16:9 .pptx** from this file, one slide per `### Slide N` section of Part 1. It will be imported into **Canva** to finish the design, so everything must stay editable.
- **Diagrams and tables: native PowerPoint shapes, text boxes and tables**, not images. Images only for the files given as `Figure:` (paths relative to this file).
- **Placeholders**: if a visual is too complicated to draw well with shapes (especially the result plots), put a grey placeholder box of the right size with its description inside ("PLACEHOLDER: …"); it will be finished in Canva.
- **Little text on the slides**: the title states the message; at most 3–4 short bullets; one visual per slide.
- **Speaker notes**: Part 2 holds the notes of each slide. Put them in the PowerPoint notes of that slide, not on the slide.
- Fixed colours per algorithm, in every diagram and table: NSGA-II blue `#1f77b4`, CC-100 orange `#ff7f0e`, CC-200 green `#2ca02c`, F-100 red `#d62728`, F-200 purple `#9467bd`.
- Simple, clean layout: white background, one accent colour, readable from the back of a room (body text ≥ 20 pt).
- Slide numbers follow the deck (Slide 1 = the title slide).

---

# Part 1: slide contents

### Slide 1 — Title
- **Title**: Multi-Objective Factored Evolutionary Optimization and the Multi-Objective Knapsack Problem
- **Subtitle**: A. Peerlinck & J. Sheppard, Montana State University, 2022
- **Line 3**: Presentation of the article and reproduction of its experiments
- **Footer**: Emile Bonnet · Evolutionary Computing · Lucian Blaga University of Sibiu · 7 December 2026

### Slide 2 — The problem in one chain
- **Title**: The problem: a big knapsack with many objectives
- **Visual (native shapes)**: three boxes in a row, linked by arrows (→), no other text on the slide:
  1. **Knapsack**: the list `[0, 0, 1, 0, ..., 1]` (written as in code), then "capacity = half the total weight"
  2. **NSGA-II**: "the standard multi-objective EA"
  3. **But…**: "many objectives → can't tell good plans from bad ones"

### Slide 3 — The article's answer
- **Title**: The article's answer: split the variables into groups
- **Visual (native shapes)**: three panels side by side, each with one horizontal bar standing for the 1000 variables, and a caption under it:
  | Panel | Bar | Caption |
  |---|---|---|
  | **NSGA-II** (blue) | one single bar | "one population for everything" |
  | **CC-NSGA-II** (orange / green) | the bar cut into **disjoint** blocks | "one NSGA-II per group" |
  | **F-NSGA-II** (red / purple) | blocks that **overlap**, the shared parts hatched | "a shared variable is explored by 2 groups" |
- **Banner (under the panels)**: "The article's hypothesis: F (overlap) is better than CC (no overlap)"
- **Small critique box** (accent colour, corner): "⚠ First doubt: they test the **overlap**, not the **framework**" Then, in italics: "*Many gaps like this → 37 choices of my own*"

### Slide 4 — The knapsack problems + data
- **Title**: Two knapsack problems, 1000 items, random data
- **Visual (native table)**, 2 columns:
  | | **Balanced knapsack** | **Multi-knapsack** |
  |---|---|---|
  | idea | one knapsack; items with value, weight, volume | one choice of items, valued and weighed differently in each knapsack |
  | 3 objectives | value ↑, weight ↓, volume ↓ | value in knapsack 1, 2, 3 ↑ |
  | 5 objectives | + weight balance ↓, volume balance ↓ | value in knapsacks 1 … 5 ↑ |
  | constraint | weight ≤ capacity, volume ≤ capacity | weight ≤ capacity, in each knapsack |
  | capacity | weight: half the total weight · volume: half the total volume | each knapsack: half of its own total weight (one capacity per knapsack) |
- **Bottom line**: "Data: random uniform: values [0.1, 100], weights [0.1, 5], volumes [0.1, 10]. One instance per problem."

### Slide 5 — Dominance → Pareto front
- **Title**: Dominance: when is one plan better than another?
- **Left (3 definitions)**:
  - **A dominates B**: A is at least as good on **every** objective, and strictly better on at least one
  - **Each plan's area**: everything below-right of it (heavier, less value) is dominated by it
  - **Pareto front**: the plans in no one's area
- **Right (native plot)**: x-axis "weight (↓ better)", y-axis "value (↑ better)".
  | Plan | weight | value | Style |
  |---|---|---|---|
  | P1 | 1 | 4 | strong colour (front) |
  | P2 | 3 | 11 | strong colour (front) |
  | P3 | 7 | 21 | strong colour (front) |
  | P4 | 8 | 15 | grey (dominated) |
  - Each front plan's area = the rectangle from the plan to the bottom-right corner of the plot: P3's filled in light red and labelled "P3's area", P1's and P2's as dashed outlines.
  - Label at P4: "P4 is in P3's area → P3 dominates P4".
  - Label between P2 and P4: "P2 vs P4: neither is in the other's area → no one dominates".

### Slide 6 — NSGA-II
- **Title**: NSGA-II = a GA + 3 new steps
- **Left column (native flowchart, top to bottom)**: GA steps in **grey**, NSGA-II's new steps in **NSGA-II blue** (`#1f77b4`); a loop arrow from step 9 back to step 3, labelled "repeat for 100 generations".
  | # | Step | Colour |
  |---|---|---|
  | 1 | Random population: 500 plans | grey |
  | 2 | Evaluate the objectives | grey |
  | 3 | **Rank + crowding distance** | blue |
  | 4 | Parent selection: tournament (k = 5), on rank then crowding | grey |
  | 5 | 1-point crossover (0.95) | grey |
  | 6 | Bit-flip mutation (0.2) | grey |
  | 7 | Evaluate the children | grey |
  | 8 | **Parents + children together (1000)** | blue |
  | 9 | **Keep the best 500 by rank, then crowding** | blue |
- **Rest of the slide**: three blocks with blue titles, one per new idea, each with a mini visual (placeholder if too hard to draw):
  1. **Rank**: "front 1 = the non-dominated plans; remove them, the next non-dominated form front 2… → lower front = better".
     Mini visual: 2-objective scatter with 3 layers of points labelled F1, F2, F3.
  2. **Crowding distance**: "within a front, prefer isolated plans → the front stays spread out".
     Mini visual: points on a curve; one isolated point marked "kept", one point between two close neighbours marked "dropped first".
  3. **Elitism**: "parents and children compete together → the best plans are never lost".
     Mini visual: a bar of 1000 plans split into F1 | F2 | F3 | F4; F1 and F2 kept, F3 cut by crowding, the rest rejected.

### Slide 7 — Why NSGA-II struggles
- **Title**: More objectives → almost nothing can be compared
- **Main visual**: three panels, left to right (native shapes; the cube may be a placeholder). Colours: **green** = better than P (dominates P), **red** = worse than P (dominated by P), **grey** = can't compare.
  | Panel | Drawing | Caption |
  |---|---|---|
  | **2 objectives** | a square cut into 4 quadrants around a point P: 1 green, 1 red, 2 grey | "half can be compared" |
  | **3 objectives** | a cube cut into 8 small cubes around P: 1 green, 1 red, 6 grey | "2 out of 8" |
  | **5 objectives** | a row of 32 small squares (can't be drawn in 5-D): 1 green, 1 red, 30 grey | "2 out of 32" |
- **Conclusion arrow** under the panels (NSGA-II blue): "Most plans can't be compared → nearly all end up in front 1 → **the rank (step 3) no longer guides selection**"
- **Small side note**: "Our runs: NSGA-II's final population in front 1: 26 % with 3 objectives → 99 % with 5"

### Slide 8 — CC and F-NSGA-II (MOFEA)
- **Title**: MOFEA: one NSGA-II per group, then Compete and Share
- **Left: the 4 group layouts** (native bars, one row per algorithm, in the algorithm colours; draw them natively, don't use `figures/step7_groups.png`, whose colours clash with the algorithm colours):
  | Algorithm | Groups | Drawing |
  |---|---|---|
  | CC-100 (orange) | 10 groups of 100, disjoint | 10 touching blocks |
  | CC-200 (green) | 5 groups of 200, disjoint | 5 touching blocks |
  | F-100 (red) | 13 groups of 100, overlap 20 | two thin lanes one above the other, the groups alternating between the lanes (shifted by 80), so the overlapping ends show |
  | F-200 (purple) | 6 groups of 200, overlap 40 | the same, shifted by 160 |
  - Small caption: "20 % overlap, as in the article"
- **Right: the MOFEA cycle** (3 boxes in a loop, labelled "× 20 iterations"):
  1. **Optimise**: each group runs its own NSGA-II on its variables only; the other variables are frozen to a full plan (the *context*)
  2. **Compete**: for each variable, the groups that hold it propose their best value → the non-dominated full plans become the new contexts, and are stored in an **archive**
  3. **Share**: each group receives a new context and replaces its worst plan with it
  - Under the loop: "Output: the archive of non-dominated plans"
- **Mini visual for "context"** (under the cycle): a bar of 1000 with one group's segment coloured ("optimised") and the rest grey ("frozen: taken from a full plan").

### Slide 9 — How we evaluate
- **Title**: How we compare the fronts
- **Four identical cards (2 × 2 grid)**, each with the metric's name, its hypothesis (one line), the definition and a drawing (placeholder if too hard to draw):
  | Card | Hypothesis | Definition | Drawing |
  |---|---|---|---|
  | **Hypervolume** (top left) | "Hypothesis 1: F gives a better front" | "**HV** = the area the front covers, measured from a worst-case point r → bigger = better (closer **and** wider). With 3–5 objectives: a volume." | the plot of slide 5 (weight ↓, value ↑): P1 (1, 4), P2 (3, 11), P3 (7, 21) linked by the staircase line; reference point r = (8, 0) marked ✕; the area between the staircase and r shaded |
  | **Spread** (top right) | "Hypothesis 2: F gives a wider front" | "how far the front stretches along each objective, added up" | the same 3 points, with a bracket along each axis (width in weight, width in value) |
  | **Coverage** (bottom left) | — | "C(A, B) = % of B's plans dominated by A's plans" | two small fronts, blue ● (A) and red ▲ (B); the red points under the blue front marked "covered" |
  | **Contribution** (bottom right) | "Hypothesis 3: F gives more of the best solutions" | "merge the plans of all 5 algorithms, keep the non-dominated: what share comes from each?" | one merged front, its points coloured by algorithm |
- **Bottom line (small)**: "Protocol: 5 algorithms × 4 problems × 10 runs (same seeds) · ANOVA + paired t-test at 5 %"

### Slide 10 — Results: HV
- **Title**: Results (HV): group size decides, not overlap
- **Main visual: two native tables, stacked**: "**Ours**" on top, "**Article**" below, with the same layout: rows = the 4 problems, columns = the 5 algorithms (headers in the algorithm colours), cells = HV rank (1 = best), shaded by rank (darkest = 1), rank 1 in bold.
  **Ours**
  | Problem | NSGA-II | CC-100 | CC-200 | F-100 | F-200 |
  |---|---|---|---|---|---|
  | balanced-3 | 4 | 5 | 2 | 3 | **1** |
  | balanced-5 | 3 | 5 | 2 | 4 | **1** |
  | multi-3 | 5 | 3 | 2 | 4 | **1** |
  | multi-5 | 5 | 3 | **1** | 4 | 2 |

  **Article**
  | Problem | NSGA-II | CC-100 | CC-200 | F-100 | F-200 |
  |---|---|---|---|---|---|
  | balanced-3 | 4 | 2 | 5 | **1** | 3 |
  | balanced-5 | **1** | 4 | 5 | 3 | 2 |
  | multi-3 | 3 | 4 | 5 | **1** | 2 |
  | multi-5 | 3 | 4 | 5 | **1** | 2 |
- **Right side: 3 short messages**:
  - "**Ours**: CC-200 and F-200 on top on all 4 problems, **never significantly different**"
  - "Same group size: overlap brings **no significant gain** (1 exception out of 8)"
  - "**Article**: F-100 best on 3 of 4, CC-200 **last everywhere**: the opposite"

### Slide 11 — The 3 hypotheses: article vs ours
- **Title**: The article's 3 hypotheses: confirmed against NSGA-II, never against CC
- **Main visual (native table)**, icons ✓ green, ✗ red, ~ orange:
  | Hypothesis: overlap (F) gives… | Article | Ours |
  |---|---|---|
  | **1. a better front** (HV) | ✓ on 3 of 4 problems (F-100 best) | ~ F-200 > NSGA-II on all 4 ✓ · F vs CC: no difference ✗ |
  | **2. a wider front** (spread) | ✗ NSGA-II is the widest everywhere | ~ F-200 widest everywhere ✓ · but tied with CC-200 ✗ |
  | **3. more of the best solutions** (contribution) | ✓ F-100 ≈ 100 % on the multi-knapsack | ✗ CC-200 contributes most · F-100 ≈ 0 % everywhere |
- **Bottom line (accent colour)**: "Same pattern everywhere: F beats NSGA-II, but no better than CC with groups of the same size"

### Slide 12 — Why the differences
- **Title**: Why group size matters: Compete changes one group at a time
- **Left: the mechanism** (native drawing):
  - A bar of 1000 bits labelled "a global plan". Below it, "the 2 kinds of candidates Compete can create:"
    - "a group's best plan": the bar with **one** group segment coloured, the rest unchanged
    - "a global plan with 1 bit changed": the bar with one thin coloured line
  - Arrow → "**No candidate combines the improvements of two groups** → per iteration, a plan is re-optimised on **one group** only"
  - Below: "Reach after 20 iterations: 100-groups → 20 × 100 = **2000** bits · 200-groups → 20 × 200 = **4000** bits"
  - "The overlap adds groups (and evaluations), **not reach**"
- **Right: the check** (native):
  - Text: "If reach is the cause: 200-groups after **10** iterations (10 × 200 = 2000 bits) should match 100-groups after **20** (20 × 100 = 2000)"
  - Small table:
    | Same reach (2000 bits) | Result |
    |---|---|
    | share of the HV gap that disappears | **66–90 %** |
    | evaluations used by the 200-groups | **4× fewer** |
    | remaining gap significant | 4 of 8 cases |
  - Conclusion box: "Supports the hypothesis, doesn't prove it"

### Slide 13 — Critique 1: the cost
- **Title**: Critique 1: the algorithms are never compared at the same cost
- **Top**: grey placeholder box, full slide width (wide format, about 4.5 : 1): "PLACEHOLDER: figure step8_hv_evaluations.png: HV against evaluations, 4 panels (balanced-3, balanced-5, multi-3, multi-5), log x-axis" (the image is added in Canva)
- **Bottom left (native table)**, cells in the algorithm colours:
  | | NSGA-II | CC-100 | CC-200 | F-100 | F-200 |
  |---|---|---|---|---|---|
  | × NSGA-II's evaluations | **1×** | **201×** | **101×** | **261×** | **121×** |
- **Bottom right: 3 messages**:
  - "MOFEA's **first iteration alone** costs 5–13× NSGA-II's whole run, and its HV is still **below** NSGA-II's final HV"
  - "The 200-groups pass NSGA-II only after **14–60×** its budget"
  - "NSGA-II's curve is **still rising** when it stops"

### Slide 14 — Critique 2: the study itself
- **Title**: Critique 2: what the article tests, and what it doesn't say
- **Three blocks** (side by side or stacked):
  1. **What is tested**
     - "The hypotheses test the **overlap**, not the framework (CC = the framework without overlap)"
     - "The groups split the **variables**, but each sub-NSGA-II still faces **all the objectives** → the many-objective problem remains"
  2. **What is missing**
     - "Overloaded plans: repaired or penalised? (I use a decoder)"
     - "Size and generations of each sub-NSGA-II, the HV reference point, how the groups are formed…"
  3. **What is wrong**
     - "Pareto definition reversed, HV formula with a sum instead of a product, 519 non-dominated points from a population of 500…"
     - "→ **37 points** where I had to choose myself"

### Slide 15 — Closing
- **Centre text**: "A promising idea, but not confirmed. In my reproduction, large groups help, at 100–260× the cost of NSGA-II, while the overlap brings no significant gain. Errors and missing details make an exact reproduction impossible; my reproduction makes these 37 choices explicit."
- **Below, large**: "Questions?"

---

# Part 2: speaker notes

### Slide 1 — notes
- Article from 2022, Montana State University: it proposes a new evolutionary framework, MOFEA, for multi-objective problems.
- Two parts: what the article does, then my reproduction of its experiments and how my results compare.

### Slide 2 — notes
- A plan is a list of 1000 bits, one per item: 1 = the item is taken. The knapsack holds half the total weight, so about half the items fit.
- Several objectives that conflict, and far too many combinations to try them all → we use an evolutionary algorithm.
- The standard one for several objectives is NSGA-II.
- Its weakness: with many objectives, almost every solution is better than the others on at least one objective, so it can't tell good from bad. I'll explain this in detail later.

### Slide 3 — notes
- Instead of one NSGA-II on all 1000 variables, the article splits them into groups, each optimised by its own NSGA-II.
- CC (cooperative coevolution) uses disjoint groups and already exists. F, the article's proposal, uses groups that overlap: a variable shared by two groups is explored in two different contexts → the article expects more diversity, so a better exploration of the front.
- The article's claim, in short: F is better than CC. Its three precise hypotheses come with the metrics.
- A first doubt: the article presents MOFEA as a framework, but CC is the same framework without overlap. So comparing F with CC only tests the overlap. Whether splitting into groups beats a single NSGA-II is never asked directly, and in the article's own results CC is below NSGA-II on 3 of the 4 problems.
- The article has many small gaps like this, and many details it doesn't give, so I had to make a lot of choices myself to reproduce it (37 points). I come back to them, and to the cost question, in the critique at the end.

### Slide 4 — notes
- Why the knapsack? It is a classic **benchmark** for testing multi-objective algorithms on combinatorial problems: simple to define, and the number of objectives, constraints and items is easy to change, which makes it ideal for comparing algorithms.
- Why two versions? Adding knapsacks (multi-knapsack) is the standard way to add objectives, but it doesn't match many real applications. The balanced knapsack keeps one knapsack and adds realistic objectives instead (less weight, less volume, a balanced load).
- Two families, each with 3 and 5 objectives → 4 problems, all with 1000 items.
- Balanced knapsack: a single knapsack; we want a lot of value but little weight and volume. The 5-objective version also wants a balanced load: items of similar weight and similar volume.
- Multi-knapsack: one selection of items, but each knapsack gives the items its own values and weights, and we maximise the value in every knapsack at once.
- Capacities = half of the totals: half the total weight and half the total volume for the balanced knapsack; for the multi-knapsack, each knapsack has its own weights, so its own capacity (half of its own total). So roughly half the items can fit.
- The data comes from no real case: values, weights and volumes are drawn uniformly at random in the article's ranges, as in the original benchmark. I generated one instance per problem.

### Slide 5 — notes
- A plan dominates another if it's never worse and better somewhere.
- On the plot, everything below-right of a plan (heavier and less value) is dominated by it: that's its area.
- P4 is in P3's area: heavier and less value → P3 dominates P4, and P4 is a bad choice.
- P2 vs P4: P4 has more value but is heavier; neither is in the other's area → neither dominates: a trade-off.
- The front is P1, P2, P3: the plans in no one's area. We give all of them to the decision-maker, who picks one.
- This is the "can't compare" situation of slide 2: with 5 objectives, almost every pair of plans is like P2 vs P4.
- With 3–5 objectives the front can't be drawn, so we'll need a number to measure it: the hypervolume, which is the area of these rectangles together (slide 9).

### Slide 6 — notes
- The grey steps are a normal GA, as in the course: I don't go back over them.
- Step 3: NSGA-II replaces the single fitness value by a rank (which front the plan is in), and breaks ties with the crowding distance.
- Step 4: the course's tournament, but it compares rank first, then crowding.
- Steps 8–9: elitism. Children don't replace parents; all 1000 are sorted and the best 500 survive. A front that doesn't fit entirely is cut by crowding distance.
- The settings are the article's, found by its grid search.

### Slide 7 — notes
- Take a plan P. Another plan is better than P only if it is better on **every** objective, worse only if it is worse on every objective. Anything else: can't compare.
- With 2 objectives, half of the space around P is comparable. With 3, only 2 zones out of 8. With 5, 2 out of 32.
- So with 5 objectives almost every pair of plans is "can't compare" → almost the whole population is in front 1.
- Then the rank says nothing; only crowding decides, and crowding rewards being different, not being good. The population spreads, but is no longer pushed towards better plans.
- My runs show it: 26 % of the final population in front 1 with 3 objectives (multi-knapsack), 99 % with 5.
- NSGA-III keeps the dominance rank but replaces the crowding distance by reference points, which guide the search better with many objectives; but on random instances we don't know where to put them → the article keeps NSGA-II and tries the groups (next slide).

### Slide 8 — notes
- CC and F use the same framework; the only difference is how the variables are grouped: disjoint (CC) or overlapping (F).
- A group only decides its own 100 or 200 items, but to evaluate a plan we need all 1000 → the other items are copied from a full plan, the context.
- Compete: where groups overlap, two groups propose a value for the same item, and only the combinations that come out non-dominated survive.
- Share: the winning plans go back to the groups as their new context → the groups cooperate.
- The article gives 20 iterations, but not how many plans and generations each sub-NSGA-II uses. I took the same as NSGA-II, 500 plans and 100 generations: one of my 37 choices, and what makes MOFEA so expensive.
- Compete is where I think the results are decided: I come back to it in the results.

### Slide 9 — notes
- With 3–5 objectives we can't look at the fronts → we need numbers; one metric per hypothesis: HV → a better front, spread → a wider front, contribution → more of the best solutions.
- HV: the volume of objective space the front dominates, up to a reference point worse than everything. A front closer or wider → bigger HV.
- In 5-D the exact volume is hard to compute → I estimate it by Monte Carlo: random points in a box around the front, count the share that is dominated. The article doesn't give its reference point → I normalised the objectives to [0, 1], r at 1. So **only rankings** can be compared with the article, not values.
- Spread: for each objective, the distance between the front's two extremes, summed over the objectives. Wider = better.
- Coverage compares two fronts directly; not symmetric, so C(A, B) and C(B, A) are both needed.
- Contribution: all fronts merged into one best front; hypothesis 3 says F should provide most of it.
- Protocol: 10 runs each, the same seeds for every algorithm so that the t-test can pair them. ANOVA: do the 5 means differ? Then the best algorithm is t-tested against each other one.

### Slide 10 — notes
- Ranks only: the article doesn't give its reference point or its scale.
- In my runs, group size matters: groups of 200 beat groups of 100, with or without overlap.
- CC-200 vs F-200: p between 0.33 and 0.92 → no difference. CC-100 vs F-100: the only significant case is balanced-5 (p = 0.03).
- The article finds the reverse: small overlapping groups (F-100) best, CC-200 worst.
- Overall, our HV rankings agree with the article's on 30–60 % of the pairs of algorithms (50 % = chance) → essentially unrelated.

### Slide 11 — notes
- Hypothesis 1: F-200 is significantly better than NSGA-II on all 4 problems; but at the same group size the overlap changes nothing → "F better than CC" not confirmed.
- Hypothesis 2: the article rejects it (NSGA-II widest). I find the opposite: NSGA-II among the narrowest, F-200 the widest, but tied with CC-200.
- Hypothesis 3: in the article, F-100 provides almost the whole combined front on the multi-knapsack. In mine, F-100 provides almost nothing; CC-200 provides the most (on multi-5, F-200 is level with it).
- So my results confirm the doubt of slide 3: what helps is the framework with large groups, not the overlap.

### Slide 12 — notes
- Compete builds two kinds of candidates: a group's best plan (its context with only that group re-optimised), or a global plan with one item changed.
- No candidate takes group A's improvement and group B's improvement together → in one iteration a plan improves on one group only; over 20 iterations, at most 20 groups' worth of items.
- Groups of 200 → twice as many items as groups of 100: fits 200 > 100. The overlap adds groups, but each plan still moves one group per iteration: fits F ≈ CC.
- Check, on the saved runs: the 200-groups halfway (10 iterations) vs the 100-groups at the end (20). Same reach → 66–90 % of the gap disappears, although the 200-groups used 4× fewer evaluations.
- A small gap remains → reach explains most of the effect, not all of it; another mechanism could also give these numbers.
- The original single-objective FEA builds one plan item by item from all the groups, so it does combine groups. The article finds the reverse of my results, so its implementation must differ somewhere the text doesn't show.

### Slide 13 — notes
- The article's tables compare algorithms whose budgets are 100–260× apart.
- At NSGA-II's budget, MOFEA hasn't even finished its first iteration; and NSGA-II wasn't converged: it would probably have kept improving.
- F's curve is CC's curve shifted to the right: the overlap costs evaluations and brings no HV.

### Slide 14 — notes
- Tested: the claim is about a framework, but the experiment compares overlap vs no overlap. And splitting the variables doesn't change how each sub-NSGA-II compares plans: it still has all 5 objectives.
- Missing: the most important gap is constraint handling. A decoder (skip the items that don't fit) and a penalty can give very different results, and the article doesn't say which one it uses.
- Errors: some are typos (the HV formula); others, like the 519 points, suggest the article doesn't score the final population the way it says.
- Every choice is written down with its basis, so anyone can check or change it.

### Slide 15 — notes
- Read the sentence, then open for questions.
