# Claude's check of the Compete hypothesis (Step 8 Report, reason 1), on the saved runs only.
# Prediction: HV(200-groups after 10 iterations) ≈ HV(100-groups after 20 iterations)
# (same "reach": 10 × 200 = 20 × 100 = 2000 bit positions re-optimised per solution).
import sys
from pathlib import Path

import numpy as np
from scipy import stats

PROJ = Path(r"C:\Users\emile\Documents\Coffre principal obsidian\Class Sibiu\Evolutionary computing\Claude\Multi-Objective Knapsack Problem")
sys.path.append(str(PROJ / "lib"))
import experiment as ex
import metrics as met
import problems as pb

results = ex.load_all(PROJ / "Step8-experiments" / "results")
problems = {name: ex.make_problem(name) for name in ex.PROBLEM_NAMES}


def hv(objectives, problem):
    ref = np.ones(problem["n_objectives"])
    value, _ = met.hypervolume_mc(pb.normalise(objectives, problem), ref, ex.HV_SAMPLES,
                                  np.random.default_rng(ex.HV_SEED))
    return value


for big, small in [("CC-200", "CC-100"), ("F-200", "F-100")]:
    print(f"\n{big} after 10 iterations  vs  {small} after 20 iterations   (and {big} after 20, for reference)")
    for prob in ex.PROBLEM_NAMES:
        P = problems[prob]
        big10 = np.array([hv(results[(big, prob, s)]["history"][9], P) for s in ex.SEEDS])
        small20 = np.array([hv(results[(small, prob, s)]["history"][19], P) for s in ex.SEEDS])
        big20 = np.array([hv(results[(big, prob, s)]["history"][19], P) for s in ex.SEEDS])
        ev_big10 = results[(big, prob, 0)]["evaluations"][9]
        ev_small20 = results[(small, prob, 0)]["evaluations"][19]
        t, p = stats.ttest_rel(big10, small20)
        print(f"  {prob:<11} {big}@10: {big10.mean():.4f} ± {big10.std(ddof=1):.4f} ({ev_big10 / 1e6:.2f} M ev.)   "
              f"{small}@20: {small20.mean():.4f} ± {small20.std(ddof=1):.4f} ({ev_small20 / 1e6:.2f} M ev.)   "
              f"paired t-test p = {p:.2f}   | {big}@20: {big20.mean():.4f}")
