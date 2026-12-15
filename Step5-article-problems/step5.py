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


ARTICLE_SETTINGS = {
    "pop_size": 500,
    "n_generations": 100,
    "tournament_size": 5,
    "crossover_rate": 0.95,
    "mutation_ind_prob": 0.2,       
    "mutation_bit_prob": 1 / 1000,
    "constraint_handling": "decoder",
}

N_ITEMS = 1000
INSTANCE_SEED = 42      # seed of the item data 
RUN_SEED = 0            # seed of the algorithm's randomness


multi_3_knapsack_problem = pb.make_multi_knapsack(N_ITEMS, 3, INSTANCE_SEED)
multi_5_knapsack_problem = pb.make_multi_knapsack(N_ITEMS, 5, INSTANCE_SEED)
balanced_3_knapsack_problem = pb.make_balanced_knapsack(N_ITEMS, 3, INSTANCE_SEED)
balanced_5_knapsack_problem = pb.make_balanced_knapsack(N_ITEMS, 5, INSTANCE_SEED)


# %% The 4 NSGA-II runs

start = time.perf_counter()
multi_3_results = ns.run_nsga2(multi_3_knapsack_problem, ARTICLE_SETTINGS, np.random.default_rng(RUN_SEED))
multi_3_time = time.perf_counter() - start
print(f"multi-3:    {multi_3_time:.1f} s")

start = time.perf_counter()
multi_5_results = ns.run_nsga2(multi_5_knapsack_problem, ARTICLE_SETTINGS, np.random.default_rng(RUN_SEED))
multi_5_time = time.perf_counter() - start
print(f"multi-5:    {multi_5_time:.1f} s")

start = time.perf_counter()
balanced_3_results = ns.run_nsga2(balanced_3_knapsack_problem, ARTICLE_SETTINGS, np.random.default_rng(RUN_SEED))
balanced_3_time = time.perf_counter() - start
print(f"balanced-3: {balanced_3_time:.1f} s")

start = time.perf_counter()
balanced_5_results = ns.run_nsga2(balanced_5_knapsack_problem, ARTICLE_SETTINGS, np.random.default_rng(RUN_SEED))
balanced_5_time = time.perf_counter() - start
print(f"balanced-5: {balanced_5_time:.1f} s")


problems = [multi_3_knapsack_problem, multi_5_knapsack_problem, balanced_3_knapsack_problem, balanced_5_knapsack_problem]
results = [multi_3_results, multi_5_results, balanced_3_results, balanced_5_results]


# %% Main table

def results_table(problems, results, n_samples):
    """Print one row per problem, scored on the final population:
    distinct non-dominated points, MC hypervolume ± standard error, spread.
    
    HV and spread use normalised objective vectors, with ref = (1, ..., 1).
    Return the three lists (non_dom_counts, HVs, SEs), in the order of problems.
    """
    HVs = []
    SEs = []
    non_dom_counts = []
    for problem, result in zip(problems, results):
        objective_vectors = result[1]                         # raw objective vectors of the final population
        points = pb.normalise(objective_vectors, problem)     # every objective in [0, 1], ref = ones
        ref = np.ones(problem["n_objectives"])

        non_dom_counts.append(len(met.nondominated_unique(objective_vectors)))
        hv, se = met.hypervolume_mc(points, ref, n_samples, np.random.default_rng(RUN_SEED))
        HVs.append(hv)
        SEs.append(se)
        spread = met.spread(points)

        print(f"{problem['name']:<13} non-dom {non_dom_counts[-1]:>4}"
              f"   HV {hv:.3f} +/- {se:.1e}   spread {spread:.2f}")
    return non_dom_counts, HVs, SEs


print(f"\nMain table (final population, n_samples = 10_000, run seed {RUN_SEED})")
results_table(problems, results, 10_000)


# %% Plots per generation
def hv_history(rank1_history, problem, n_samples, rng):
    """Return a list with the MC hypervolume of the rank-1 points of each generation
    (index t = generation t), on normalised objectives with ref = (1, ..., 1).
    Only the HV estimate is kept, not its standard error.
    """
    ref = np.ones(problem["n_objectives"])
    hvs = []
    for points in rank1_history:                          
        hv, se = met.hypervolume_mc(pb.normalise(points, problem), ref, n_samples, rng)
        hvs.append(hv)
    return hvs


