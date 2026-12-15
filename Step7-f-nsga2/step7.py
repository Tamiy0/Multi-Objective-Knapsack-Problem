# Written by Claude (2026-11-25): Step 7, F-NSGA-II (MOFEA with overlapping groups).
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
import experiment as ex
import article_values as art

RESULTS_DIR = HERE.parent / "Step8-experiments" / "results"    # main runs are made by Step 8 (D12)
RUN_SEED = 0
ALGS = ["NSGA-II", "CC-100", "CC-200", "F-100", "F-200"]
# One fixed colour per algorithm, the same in every panel and every step ("C0" = matplotlib's 1st default colour, …).
# Without it, matplotlib takes the next colour for each new line, so a panel without NSGA-II shifts all the colours.
COLORS = {alg: f"C{k}" for k, alg in enumerate(ex.ALGORITHMS)}      # NSGA-II C0, CC-100 C1, CC-200 C2, F-100 C3, F-200 C4
problems = {name: ex.make_problem(name) for name in ex.PROBLEM_NAMES}


# %% The overlapping groups (linear grouping, thesis Sec. 5.2.1; D2-D3)
for alg in ["F-100", "F-200"]:
    groups = ex.make_groups(alg)
    owners = np.zeros(ex.N_ITEMS, dtype=int)        # owners[i] = number of groups containing item i
    for group in groups:
        owners[group] += 1
    print(f"{alg}: {len(groups)} groups, sizes {sorted(set(len(g) for g in groups))}, "
          f"first {groups[0][[0, -1]]}, second {groups[1][[0, -1]]}, last {groups[-1][[0, -1]]}; "
          f"items in 1 group: {np.count_nonzero(owners == 1)}, in 2 groups: {np.count_nonzero(owners == 2)}")
    after, total = mf.count_evaluations(groups, ex.MOFEA_SETTINGS)
    print(f"        Compete candidates per iteration: {2 * sum(len(g) for g in groups)}, "
          f"evaluations per run: {total:,}")

# picture of the groups: one horizontal bar per group
fig, axes = plt.subplots(1, 2, figsize=(14, 4))
for ax, alg in zip(axes, ["F-100", "F-200"]):
    for k, group in enumerate(ex.make_groups(alg)):
        ax.barh(k, len(group), left=group[0], height=0.6)
    ax.invert_yaxis()
    ax.set_xlabel("item index")
    ax.set_ylabel("group")
    ax.set_title(f"{alg}: linear grouping, offset {ex.ALGORITHMS[alg][0] - ex.ALGORITHMS[alg][1]}")
plt.tight_layout()
plt.savefig(HERE / "step7_groups.png", dpi=120)
plt.show()


# %% Debug run: tiny settings, F-100, multi-3 (same checks as Step 6)
problem = problems["multi-3"]
groups = ex.make_groups("F-100")
start = time.perf_counter()
a_pop, a_obj, a_hist, g_sizes = mf.run_mofea(problem, groups, ex.DEV_MOFEA_SETTINGS, np.random.default_rng(RUN_SEED))
print(f"debug run: {time.perf_counter() - start:.1f} s, archive {len(a_obj)} points, global sizes {g_sizes}")
rounded = a_obj.round(10)
W, c = problem["constraints"], problem["capacities"]
print("no duplicate objective vectors: ", len(np.unique(rounded, axis=0)) == len(rounded))
print("archive non-dominated:          ", np.all(ns.pareto_front(a_obj)))
print("decoded archive feasible:       ", np.all(pb.decode(a_pop, problem) @ W.T <= c + 1e-9))
never_worse = all(np.all(np.any(np.all(new[:, None, :] <= old[None, :, :], axis=2), axis=0))
                  for old, new in zip(a_hist[:-1], a_hist[1:]))
print("archive never gets worse:       ", never_worse)


# %% Main runs: load seed 0 of the 5 algorithms (made by Step8-experiments/run_experiments.py)
results = {}
for name in ex.PROBLEM_NAMES:
    for alg in ALGS:
        r = ex.load_result(RESULTS_DIR, alg, name, RUN_SEED)
        if r is None:
            print(f"missing: {alg} {name} seed {RUN_SEED} → run run_experiments.py --seeds 0 first")
        else:
            results[(alg, name)] = r
print(f"{len(results)} / {len(ALGS) * len(ex.PROBLEM_NAMES)} results loaded")


# %% Main table (seed 0 only: one run per algorithm, the 10-run tables are in Step 8)
print(f"{'problem':<11} {'algorithm':<8} {'non-dom':>7} {'Tab.III':>7} {'HV':>7} {'Tab.I':>6} "
      f"{'spread':>7} {'Tab.II':>6} {'evaluations':>12} {'time':>9}")
for p_idx, name in enumerate(ex.PROBLEM_NAMES):
    for alg in ALGS:
        if (alg, name) not in results:
            continue
        r = results[(alg, name)]
        n_nd, hv, se, s = ex.score(r["objectives"], problems[name])
        print(f"{name:<11} {alg:<8} {n_nd:>7} {art.TABLE_III_SIZE[alg][p_idx]:>7} {hv:>7.4f} "
              f"{art.TABLE_I_HV[alg][p_idx]:>6.2f} {s:>7.3f} {art.TABLE_II_SPREAD[alg][p_idx]:>6.2f} "
              f"{r['evaluations_total']:>12,} {r['time'] / 60:>7.1f} min")


# %% Coverage matrix of seed 0 (row covers x % of column), with the article's Tables V-VIII
for name in ex.PROBLEM_NAMES:
    if not all((alg, name) in results for alg in ALGS):
        continue
    fronts = [pb.normalise(results[(alg, name)]["objectives"], problems[name]) for alg in ALGS]
    M = 100 * ex.coverage_matrix(fronts)
    print(f"\n{name}: ours (seed 0)  |  article")
    print(" " * 9 + "".join(f"{a:>8}" for a in ALGS) + "  |" + "".join(f"{a:>8}" for a in ALGS))
    for i, alg in enumerate(ALGS):
        ours = "".join("     N/A" if i == j else f"{M[i, j]:8.1f}" for j in range(len(ALGS)))
        theirs = "".join("     N/A" if i == j else f"{art.COVERAGE[name][i, j]:8.1f}" for j in range(len(ALGS)))
        print(f"{alg:<9}{ours}  |{theirs}")


# %% Plots: HV against evaluations, global set size per iteration (5 algorithms, seed 0)
fig, axes = plt.subplots(2, len(ex.PROBLEM_NAMES), figsize=(18, 8))
for j, name in enumerate(ex.PROBLEM_NAMES):
    for alg in ALGS:
        if (alg, name) not in results:
            continue
        r = results[(alg, name)]
        hvs = ex.hv_curve(r, problems[name])
        axes[0, j].plot(r["evaluations"], hvs, marker="" if alg == "NSGA-II" else "o", markersize=3, label=alg,
                        color=COLORS[alg])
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
fig.suptitle(f"HV against evaluations and global set size, seed {RUN_SEED}")
plt.tight_layout()
plt.savefig(HERE / "step7_hv_evaluations.png", dpi=120)
plt.show()

# %%
