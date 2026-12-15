# Written by Claude (2026-11-25): Step 8, analysis of the 10 runs × 5 algorithms × 4 problems.
# The runs themselves are made by run_experiments.py (terminal, in parallel).
# %% Setup: imports, load every saved run
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
sys.path.append(str(HERE.parent / "lib"))
import problems as pb
import metrics as met
import experiment as ex
import article_values as art

RESULTS_DIR = HERE / "results"
ALGS = list(ex.ALGORITHMS)                 # NSGA-II, CC-100, CC-200, F-100, F-200
PROBS = ex.PROBLEM_NAMES                   # balanced-3, balanced-5, multi-3, multi-5
SEEDS = ex.SEEDS
COVERAGE_SEED = 0                          # random choice of the runs compared in Tables IV-VIII (D9)
N_COVERAGE_REPETITIONS = 5                 # article: "5 times" (D9)
SHOW_ALL_PAIRS = True                      # optional: True also prints the paired t-test of ALL 10 pairs (see the README)

problems = {name: ex.make_problem(name) for name in PROBS}
results = ex.load_all(RESULTS_DIR)
missing = [(a, p, s) for a in ALGS for p in PROBS for s in SEEDS if (a, p, s) not in results]
print(f"{len(results)} runs loaded, {len(missing)} missing")


# %% Score every run: non-dominated points, HV ± SE, spread (normalised, ref = 1: D7) (about 1 min)
scores = {}            # (alg, problem, seed) → dict
for key, r in results.items():
    n_nd, hv, se, s = ex.score(r["objectives"], problems[key[1]])
    scores[key] = {"size": n_nd, "hv": hv, "se": se, "spread": s}


def values(metric, alg, prob):
    """The metric over the seeds that are done, in seed order (pairs runs by seed for the t-test)."""
    return np.array([scores[(alg, prob, s)][metric] for s in SEEDS if (alg, prob, s) in scores])


# %% Tables I-III: mean ± std over the runs, next to the article (rank 1 = best)
ARTICLE = {"hv": art.TABLE_I_HV, "spread": art.TABLE_II_SPREAD, "size": art.TABLE_III_SIZE}
TITLES = {"hv": "Table I: hypervolume (higher = better)",
          "spread": "Table II: spread (higher = wider)",
          "size": "Table III: number of non-dominated points"}


def ranks_desc(x):
    """Rank 1 = largest value. [0.2, 0.5, 0.1] → [2, 1, 3]."""
    order = np.argsort(-np.asarray(x))
    r = np.empty(len(x), dtype=int)
    r[order] = np.arange(1, len(x) + 1)
    return r


def print_table(metric):
    print(f"\n{TITLES[metric]}   ours: mean ± std (rank)  |  article (rank)")
    for p_idx, prob in enumerate(PROBS):
        means = [values(metric, a, prob).mean() if len(values(metric, a, prob)) else np.nan for a in ALGS]
        stds = [values(metric, a, prob).std(ddof=1) if len(values(metric, a, prob)) > 1 else np.nan for a in ALGS]
        theirs = [ARTICLE[metric][a][p_idx] for a in ALGS]
        our_rank, their_rank = ranks_desc(means), ranks_desc(theirs)
        print(f"  {prob}")
        for i, a in enumerate(ALGS):
            print(f"    {a:<8} {means[i]:>10.4f} ± {stds[i]:<9.4f} ({our_rank[i]})   |  {theirs[i]:>8} ({their_rank[i]})")


for metric in ["hv", "spread", "size"]:
    print_table(metric)


# %% Do the rankings agree with the article? Fraction of the 10 pairs of algorithms ordered the same way
def pair_agreement(ours, theirs):
    """Fraction of pairs (a, b) where ours and theirs say the same thing about 'a > b'."""
    same, total = 0, 0
    for i in range(len(ours)):
        for j in range(i + 1, len(ours)):
            total += 1
            same += (ours[i] > ours[j]) == (theirs[i] > theirs[j])
    return same / total


