import matplotlib.pyplot as plt
import numpy as np


# We are going to work with (values in [0.1, 100], weights in [0.1, 5], capacity = total weight / 2)


def generate_instance(n, seed):
    """Return a random instance of n items: [capacity, values, weights]."""
    rng = np.random.default_rng(seed) 

    values = rng.uniform(0.1, 100, size=n).round(2)
    weights = rng.uniform(0.1, 5, size=n).round(2)
    capacity = weights.sum()/2
    instance = [capacity, values, weights]
    return instance

def generate_all_pop(n):
    """Return all 2**n bit strings in a 2D numpy array"""
    all_pop = np.zeros((2**n, n), dtype=int)
    for i in range(2**n):
        number = i 
        for j in range(n):
            if number >= 2**(n-1-j):
                all_pop[i,j] = 1
                number -= 2**(n-1-j)
    return all_pop

CAPACITY, VALUES, WEIGHTS = generate_instance(10, 42) #seed = 42 
INSTANCE = [CAPACITY, VALUES, WEIGHTS]

ALL_POP = generate_all_pop(10)

def evaluate_ind(ind):
    """Return the -value and the weight of the individual """
    return -(VALUES * ind).sum(), (WEIGHTS * ind).sum()


def evaluate_pop(pop):
    """Return an array of each individual's evaluation in the given population"""
    results = np.zeros((len(pop), 2))
    for i in range(len(pop)):          
        results[i] = evaluate_ind(pop[i])
    return results

results = evaluate_pop(ALL_POP)
feasible_results = results[results[:, 1] <= CAPACITY]


def dominates(x, y):
    """Return True if the objective vector x dominate y"""
    n = len(x)
    is_dominating = False
    for i in range(n):
        if x[i] > y[i]:
            return False
        elif x[i] < y[i]:
            is_dominating = True
    return is_dominating



def pareto_front(points):
    """returns the non-dominated points of a given list"""
    n = len(points)
    non_dominated_points = []
    for i in range(n):
        j = 0
        is_non_dominated = True
        while is_non_dominated and j < n:
            if dominates(points[j],points[i]):
                is_non_dominated = False
            j += 1
        if is_non_dominated:
            non_dominated_points.append(points[i])
    return non_dominated_points

non_dominated_points = pareto_front(feasible_results)



to_plot = np.array(non_dominated_points)

# all feasible solutions first (grey), so the front is drawn on top of them
plt.scatter(feasible_results[:, 1], -feasible_results[:, 0], color="grey", s=10, label="feasible solutions")
# Pareto front (red)
plt.scatter(to_plot[:, 1], -to_plot[:, 0], color="red", label="Pareto front")
# capacity limit: every point must be on the left of this line
plt.axvline(CAPACITY, color="black", linestyle=":", label="capacity")

plt.xlabel("weight")
plt.ylabel("value")
plt.legend()
plt.show()