# Written by Claude (2026-11-25): Step 6, Tasks 10-16 (Task 9 = Claude's regression check, see README).
# %% Setup: imports, settings, problems
import sys
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
sys.path.append(str(HERE.parent / "lib"))
import problems as pb
import nsga2 as ns
import metrics as met
import mofea as mf
import experiment as ex          # settings, run_one, load/save, scoring (shared with Steps 7-8)
import article_values as art

RESULTS_DIR = HERE.parent / "Step8-experiments" / "results"    # main runs are made by Step 8 (D12)
RUN_SEED = 0
ALGS = ["NSGA-II", "CC-100", "CC-200"]
# One fixed colour per algorithm, the same in every panel and every step ("C0" = matplotlib's 1st default colour, …).
# Without it, matplotlib takes the next colour for each new line, so a panel without NSGA-II shifts all the colours.
COLORS = {alg: f"C{k}" for k, alg in enumerate(ex.ALGORITHMS)}      # NSGA-II C0, CC-100 C1, CC-200 C2, F-100 C3, F-200 C4
problems = {name: ex.make_problem(name) for name in ex.PROBLEM_NAMES}


# %% Debug run: tiny settings, CC-100, multi-3
problem = problems["multi-3"]
groups = mf.contiguous_groups(ex.N_ITEMS, 100)
start = time.perf_counter()
a_pop, a_obj, a_hist, g_sizes = mf.run_mofea(problem, groups, ex.DEV_MOFEA_SETTINGS, np.random.default_rng(RUN_SEED))
print(f"debug run: {time.perf_counter() - start:.1f} s, archive {len(a_obj)} points, global sizes {g_sizes}")

# Checks (README)
rounded = a_obj.round(10)
print("no duplicate objective vectors: ", len(np.unique(rounded, axis=0)) == len(rounded))
print("archive non-dominated:          ", np.all(ns.pareto_front(a_obj)))
W, c = problem["constraints"], problem["capacities"]
print("decoded archive feasible:       ", np.all(pb.decode(a_pop, problem) @ W.T <= c + 1e-9))
print("objectives match the genotypes: ", np.allclose(pb.evaluate_pop(a_pop, problem), a_obj))
# archive never gets worse: every point of iteration t is weakly dominated by a point of iteration t+1
# (exact test; the README's "HV never decreases" is the same idea, but with Monte Carlo noise)
never_worse = all(np.all(np.any(np.all(new[:, None, :] <= old[None, :, :], axis=2), axis=0))
                  for old, new in zip(a_hist[:-1], a_hist[1:]))
print("archive never gets worse:       ", never_worse)


# %% Timing: ONE iteration of CC-100 on multi-3 with the article's settings (slow: about 1 min)
one_iteration = dict(ex.MOFEA_SETTINGS, n_iterations=1)
start = time.perf_counter()
mf.run_mofea(problems["multi-3"], groups, one_iteration, np.random.default_rng(RUN_SEED))
t_iter = time.perf_counter() - start
print(f"one CC-100 iteration: {t_iter:.1f} s → one 20-iteration run ≈ {20 * t_iter / 60:.1f} min")


# %% Main runs: load seed 0 of NSGA-II, CC-100, CC-200 (made by Step8-experiments/run_experiments.py)
results = {}
for name in ex.PROBLEM_NAMES:
    for alg in ALGS:
        r = ex.load_result(RESULTS_DIR, alg, name, RUN_SEED)
        if r is None:
            print(f"missing: {alg} {name} seed {RUN_SEED} → run run_experiments.py --seeds 0 first")
        else:
            results[(alg, name)] = r
print(f"{len(results)} / {len(ALGS) * len(ex.PROBLEM_NAMES)} results loaded")


# %% Main table
def main_table(results, algs, problems):
    """One row per (problem, algorithm): non-dominated points (+ Table III), HV ± SE, spread,
    evaluations, time. Scored set: final population (NSGA-II), archive (CC/F): D6."""
    print(f"{'problem':<11} {'algorithm':<8} {'non-dom':>7} {'Tab.III':>7} {'HV':>7} {'± SE':>8} "
          f"{'spread':>7} {'evaluations':>12} {'time':>9}")
    for p_idx, name in enumerate(ex.PROBLEM_NAMES):
        for alg in algs:
            if (alg, name) not in results:
                continue
            r = results[(alg, name)]
            n_nd, hv, se, s = ex.score(r["objectives"], problems[name])
            print(f"{name:<11} {alg:<8} {n_nd:>7} {art.TABLE_III_SIZE[alg][p_idx]:>7} {hv:>7.4f} {se:>8.1e} "
                  f"{s:>7.3f} {r['evaluations_total']:>12,} {r['time'] / 60:>7.1f} min")


