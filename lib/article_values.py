# Written by Claude (2026-11-25): the article's Tables I-VIII, copied from _text/Article-2022.txt.
"""Values reported by Peerlinck & Sheppard (2022), to print next to ours.

Columns of Tables I-IV: balanced-3, balanced-5, multi-3, multi-5 (= experiment.PROBLEM_NAMES).
Coverage tables V-VIII: [row a][column b] = "row a covers x % of column b"; rows and columns in the
order NSGA-II, CC-100, CC-200, F-100, F-200; diagonal = nan (N/A).
Table VI (balanced-5) is garbled in the text extraction; it was rebuilt by hand, and all eight tables were
checked against a screenshot of the PDF (Multi-Objective Knapsack Problem/article's tables.png, 2026-11-25): every value matches.
"""
import numpy as np

nan = np.nan
ALGS = ["NSGA-II", "CC-100", "CC-200", "F-100", "F-200"]

TABLE_I_HV = {            # Table I: hypervolume (unknown scale: only rankings are comparable)
    "NSGA-II": [12.18, 12.01, 20.99, 34.16],
    "CC-100":  [12.24, 10.87, 17.30, 28.76],
    "CC-200":  [9.42, 10.40, 15.99, 28.31],
    "F-100":   [12.28, 11.92, 23.09, 39.63],
    "F-200":   [12.22, 11.97, 22.72, 38.56],
}
TABLE_II_SPREAD = {       # Table II: spread indicator (unknown scale)
    "NSGA-II": [38.03, 38.24, 29.55, 32.09],
    "CC-100":  [13.39, 8.15, 5.89, 7.09],
    "CC-200":  [5.77, 8.58, 4.34, 6.76],
    "F-100":   [31.34, 24.18, 15.34, 16.91],
    "F-200":   [33.32, 30.80, 10.39, 10.76],
}
# Underlined cells of Tables I-II ("statistically significant"), read on the screenshot (lost in the text extraction)
TABLE_I_UNDERLINED = {
    "NSGA-II": [False, False, True, True],
    "CC-100":  [False, False, False, False],
    "CC-200":  [False, False, False, False],
    "F-100":   [True, False, True, True],
    "F-200":   [True, False, True, False],
}
TABLE_II_UNDERLINED = {
    "NSGA-II": [True, True, True, True],
    "CC-100":  [False, False, False, False],
    "CC-200":  [False, False, False, False],
    "F-100":   [True, True, True, True],
    "F-200":   [True, True, True, True],
}
TABLE_III_SIZE = {        # Table III: size of the non-dominated solution sets (average of 10 runs)
    "NSGA-II": [166, 519, 16, 38],
    "CC-100":  [482, 521, 21, 61],
    "CC-200":  [156, 476, 28, 53],
    "F-100":   [642, 1334, 8, 14],
    "F-200":   [698, 1383, 5, 9],
}
TABLE_IV_CONTRIBUTION = { # Table IV: % of the union front contributed by each algorithm
    "NSGA-II": [0.64, 14.28, 0.00, 0.00],
    "CC-100":  [42.69, 16.90, 0.00, 0.00],
    "CC-200":  [0.00, 11.70, 0.00, 0.00],
    "F-100":   [12.20, 32.85, 100.00, 98.67],
    "F-200":   [44.47, 24.26, 0.00, 1.13],
}
COVERAGE = {              # Tables V-VIII, in %
    "balanced-3": np.array([          # Table V
        [nan, 83.50, 97.21, 28.14, 10.5],
        [100.00, nan, 100.00, 97.85, 98.24],
        [25.56, 24.92, nan, 31.55, 5.03],
        [85.50, 81.47, 96.12, nan, 35.86],
        [95.76, 78.27, 99.47, 87.02, nan],
    ]),
    "balanced-5": np.array([          # Table VI (reconstructed, see the docstring)
        [nan, 99.25, 99.51, 96.45, 76.19],
        [76.24, nan, 99.02, 95.76, 96.90],
        [64.72, 96.14, nan, 73.48, 90.41],
        [65.06, 98.82, 94.69, nan, 64.42],
        [56.22, 100.00, 100.00, 73.29, nan],
    ]),
    "multi-3": np.array([             # Table VII
        [nan, 100.00, 100.00, 0.00, 0.00],
        [0.00, nan, 59.57, 0.00, 0.00],
        [0.00, 100.00, nan, 0.00, 0.00],
        [100.00, 100.00, 100.00, nan, 100.00],
        [100.00, 100.00, 100.00, 0.00, nan],
    ]),
    "multi-5": np.array([             # Table VIII
        [nan, 100.00, 100.00, 0.00, 1.87],
        [9.40, nan, 80.00, 0.00, 0.00],
        [0.00, 80.00, nan, 0.00, 0.00],
        [100.00, 100.00, 100.00, nan, 100.00],
        [100.00, 100.00, 100.00, 2.50, nan],
    ]),
}
