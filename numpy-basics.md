# numpy reference

```python
import numpy as np
```

## Creation
| Code | Result |
|---|---|
| `np.array([1.8, 3.3, 0.2])` | `array([1.8, 3.3, 0.2])` |
| `np.zeros(4)` | `array([0., 0., 0., 0.])` |
| `np.zeros(4, dtype=int)` | `array([0, 0, 0, 0])` |
| `np.zeros((50, 2))` | 50 × 2 array of `0.` |
| `np.ones(3)` | `array([1., 1., 1.])` |
| `np.ones(3, dtype=bool)` | `array([True, True, True])` |
| `np.arange(5)` | `array([0, 1, 2, 3, 4])` |
| `np.array(my_list)` | list → array |
| `a.tolist()` | array → list (returns a new list) |
| `a.copy()` | independent copy |

## Attributes
| Code | Result |
|---|---|
| `len(a)` | number of elements (1-D) / rows (2-D) |
| `a.shape` | dimensions, e.g. `(10,)`, `(500, 1000)` |
| `a.dtype` | element type |

## Random (`rng = np.random.default_rng(seed)`)
| Code | Result |
|---|---|
| `rng.uniform(0.1, 100, size=10)` | 10 floats in [0.1, 100) |
| `rng.integers(0, 2, size=10)` | 10 ints in {0, 1} |
| `rng.integers(0, 2, size=(50, 10))` | 50 × 10 array of ints in {0, 1} |
| `rng.integers(1, 10)` | one int in {1, …, 9} (high excluded) |
| `rng.random()` | one float in [0, 1) |
| `rng.random(10)` | 10 floats in [0, 1) |
| `rng.choice(50, size=2, replace=False)` | 2 distinct ints in {0, …, 49} |

## Element-wise operations
`a = np.array([1, 2, 3])`, `b = np.array([10, 20, 30])`

| Code | Result |
|---|---|
| `a + b` | `array([11, 22, 33])` |
| `a * b` | `array([10, 40, 90])` |
| `a * 2` | `array([2, 4, 6])` |
| `-a` | `array([-1, -2, -3])` |
| `1 - x` (x binary) | flips 0 ↔ 1 |
| `a > 1` | `array([False,  True,  True])` |
| `~mask` | inverts a boolean array |
| `np.concatenate((a, b))` | `array([1, 2, 3, 10, 20, 30])` |

## Reductions
| Code | Result |
|---|---|
| `a.sum()` | sum of all elements |
| `a.sum(axis=1)` / `a.sum(axis=0)` | 2-D: sum of each row / of each column |
| `a.max()`, `a.min()` | largest / smallest value |
| `a.argmax()`, `a.argmin()` | index of the largest / smallest value |
| `a.mean()`, `a.std()` | mean, standard deviation |
| `np.all(a > 0)` | True if every element satisfies the condition |
| `np.any(a > 0)` | True if at least one element satisfies it |
| `np.array_equal(a, b)` | True if same shape and same elements |

## Dot product: `np.dot(a, b)` / `a @ b`
| Shapes | Result |
|---|---|
| vector · vector | Σ aᵢbᵢ (one number) |
| matrix · vector | one number per row: row i · vector |
| matrix · matrix | matrix product |

```python
np.dot(VALUES, x)     # total value of individual x
pop @ WEIGHTS         # total weight of each row of pop
```
Faster when both arrays are float.

## Indexing (1-D)
`a = np.array([5, 6, 7, 8, 9])`

| Code | Result |
|---|---|
| `a[0]`, `a[-1]` | `5`, `9` |
| `a[1:3]` | `array([6, 7])` (view, end excluded) |
| `a[:2]` | `array([5, 6])` |
| `a[[0, 3]]` | `array([5, 8])` (copy) |
| `a[a > 6]` | `array([7, 8, 9])` |
| `a[mask]` | elements where `mask` is True (copy) |
| `a[mask] = v` | assigns only where `mask` is True |
| `np.flatnonzero(mask)` | indices of the True / non-zero elements |

## Indexing (2-D)
`a[rows, columns]`

| Code | Result |
|---|---|
| `pop[0]` | row 0 |
| `pop[:, 3]` | column 3 |
| `pop[1, 3]` | element (1, 3) |
| `pop[[0, 3]]` | rows 0 and 3 |
| `pop[mask]` | rows where `mask` (1-D, one entry per row) is True |
| `results[mask, 0]` | column 0, rows where `mask` is True |
| `results[:, 1] = 5` | assigns column 1 |
| `np.flatnonzero(pop)` | positions of the non-zero elements in the **flattened** array |

## Common errors
| Code | Problem | Correct |
|---|---|---|
| `if a == b:` | `a == b` is an array → error | `np.array_equal(a, b)` |
| `my_list.remove(arr)`, `arr in my_list` | use `==` → error | boolean mask |
| `child = parent` | same array, not a copy | `parent.copy()` |
| `s = a[1:3]` | view: modifying `s` modifies `a` | `a[1:3].copy()` |
| `x = a.copy` | `x` is the method | `a.copy()` |
| `a.tolist()` alone | result discarded | `a = a.tolist()` |
| `results[:, 0] = v[mask]` | sizes differ → broadcast error | `results[mask, 0] = v[mask]` |
| `np.flatnonzero(pop[mask])` | flattened positions, not row numbers | `np.flatnonzero(mask)` |
| `p1[:cut] + p2[cut:]` | adds element by element | `np.concatenate((p1[:cut], p2[cut:]))` |
| `rng.integers(0, 1)` | always 0 (high excluded) | `rng.integers(0, 2)` |
| `np.append` in a loop | copies the whole array each time | fill a pre-allocated array, or append to a list then `np.array(...)` |