main_table(results, ALGS, problems)


# %% Coverage: CC vs NSGA-II (normalised points)
def print_coverage(results, alg_a, alg_b, problems):
    for name in ex.PROBLEM_NAMES:
        if (alg_a, name) not in results or (alg_b, name) not in results:
            continue
        A = pb.normalise(results[(alg_a, name)]["objectives"], problems[name])
        B = pb.normalise(results[(alg_b, name)]["objectives"], problems[name])
        # met.coverage(X1, X2) = fraction of X1 weakly dominated by X2
        print(f"{name:<11} {alg_a} covers {100 * met.coverage(B, A):6.2f} % of {alg_b};   "
              f"{alg_b} covers {100 * met.coverage(A, B):6.2f} % of {alg_a}")


for cc in ["CC-100", "CC-200"]:
    print(f"\n{cc} vs NSGA-II")
    print_coverage(results, cc, "NSGA-II", problems)


# %% Plots: (a) HV against evaluations, (b) global set size per iteration
def plot_hv_and_global(results, algs, problems, title, filename):
    fig, axes = plt.subplots(2, len(ex.PROBLEM_NAMES), figsize=(18, 8))
    for j, name in enumerate(ex.PROBLEM_NAMES):
        for alg in algs:
            if (alg, name) not in results:
                continue
            r = results[(alg, name)]
            hvs = ex.hv_curve(r, problems[name])
            marker = "" if alg == "NSGA-II" else "o"
            axes[0, j].plot(r["evaluations"], hvs, marker=marker, markersize=3, label=alg, color=COLORS[alg])
            if alg != "NSGA-II":
                axes[1, j].plot(range(1, len(r["sizes"]) + 1), r["sizes"], marker="o", markersize=3, label=alg,
                                color=COLORS[alg])
        axes[0, j].set_xscale("log")
        axes[0, j].set_title(name)
        axes[0, j].set_xlabel("function evaluations (log scale)")
        axes[0, j].set_ylabel("HV (normalised)")
        axes[0, j].legend()
        axes[1, j].set_xlabel("MOFEA iteration")
        axes[1, j].set_ylabel("global set size")
        axes[1, j].legend()
    fig.suptitle(title)
    plt.tight_layout()
    plt.savefig(HERE / filename, dpi=120)
    plt.show()


plot_hv_and_global(results, ALGS, problems,
                   f"NSGA-II (rank-1 points per generation) vs CC (archive per iteration), seed {RUN_SEED}",
                   "step6_hv_evaluations.png")


# %% Decoder bias per group: multi-3, CC-100, final archive
def decoder_bias(result, problem, groups):
    """For each group: fraction of its 1-bits that the decoder drops, over all solutions of the archive."""
    pop = result["pop"].astype(int)
    dropped = (pop == 1) & (pb.decode(pop, problem) == 0)
    fractions = []
    for group in groups:
        n_ones = np.count_nonzero(pop[:, group] == 1)
        fractions.append(np.count_nonzero(dropped[:, group]) / n_ones if n_ones > 0 else np.nan)
    return np.array(fractions)


if ("CC-100", "multi-3") in results:
    fractions = decoder_bias(results[("CC-100", "multi-3")], problems["multi-3"], groups)
    print("dropped fraction per group:", np.round(fractions, 3))
    plt.figure(figsize=(7, 4))
    plt.bar(range(len(groups)), fractions)
    plt.xlabel("group (items 100 g … 100 g + 99)")
    plt.ylabel("fraction of 1-bits dropped by the decoder")
    plt.title(f"multi-3, CC-100, final archive (seed {RUN_SEED})")
    plt.tight_layout()
    plt.savefig(HERE / "step6_decoder_bias.png", dpi=120)
    plt.show()

# %%