for metric in ["hv", "spread", "size"]:
    line = []
    for p_idx, prob in enumerate(PROBS):
        means = [values(metric, a, prob).mean() for a in ALGS]
        theirs = [ARTICLE[metric][a][p_idx] for a in ALGS]
        line.append(f"{prob} {pair_agreement(means, theirs):.0%}")
    print(f"{metric:<7} pairs ordered as in the article: " + ",  ".join(line))


# %% Statistics (D8): one-way ANOVA over the 5 algorithms, then paired t-tests best vs each other
from scipy import stats      # f_oneway: one-way ANOVA; ttest_rel: paired t-test (pairs = same seed)

ALPHA = 0.05
for metric in ["hv", "spread"]:
    print(f"\n{metric}:")
    for prob in PROBS:
        samples = [values(metric, a, prob) for a in ALGS]
        F, p_anova = stats.f_oneway(*samples)
        best = int(np.argmax([s.mean() for s in samples]))
        line = f"  {prob:<11} ANOVA p = {p_anova:.2e}  best = {ALGS[best]:<8}"
        if p_anova < ALPHA:
            tests = []
            for i, a in enumerate(ALGS):
                if i != best:
                    t, p = stats.ttest_rel(samples[best], samples[i])
                    tests.append(f"vs {a} p={p:.1e}{' *' if p < ALPHA else '  '}")
            line += "  t-tests: " + ", ".join(tests)
        else:
            line += "  (no significant difference: no t-test)"
        print(line)
print("\n* = significant at 5 % (best algorithm vs this one, paired by seed)")


# %% Optional (SHOW_ALL_PAIRS): paired t-test p-values of all 10 pairs, next to the article's underlines
# Cell [row a, column b] = p-value of ttest_rel(a, b); the matrix is symmetric (the test is two-sided).
# "U" after an algorithm's name = underlined in the article's Table I (hv) or II (spread) for this problem.
UNDERLINED = {"hv": art.TABLE_I_UNDERLINED, "spread": art.TABLE_II_UNDERLINED}
if SHOW_ALL_PAIRS:
    for metric in ["hv", "spread"]:
        for p_idx, prob in enumerate(PROBS):
            samples = [values(metric, a, prob) for a in ALGS]
            print(f"\n{metric}, {prob}: paired t-test p-values (* < {ALPHA})")
            print(" " * 12 + "".join(f"{a:>11}" for a in ALGS))
            for i, a in enumerate(ALGS):
                cells = []
                for j in range(len(ALGS)):
                    if i == j:
                        cells.append(f"{'-':>11}")
                    else:
                        t, p = stats.ttest_rel(samples[i], samples[j])
                        cells.append(f"{p:>9.1e}{' *' if p < ALPHA else '  '}")
                mark = " U" if UNDERLINED[metric][a][p_idx] else "  "
                print(f"{a:<9}{mark} " + "".join(cells))


# %% Coverage (Tables V-VIII) and contribution to the union front (Table IV): 5 random picks (D9)
rng = np.random.default_rng(COVERAGE_SEED)
picks = []                                     # picks[rep][prob][alg] = seed of the run used
cov_sum = {prob: np.zeros((len(ALGS), len(ALGS))) for prob in PROBS}
contrib_sum = {prob: np.zeros(len(ALGS)) for prob in PROBS}
for rep in range(N_COVERAGE_REPETITIONS):
    picks.append({})
    for prob in PROBS:
        chosen = {a: int(rng.choice(SEEDS)) for a in ALGS}       # one random run per algorithm
        picks[rep][prob] = chosen
        fronts = [pb.normalise(results[(a, prob, chosen[a])]["objectives"], problems[prob]) for a in ALGS]
        cov_sum[prob] += np.nan_to_num(ex.coverage_matrix(fronts))   # diagonal nan → 0
        contrib_sum[prob] += ex.contributions(fronts)

