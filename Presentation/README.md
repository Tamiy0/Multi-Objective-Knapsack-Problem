# Presentation: handoff (state on 2026-11-27)

Start of a new conversation: read this file first, then `Slides.md` (the slides), `Presentation-memo.md` (plan + notes for questions) and `Presentation's comments.md` (the teacher's instructions).

**Presentation date: 7 December 2026.**

## Where we are
- **Project code (Steps 1–8) done.** Steps 1–5 + Step 6 Tasks 1–6 written by me; the rest of Steps 6–8 written by Claude on 2026-11-25 so that I can focus on the presentation (I will rewrite it afterwards).
- **The 200 runs are done** (10 seeds × 5 algorithms × 4 problems), in one 3.48 h session with 14 processes (`../Step8-experiments/results/`, 200 `.pkl` files + `log.txt`).
- **Analysis done** (`step6.py`, `step7.py`, `step8.py` run headless, all checks True). Their full printed output is in `outputs/`.
- **Reports of Steps 6–8 drafted by Claude, NOT yet validated by me**: bottom of `../Step6-cc-nsga2/README.md`, `../Step7-f-nsga2/README.md`, `../Step8-experiments/README.md`.
- **All slides written** in `Slides.md`: slides 1–15, numbered as in the deck (contents in Part 1, speaker notes in Part 2). Built into `Slides.pptx` by Claude (pptx skill) → Canva; first round of changes on slides 2–11 done on 2026-11-28 (toy-example slide removed). Plan table in `Presentation-memo.md`. **No backup slides for now** (decided 2026-11-27).

## Next steps (in this order)
1. **Go in depth into the results and critique slides (10–14)**: read the Step 8 Report and validate it (HV ranks + "main pattern", the 3 hypotheses, reason 1 + the Compete check table, "At equal cost"); I must be able to defend every number. Tell Claude what is wrong, unclear or hard to defend; then remove the "draft" labels and update `Slides.md` if needed.
2. Generate the .pptx from `Slides.md`, then finish it in Canva.
3. Prepare the answers to likely questions (metaphor table, real-life examples, Monte Carlo HV, weighted sum: all in the memo).

How we work on slides: Claude proposes a slide in the conversation, I comment, and Claude writes it into `Slides.md` only when I say so. No footers or sources on the slides.

## Presentation facts (teacher, `Presentation's comments.md`)
15 min → **prepare 10–12 min** (the teacher asks questions during the talk). Start with the problem; no GA course explanation; NSGA-II and dominance shown **fast**; a metaphor table; show the results; **compare methods by number of evaluations**; justify everything and link it to the course; say where the data comes from (random uniform); be critical (decoder, penalty, results); small notes on slides.

Decisions taken on 2026-11-26:
- Metaphor table = evolution ↔ EA ↔ our problem (3 columns). **No slide** (changed 2026-11-27): in the memo, for questions.
- **Real-life examples: no slide**, prepared in the memo for questions (cargo truck for the balanced knapsack, project portfolio for the multi-knapsack, and every algorithm piece in truck terms).

Closing sentence (updated 2026-11-27, slide 14): "A promising idea, but not confirmed. In my reproduction, large groups help, at 100–260× the cost of NSGA-II, while the overlap brings no significant gain. Errors and missing details make an exact reproduction impossible; my reproduction makes these 37 choices explicit."

## Results in a few lines (details and all numbers: Step 8 Report)
- **Group size decides, not overlap**: CC-200 and F-200 are best on all 4 problems and never significantly different from each other (HV p = 0.33–0.92); at the same group size the overlap brings no significant gain (only F-100 > CC-100 on balanced-5, p = 0.03).
- **Hypothesis 1** (F best HV): F > NSGA-II yes (F-200 on all 4), F > CC no. **Hypothesis 2** (spread): reversed, NSGA-II is the narrowest, F-200 the widest. **Hypothesis 3** (F contributes most to the union front): no, CC-200 contributes most, F-100 ≈ 0 %.
- **CC-100 vs CC-200**: significantly different (article: not). **F-100 vs F-200**: significantly different (as in the article) but F-200 better (article: F-100).
- **Ranking agreement with the article**: HV 30–60 % of the pairs (50 % = chance).
- **At equal cost NSGA-II is ahead**: after one MOFEA iteration (5–13× NSGA-II's whole budget) the HV is still below NSGA-II's final HV; MOFEA wins only with 100–260× more evaluations.
- **Why (hypothesis, Step 8 Report reason 1)**: in Compete (article and thesis), each candidate is either one subpopulation's best (its context with ONE group re-optimised) or a global solution with one bit changed → a solution is re-optimised on one group per iteration ("reach" = group size per iteration); the overlap adds groups and evaluations, not reach.
- **Check of the hypothesis** (saved runs, `outputs/compete_check_output.txt`): 200-groups after 10 iterations vs 100-groups after 20 (same reach, 2000 bit positions) → **66–90 % of the HV gap disappears**, with 4× fewer evaluations; a small gap remains (significant in 4/8 cases). Supports the hypothesis, doesn't prove it.
- Other possible reasons (untested): MOFEA budget from the literal reading (500 individuals, 100 generations per call), scored sets (final population vs archive), unknown spread formula/scale, constraint handling (decoder), one random instance.

## Files
| File | Content |
|---|---|
| `Slides.md` | **the slides**: instructions for the deck generator, contents of slides 1–15, speaker notes |
| `Slides.pptx` | the deck built from `Slides.md` (native shapes and tables, notes included), to import into Canva |
| `Presentation-memo.md` | the slide plan, points for the critique, metaphor table, real-life examples, Monte Carlo HV explanation, "why not sum the objectives" |
| `Presentation's comments.md` | the teacher's comments and instructions (from other students' presentations) + my closing sentence |
| `figures/` | **copies** of the figures for the slides (if a script is rerun, the originals in the Step folders are newer) |
| `figures/step8_hv_evaluations.png` | HV against evaluations, mean ± std over 10 runs (slide 9) |
| `figures/step8_fig2_fronts.png` | 3-D fronts of the 3-objective problems (article's Fig. 2, backup) |
| `figures/step7_groups.png` | the overlapping groups of F-100 / F-200 (slide 6) |
| `figures/step6_hv_evaluations.png`, `step7_hv_evaluations.png` | seed 0: HV against evaluations + global set size per iteration |
| `figures/step6_decoder_bias.png` | fraction of 1-bits dropped by the decoder per group (backup, critique) |
| `figures/article's tables.png` | screenshot of the article's Tables I–VIII (with the underlines) |
| `outputs/step8_output.txt` | all 10-run numbers: Tables I–III, pair agreement, ANOVA + t-tests, all-pairs p-values, Tables IV–VIII, cost |
| `outputs/step6_output.txt`, `step7_output.txt` | seed-0 numbers, debug checks, timing |
| `outputs/compete_check.py` + `_output.txt` | the Compete check (script by Claude, not yet in `step8.py`: open decision) |
| `../Article-ambiguities.md` | the 37 ambiguous points with our choices (critique slide) |
| `../README.md` | project step table + every assumption (#1–49) with its basis |

## Open decisions
- Add the Compete check as a cell of `../Step8-experiments/step8.py` (so that I can rerun it)? Not decided.
- Validate the three Report drafts.

## How Claude must work with me (rules from these sessions)
- Every decision written down with its basis and **asked before applying**; long computations only when I say go.
- When I ask "is it possible …?", **answer only, don't implement**.
- No unrequested additions; optional features written so I can decide to use them.
- The rest: `../../CLAUDE.md` and Claude's memory.

## Practical
- Python: `C:\Users\emile\AppData\Local\Programs\Python\Python312\python.exe` (numpy 2.5.4, matplotlib 3.11.2, scipy 1.18.1).
- `step6.py` / `step7.py` / `step8.py`: `# %%` cells in the Interactive Window (or headless: `MPLBACKEND=Agg python step8.py`); `step8.py` ≈ 7 min (HV curves ≈ 5 min), `SHOW_ALL_PAIRS = True`.
- Runs: `python run_experiments.py --workers 14` in `../Step8-experiments/` (all saved; relaunching does nothing).
- Plot colours fixed per algorithm (NSGA-II blue, CC-100 orange, CC-200 green, F-100 red, F-200 purple) in every figure.
