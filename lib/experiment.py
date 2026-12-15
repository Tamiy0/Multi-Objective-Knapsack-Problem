# Written by Claude (2026-11-25), for Steps 6-8.
"""Shared experiment code: settings, the 5 algorithms, one run → one result file, scoring.

Every script (step6.py, step7.py, step8.py, run_experiments.py) imports its settings from here,
so all the results come from the same settings.
Decisions (D1-D14) are listed in Multi-Objective Knapsack Problem/README.md and in the Step 6-8 READMEs.
"""
import pickle
import time
from pathlib import Path

import numpy as np

import problems as pb
import nsga2 as ns
import metrics as met
import mofea as mf


# ---------------------------------------------------------------------------------------------
# 1. Settings
# ---------------------------------------------------------------------------------------------
N_ITEMS = 1000
INSTANCE_SEED = 42          # item data (one instance per problem, shared by every run: D5)
SEEDS = list(range(10))     # run seeds 0-9 (D5)
HV_SAMPLES = 10_000         # Monte Carlo HV (D7)
HV_SEED = 0                 # every HV call uses a fresh generator with this seed (as in Step 5)

ARTICLE_SETTINGS = {        # Step 5 (article Sec. V.C)
    "pop_size": 500,
    "n_generations": 100,
    "tournament_size": 5,
    "crossover_rate": 0.95,
    "mutation_ind_prob": 0.2,
    "mutation_bit_prob": 1 / N_ITEMS,
    "constraint_handling": "decoder",
}

# MOFEA (CC and F): 20 iterations (article); inside each sub-pop the NSGA-II settings are reused,
# n = 500 individuals, it = 100 generations per call (D1, literal reading).
# mutation_bit_prob is replaced by 1 / len(group) inside run_mofea (D4).
MOFEA_SETTINGS = {"n_iterations": 20, "sub": dict(ARTICLE_SETTINGS)}

# Small settings for debugging (Step 6, Task 10) and for testing the runner
DEV_NSGA2_SETTINGS = dict(ARTICLE_SETTINGS, pop_size=50, n_generations=5)
DEV_MOFEA_SETTINGS = {"n_iterations": 3, "sub": dict(ARTICLE_SETTINGS, pop_size=50, n_generations=5)}

# The 5 algorithms of the article. "groups": (group size, overlap) or None for NSGA-II.
#   CC: disjoint contiguous blocks (Step 6); F: linear grouping with 20 % overlap (Step 7, D2-D3).
ALGORITHMS = {
    "NSGA-II": None,
    "CC-100": (100, 0),
    "CC-200": (200, 0),
    "F-100": (100, 20),
    "F-200": (200, 40),
}
PROBLEM_NAMES = ["balanced-3", "balanced-5", "multi-3", "multi-5"]   # order of the article's tables


def make_problem(name):
    """'multi-3' → make_multi_knapsack(1000, 3, 42), 'balanced-5' → make_balanced_knapsack(1000, 5, 42)."""
    kind, n_obj = name.split("-")
    if kind == "multi":
        return pb.make_multi_knapsack(N_ITEMS, int(n_obj), INSTANCE_SEED)
    return pb.make_balanced_knapsack(N_ITEMS, int(n_obj), INSTANCE_SEED)


def make_groups(algorithm, n_items=N_ITEMS):
    """Groups of a MOFEA algorithm (None for NSGA-II)."""
    if ALGORITHMS[algorithm] is None:
        return None
    size, overlap = ALGORITHMS[algorithm]
    return mf.linear_groups(n_items, size, overlap)      # overlap 0 = contiguous blocks (same groups)


