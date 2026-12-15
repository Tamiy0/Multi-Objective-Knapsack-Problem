# Written by Claude (2026-11-25), Step 8.
"""Run every (algorithm, problem, seed) and save one result file per run, several runs in parallel.

Run it from a terminal (NOT the Interactive Window: on Windows, multiprocessing needs a real script):
    cd "Multi-Objective Knapsack Problem/Step8-experiments"
    python run_experiments.py --workers 12              # all 200 runs, results in results/
    python run_experiments.py --dev --workers 4         # tiny settings, results in results-dev/ (test)
    python run_experiments.py --seeds 0 --workers 12    # only seed 0 (enough for Steps 6-7)

Runs already saved are skipped, so the script can be stopped (Ctrl+C) and started again:
only the runs in progress are lost.

Several sessions (optional): --hours H stops STARTING new runs after H hours; the runs in progress
are finished and saved (so the session ends between H and H + about 1 h), nothing is lost.
    python run_experiments.py --workers 8 --hours 2.5      # then relaunch the same line later
"""
import os

# One thread per process: with W processes in parallel, numpy's own multi-threading
# would start W × (number of cores) threads fighting for the same cores.
# Must be set BEFORE numpy is imported (here and in the worker processes, which inherit it).
for var in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ[var] = "1"

import argparse
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent / "lib"))
import experiment as ex

# Rough relative cost of each algorithm (number of sub-NSGA-II generations per run),
# used to start the long runs first within each seed.
COST = {"F-100": 13, "CC-100": 10, "F-200": 6, "CC-200": 5, "NSGA-II": 0.05}


def work(job):
    """Run one job in a worker process and save it. Return (job, time in s)."""
    algorithm, problem_name, seed, dev, results_dir = job
    result = ex.run_one(algorithm, problem_name, seed, dev=dev)
    ex.save_result(result, results_dir)
    return job, result["time"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--dev", action="store_true", help="tiny settings, results-dev/ folder")
    parser.add_argument("--seeds", type=int, nargs="*", default=ex.SEEDS)
    parser.add_argument("--algorithms", nargs="*", default=list(ex.ALGORITHMS))
    parser.add_argument("--problems", nargs="*", default=ex.PROBLEM_NAMES)
    parser.add_argument("--hours", type=float, default=None,
                        help="optional: start no new run after this many hours (runs in progress are finished)")
    args = parser.parse_args()

    results_dir = HERE / ("results-dev" if args.dev else "results")
    results_dir.mkdir(exist_ok=True)

    # seed 0 first (Steps 6-7 only need seed 0), and inside a seed the long runs first
    jobs = []
    for seed in args.seeds:
        for algorithm in sorted(args.algorithms, key=lambda a: -COST[a]):
            for problem_name in args.problems:
                if not ex.result_path(results_dir, algorithm, problem_name, seed).exists():
                    jobs.append((algorithm, problem_name, seed, args.dev, results_dir))
    print(f"{len(jobs)} runs to do, {args.workers} workers, results in {results_dir}", flush=True)
    if not jobs:
        return

    start = time.perf_counter()
    deadline = None if args.hours is None else start + 3600 * args.hours
    log_path = results_dir / "log.txt"
    with Pool(args.workers) as pool, open(log_path, "a") as log:
        log.write(f"--- start {time.ctime()}: {len(jobs)} runs, {args.workers} workers, hours {args.hours}\n")
        pending = list(jobs)          # runs not started yet (in order)
        running = []                  # runs in progress (AsyncResult objects)
        done = 0
        while pending or running:
            # give a run to every free process, unless the time limit is reached
            time_left = deadline is None or time.perf_counter() < deadline
            while pending and len(running) < args.workers and time_left:
                running.append(pool.apply_async(work, (pending.pop(0),)))
            if not running:           # time limit reached and nothing in progress
                break
            # collect the runs that have finished (get() also re-raises an error from the worker)
            for r in [r for r in running if r.ready()]:
                running.remove(r)
                job, run_time = r.get()
                done += 1
                algorithm, problem_name, seed = job[:3]
                elapsed = time.perf_counter() - start
                line = (f"[{done}/{len(jobs)}] {algorithm:8} {problem_name:11} seed {seed}: "
                        f"{run_time / 60:6.1f} min   (elapsed {elapsed / 3600:.2f} h)")
                print(line, flush=True)
                log.write(line + "\n")
                log.flush()
            time.sleep(1)             # check again in 1 s
    elapsed = (time.perf_counter() - start) / 3600
    if pending:
        print(f"time limit reached after {elapsed:.2f} h: {done} runs done, {len(pending)} left "
              f"→ relaunch the same command to continue")
    else:
        print(f"all done in {elapsed:.2f} h")


if __name__ == "__main__":      # required on Windows: worker processes import this file
    main()