def plot_generations(problems, results, pop_size, n_samples):
    """One column per problem. Row 0: HV of the rank-1 points per generation.
    Row 1: number of rank-1 individuals in R_t per generation, with a dashed line at pop_size.
    """
    fig, axes = plt.subplots(2, len(problems), figsize=(16, 7))
    for j, (problem, result) in enumerate(zip(problems, results)):
        rank1_history, front1_sizes = result[2], result[3]

        hvs = hv_history(rank1_history, problem, n_samples, np.random.default_rng(RUN_SEED))
        axes[0, j].plot(range(len(hvs)), hvs)
        axes[0, j].set_title(problem["name"])
        axes[0, j].set_xlabel("generation")
        axes[0, j].set_ylabel("HV (normalised)")

        axes[1, j].plot(range(len(front1_sizes)), front1_sizes)        # the nan at generation 0 is skipped
        axes[1, j].axhline(pop_size, linestyle="--", color="grey", label="pop_size")
        axes[1, j].set_xlabel("generation")
        axes[1, j].set_ylabel("front 1 of $R_t$ (individuals)")
        axes[1, j].legend()

    fig.suptitle(f"NSGA-II, article settings (instance seed {INSTANCE_SEED}, run seed {RUN_SEED}, "
                 f"HV with n_samples = {n_samples})")
    plt.tight_layout()
    plt.show()


plot_generations(problems, results, ARTICLE_SETTINGS["pop_size"], 10_000)


# %% Settings comparison on multi-3 
# Each variant changes ONE setting of ARTICLE_SETTINGS; dict(d, key=value) copies d and overwrites key.
VARIANTS = {
    "0.2, 1/n_items, decoder": ARTICLE_SETTINGS,
    "1, 0.2, decoder": dict(ARTICLE_SETTINGS, mutation_ind_prob=1, mutation_bit_prob=0.2),
    "0.2, 1/n_items, death penalty": dict(ARTICLE_SETTINGS, constraint_handling="penalty"),
}

MUTATION_VARIANTS = {
    "0.05, 1/n_items, decoder": dict(ARTICLE_SETTINGS, mutation_ind_prob=0.05),
    "0.1, 1/n_items, decoder": dict(ARTICLE_SETTINGS, mutation_ind_prob=0.1),
    "0.15, 1/n_items, decoder": dict(ARTICLE_SETTINGS, mutation_ind_prob=0.15),
    "0.2, 1/n_items, decoder": ARTICLE_SETTINGS,
    "0.25, 1/n_items, decoder": dict(ARTICLE_SETTINGS, mutation_ind_prob=0.25),
    "0.3, 1/n_items, decoder": dict(ARTICLE_SETTINGS, mutation_ind_prob=0.3)
}

def compare_settings(problem, variants, n_samples):
    """Run NSGA-II on problem once per variant (fresh generator with RUN_SEED each time,
    so every run starts from the same initial population) and plot their HV per generation
    on the same axes.
    Print, for each variant, its setting's label, the HV at generation 0 and the final HV ± standard error.
    """
    ref = np.ones(problem["n_objectives"])
    plt.figure(figsize=(8, 5))
    print(f"\nSettings comparison - {problem['name']}, run seed {RUN_SEED}, n_samples = {n_samples}")
    for label, settings in variants.items():
        print(f" {label}")
        result = ns.run_nsga2(problem, settings, np.random.default_rng(RUN_SEED))

        hvs = hv_history(result[2], problem, n_samples, np.random.default_rng(RUN_SEED))
        plt.plot(range(len(hvs)), hvs, label=label)

        final_points = pb.normalise(result[1], problem)            # final population (penalised rows = ref: ignored by HV)
        hv, se = met.hypervolume_mc(final_points, ref, n_samples, np.random.default_rng(RUN_SEED))
        print(f"      HV at generation 0: {hvs[0]:.4f}   final HV: {hv:.4f} +/- {se:.1e}")

    plt.title(f"{problem['name']}: effect of one setting (HV with n_samples = {n_samples})")
    plt.xlabel("generation")
    plt.ylabel("HV of the rank-1 points (normalised)")
    plt.legend()
    plt.tight_layout()
    plt.show()


compare_settings(multi_3_knapsack_problem, MUTATION_VARIANTS, 10_000)

# %%