# ---------------------------------------------------------------------------------------------
# 2. One run → one result dict → one file
# ---------------------------------------------------------------------------------------------
def run_one(algorithm, problem_name, seed, dev=False):
    """Run one algorithm once on one problem with np.random.default_rng(seed).

    Return a dict:
      algorithm, problem, seed, dev, time (s),
      pop (uint8 genotypes of the SCORED set: final population for NSGA-II, archive for CC/F: D6),
      objectives (raw objective vectors of pop),
      history (NSGA-II: rank-1 points of generations 0..100; CC/F: archive after iterations 1..20),
      evaluations (one value per history entry: evaluations done at that point),
      evaluations_total,
      sizes (NSGA-II: front-1 sizes of R_t; CC/F: global set size after each Compete).
    """
    problem = make_problem(problem_name)
    rng = np.random.default_rng(seed)
    start = time.perf_counter()

    if ALGORITHMS[algorithm] is None:
        settings = DEV_NSGA2_SETTINGS if dev else ARTICLE_SETTINGS
        pop, objectives, history, sizes = ns.run_nsga2(problem, settings, rng)
        n = settings["pop_size"]
        evaluations = [n * (t + 1) for t in range(len(history))]     # generation t → n + n t
        evaluations_total = evaluations[-1]
    else:
        settings = DEV_MOFEA_SETTINGS if dev else MOFEA_SETTINGS
        groups = make_groups(algorithm)
        pop, objectives, history, sizes = mf.run_mofea(problem, groups, settings, rng)
        evaluations, evaluations_total = mf.count_evaluations(groups, settings)

    return {
        "algorithm": algorithm, "problem": problem_name, "seed": seed, "dev": dev,
        "time": time.perf_counter() - start,
        "pop": pop.astype(np.uint8),          # 1 byte per bit instead of 8 (files 8× smaller)
        "objectives": objectives,
        "history": history,
        "evaluations": evaluations,
        "evaluations_total": evaluations_total,
        "sizes": sizes,
        "settings": settings,
    }


def result_path(results_dir, algorithm, problem_name, seed):
    return Path(results_dir) / f"{algorithm}_{problem_name}_seed{seed}.pkl"


def save_result(result, results_dir):
    Path(results_dir).mkdir(parents=True, exist_ok=True)
    path = result_path(results_dir, result["algorithm"], result["problem"], result["seed"])
    tmp = path.with_suffix(".tmp")
    with open(tmp, "wb") as f:            # write to a temporary file, then rename:
        pickle.dump(result, f)            # a crash in the middle never leaves a half-written .pkl
    tmp.replace(path)


def load_result(results_dir, algorithm, problem_name, seed):
    """The saved result, or None if this run is not done yet."""
    path = result_path(results_dir, algorithm, problem_name, seed)
    if not path.exists():
        return None
    with open(path, "rb") as f:
        return pickle.load(f)


def load_all(results_dir, algorithms=None, problem_names=None, seeds=None):
    """{(algorithm, problem, seed): result} for every run found on disk."""
    algorithms = algorithms or list(ALGORITHMS)
    problem_names = problem_names or PROBLEM_NAMES
    seeds = SEEDS if seeds is None else seeds
    results = {}
    for a in algorithms:
        for p in problem_names:
            for s in seeds:
                r = load_result(results_dir, a, p, s)
                if r is not None:
                    results[(a, p, s)] = r
    return results


# ---------------------------------------------------------------------------------------------
# 3. Scoring (normalised objectives, ref = (1, ..., 1): Step 5, D7)
# ---------------------------------------------------------------------------------------------
def score(objectives, problem):
    """(number of distinct non-dominated points, HV, SE, spread) of a set of raw objective vectors."""
    points = pb.normalise(objectives, problem)
    ref = np.ones(problem["n_objectives"])
    hv, se = met.hypervolume_mc(points, ref, HV_SAMPLES, np.random.default_rng(HV_SEED))
    return len(met.nondominated_unique(objectives)), hv, se, met.spread(points)


def hv_curve(result, problem):
    """HV of every history entry (normalised), aligned with result["evaluations"]."""
    ref = np.ones(problem["n_objectives"])
    hvs = []
    for objectives in result["history"]:
        hv, _ = met.hypervolume_mc(pb.normalise(objectives, problem), ref, HV_SAMPLES,
                                   np.random.default_rng(HV_SEED))
        hvs.append(hv)
    return np.array(hvs)


def coverage_matrix(fronts):
    """fronts: list of raw (or normalised) objective-vector arrays, one per algorithm.
    Cell [row a, column b] = fraction of front b weakly dominated by front a = C(X_b, X_a)
    in the article's formula (assumption #12: "row covers x % of column"). Diagonal = nan.
    """
    k = len(fronts)
    M = np.full((k, k), np.nan)
    for a in range(k):
        for b in range(k):
            if a != b:
                M[a, b] = met.coverage(fronts[b], fronts[a])
    return M


def contributions(fronts):
    """Fraction of the union front made of each front's points (Table IV, assumption #13)."""
    union = met.union_fronts(fronts)
    return np.array([met.contribution(front, union) for front in fronts])