print("Table IV: contribution to the union front (%)   ours  |  article")
for i, a in enumerate(ALGS):
    ours = "".join(f"{100 * contrib_sum[p][i] / N_COVERAGE_REPETITIONS:8.2f}" for p in PROBS)
    theirs = "".join(f"{art.TABLE_IV_CONTRIBUTION[a][k]:8.2f}" for k in range(len(PROBS)))
    print(f"  {a:<8}{ours}  |{theirs}")

for prob in PROBS:
    M = 100 * cov_sum[prob] / N_COVERAGE_REPETITIONS
    print(f"\n{prob}: row covers x % of column   ours  |  article")
    print(" " * 10 + "".join(f"{a:>8}" for a in ALGS) + "  |" + "".join(f"{a:>8}" for a in ALGS))
    for i, a in enumerate(ALGS):
        ours = "".join("     N/A" if i == j else f"{M[i, j]:8.1f}" for j in range(len(ALGS)))
        theirs = "".join("     N/A" if i == j else f"{art.COVERAGE[prob][i, j]:8.1f}" for j in range(len(ALGS)))
        print(f"  {a:<8}{ours}  |{theirs}")


# %% Fig. 2: the fronts of the 3-objective problems (runs of the first coverage repetition: D11)
fig = plt.figure(figsize=(16, 7))
for k, prob in enumerate(["balanced-3", "multi-3"]):
    ax = fig.add_subplot(1, 2, k + 1, projection="3d")
    for a in ALGS:
        seed = picks[0][prob][a]
        P = met.nondominated_unique(results[(a, prob, seed)]["objectives"])   # raw objectives (profit < 0)
        ax.scatter(P[:, 0], P[:, 1], P[:, 2], s=8, label=f"{a} (seed {seed})")
    names = ["-value", "weight", "volume"] if prob.startswith("balanced") else ["-profit 1", "-profit 2", "-profit 3"]
    ax.set_xlabel(names[0])
    ax.set_ylabel(names[1])
    ax.set_zlabel(names[2])
    ax.set_title(prob)
    ax.legend()
plt.tight_layout()
plt.savefig(HERE / "step8_fig2_fronts.png", dpi=120)
plt.show()


# %% HV against evaluations: mean over the 10 runs ± 1 std (about 5 min: one HV per generation/iteration)
fig, axes = plt.subplots(1, len(PROBS), figsize=(20, 4.5))
for j, prob in enumerate(PROBS):
    for a in ALGS:
        runs = [results[(a, prob, s)] for s in SEEDS if (a, prob, s) in results]
        curves = np.array([ex.hv_curve(r, problems[prob]) for r in runs])     # (n_runs, n_points)
        mean, std = curves.mean(axis=0), curves.std(axis=0)
        x = runs[0]["evaluations"]                         # the same for every run of an algorithm
        axes[j].plot(x, mean, label=a)
        axes[j].fill_between(x, mean - std, mean + std, alpha=0.2)
    axes[j].set_xscale("log")
    axes[j].set_title(prob)
    axes[j].set_xlabel("function evaluations (log scale)")
    axes[j].set_ylabel("HV (normalised)")
    axes[j].legend()
fig.suptitle("HV of the scored set against evaluations (mean ± std over the runs)")
plt.tight_layout()
plt.savefig(HERE / "step8_hv_evaluations.png", dpi=120)
plt.show()


# %% Cost: evaluations and mean time per run
print(f"{'algorithm':<9}{'evaluations':>13}{'× NSGA-II':>11}   mean time per run (min): " + "  ".join(PROBS))
base = results[("NSGA-II", PROBS[0], SEEDS[0])]["evaluations_total"]
for a in ALGS:
    ev = results[(a, PROBS[0], SEEDS[0])]["evaluations_total"]
    times = [np.mean([results[(a, p, s)]["time"] for s in SEEDS if (a, p, s) in results]) / 60 for p in PROBS]
    print(f"{a:<9}{ev:>13,}{ev / base:>11.0f}   " + "  ".join(f"{t:10.1f}" for t in times))

# %%
