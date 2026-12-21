# P VS NP

Repository: [https://github.com/Ayman-timjicht/P-VS-NP](https://github.com/Ayman-timjicht/P-VS-NP/tree/main)

This file records the solutions produced by the programs in the repository. A solution is accepted only when every clause has at least one true literal.

## Repository files

| File | Role |
|---|---|
| `poly_3sat_by_true_false_and_2sat_.py` | True / false + 2-SAT solver on a \(3 \times n\) matrix |
| `design_poly_true_false_2sat.md` | Design memo for that solver |
| `solve_3set_poly.py` | 3SET-POLY examples |
| `iteration_stat_study.py` | Iteration study for 3-variable formulas |
| `iteration_stat_study.json` | Stored results of the iteration study |

`poly_3sat_by_true_false_and_2sat_.py` imports helpers from `poly_matrix_satisfy.py`. That helper file must be present to run the matrix solver.

## How to run

```text
py poly_3sat_by_true_false_and_2sat_.py
py solve_3set_poly.py
py iteration_stat_study.py
```

## Matrix encoding

The matrix solver reads a \(3 \times n\) matrix.

- Column \(j\) is clause \(C_j\).
- \(+k\) means \(x_k\).
- \(-k\) means \(\neg x_k\).

## Solutions from `poly_3sat_by_true_false_and_2sat_.py`

### 1. Middle 3x3

Matrix:

```text
[ 1,  1, -1]
[ 2, -2, -2]
[ 3, -3, -3]
```

Result: `SOLVED`

Solution: `x1=T x2=F x3=F`

| Clause | True literal |
|---|---|
| C1 `(x1 \| x2 \| x3)` | `x1` |
| C2 `(x1 \| ~x2 \| ~x3)` | `x1`, `~x2`, `~x3` |
| C3 `(~x1 \| ~x2 \| ~x3)` | `~x2`, `~x3` |

Every clause satisfied: yes

### 2. Unique 3x7

Matrix:

```text
[ 1,  1,  1,  1, -1, -1, -1]
[ 2,  2, -2, -2,  2, -2, -2]
[ 3, -3,  3, -3,  3,  3, -3]
```

Result: `SOLVED`

Solution: `x1=T x2=F x3=T`

| Clause | True literal |
|---|---|
| C1 `(x1 \| x2 \| x3)` | `x1`, `x3` |
| C2 `(x1 \| x2 \| ~x3)` | `x1` |
| C3 `(x1 \| ~x2 \| x3)` | `x1`, `~x2`, `x3` |
| C4 `(x1 \| ~x2 \| ~x3)` | `x1`, `~x2` |
| C5 `(~x1 \| x2 \| x3)` | `x3` |
| C6 `(~x1 \| ~x2 \| x3)` | `~x2`, `x3` |
| C7 `(~x1 \| ~x2 \| ~x3)` | `~x2` |

Every clause satisfied: yes

The only satisfying assignment of this formula is `TFT`.

### 3. Unsat 3x8

Matrix:

```text
[ 1,  1,  1,  1, -1, -1, -1, -1]
[ 2,  2,  2,  2, -2, -2, -2, -2]
[ 3, -3,  3, -3,  3, -3,  3, -3]
```

Result: `UNSOLVED`

No assignment satisfies every clause. The eight clauses forbid all eight assignments of \(x_1, x_2, x_3\).

### 4. Middle plus pure x4, 3x4

Matrix:

```text
[ 1,  1, -1, 4]
[ 2, -2, -2, 4]
[ 3, -3, -3, 4]
```

Result: `SOLVED`

Solution: `x1=T x2=F x3=F x4=T`

| Clause | True literal |
|---|---|
| C1 `(x1 \| x2 \| x3)` | `x1` |
| C2 `(x1 \| ~x2 \| ~x3)` | `x1`, `~x2`, `~x3` |
| C3 `(~x1 \| ~x2 \| ~x3)` | `~x2`, `~x3` |
| C4 `(x4 \| x4 \| x4)` | `x4` |

Every clause satisfied: yes

### 5. Four contradictory variables, 3x6

Matrix:

```text
[ 1,  1, -1, -1,  2, -2]
[ 2, -2,  3, -3,  3,  4]
[ 3,  4,  4, -4, -4, -3]
```

Result: `SOLVED`

Solution: `x1=F x2=F x3=T x4=F`

| Clause | True literal |
|---|---|
| C1 `(x1 \| x2 \| x3)` | `x3` |
| C2 `(x1 \| ~x2 \| x4)` | `~x2` |
| C3 `(~x1 \| x3 \| x4)` | `~x1`, `x3` |
| C4 `(~x1 \| ~x3 \| ~x4)` | `~x1`, `~x4` |
| C5 `(x2 \| x3 \| ~x4)` | `x3`, `~x4` |
| C6 `(~x2 \| x4 \| ~x3)` | `~x2` |

Every clause satisfied: yes

### 6. Six contradictory variables, 3x8

Matrix:

```text
[ 1,  1, -1,  2, -2,  4, -4,  5]
[ 2, -2,  3,  3, -3,  5, -5,  6]
[ 3,  4,  4, -4,  5,  6, -6, -6]
```

Result: `SOLVED`

Solution: `x1=T x2=F x3=T x4=F x5=T x6=F`

| Clause | True literal |
|---|---|
| C1 `(x1 \| x2 \| x3)` | `x1`, `x3` |
| C2 `(x1 \| ~x2 \| x4)` | `x1`, `~x2` |
| C3 `(~x1 \| x3 \| x4)` | `x3` |
| C4 `(x2 \| x3 \| ~x4)` | `x3`, `~x4` |
| C5 `(~x2 \| ~x3 \| x5)` | `~x2`, `x5` |
| C6 `(x4 \| x5 \| x6)` | `x5` |
| C7 `(~x4 \| ~x5 \| ~x6)` | `~x4`, `~x6` |
| C8 `(x5 \| x6 \| ~x6)` | `x5`, `~x6` |

Every clause satisfied: yes

### 7. Five variables, 3x16

Matrix:

```text
[-3, -3,  1, -2, -3,  2,  3, -1, -2,  2,  1, -4, -4, -3, -1,  5]
[-1,  1, -3,  5,  1, -4, -5,  5, -1,  1, -2, -1, -3,  4,  3,  2]
[-4,  4, -4,  4, -5, -5,  4, -4, -3,  4, -4, -2,  1,  2,  5,  4]
```

Result: `SOLVED`

Solution: `x1=F x2=F x3=F x4=T x5=F`

| Clause | True literal |
|---|---|
| C1 `(~x3 \| ~x1 \| ~x4)` | `~x3`, `~x1` |
| C2 `(~x3 \| x1 \| x4)` | `~x3`, `x4` |
| C3 `(x1 \| ~x3 \| ~x4)` | `~x3` |
| C4 `(~x2 \| x5 \| x4)` | `~x2`, `x4` |
| C5 `(~x3 \| x1 \| ~x5)` | `~x3`, `~x5` |
| C6 `(x2 \| ~x4 \| ~x5)` | `~x5` |
| C7 `(x3 \| ~x5 \| x4)` | `~x5`, `x4` |
| C8 `(~x1 \| x5 \| ~x4)` | `~x1` |
| C9 `(~x2 \| ~x1 \| ~x3)` | `~x2`, `~x1`, `~x3` |
| C10 `(x2 \| x1 \| x4)` | `x4` |
| C11 `(x1 \| ~x2 \| ~x4)` | `~x2` |
| C12 `(~x4 \| ~x1 \| ~x2)` | `~x1`, `~x2` |
| C13 `(~x4 \| ~x3 \| x1)` | `~x3` |
| C14 `(~x3 \| x4 \| x2)` | `~x3`, `x4` |
| C15 `(~x1 \| x3 \| x5)` | `~x1` |
| C16 `(x5 \| x2 \| x4)` | `x4` |

Every clause satisfied: yes

This solution is found after the related-variable continuation: keep `x3=F`, then keep `x5=F`.

## Solutions from `solve_3set_poly.py`

### Example 1

Clauses:

```text
[V1, V2, V3]
[notV1, V2, V4]
[notV3, notV4, V5]
```

Result printed by the program: `SOLVED`

```text
V1 = TRUE
V2 = TRUE
V3 = TRUE
V4 = TRUE
V5 = TRUE
```

### Example 2

Clauses:

```text
[V1, V2, V3]
[notV1, notV2, notV3]
```

Result printed by the program: `SOLVED`

```text
V1 = TRUE
V2 = TRUE
V3 = FALSE
```

This assignment satisfies both clauses: `V1` is true in the first clause, and `notV3` is true in the second clause.

### Example 3

Clauses:

```text
[V1, V2, notV3]
[notV1, notV2, V3]
[V1, V4, notV6]
[notV3, notV2, V5]
[V7, notV8, notV9]
[notV1, notV3, V9]
```

Result printed by the program: `SOLVED`

```text
V1 = TRUE
V2 = TRUE
V3 = TRUE
V4 = TRUE
V5 = TRUE
V6 = FALSE
V7 = TRUE
V8 = TRUE
V9 = TRUE
```

### Example 4

Clauses:

```text
[V1, V1, V1]
[notV1, notV1, notV1]
```

Result printed by the program: `UNSOLVABLE`

No value of `V1` satisfies both clauses.

## Solutions from the iteration study

For a 3-variable formula, an assignment is written as three bits for \(x_1 x_2 x_3\).

| Formula | Satisfying assignments |
|---|---|
| middle | `TTF`, `TFT`, `TFF`, `FTF`, `FFT` |
| unique | `TFT` |
| unsat8 | none |
| simple2 | `TTT`, `TFT`, `TFF`, `FTT`, `FTF`, `FFT` |

The middle formula is not solved by `TTT` or `FFF`. Its solutions are the five assignments above.

## Summary

| Instance | Result | Solution |
|---|---|---|
| middle 3x3 | SOLVED | `x1=T x2=F x3=F` |
| unique 3x7 | SOLVED | `x1=T x2=F x3=T` |
| unsat 3x8 | UNSOLVED | none |
| middle plus pure x4 | SOLVED | `x1=T x2=F x3=F x4=T` |
| four contradictory variables | SOLVED | `x1=F x2=F x3=T x4=F` |
| six contradictory variables | SOLVED | `x1=T x2=F x3=T x4=F x5=T x6=F` |
| five variables, 3x16 | SOLVED | `x1=F x2=F x3=F x4=T x5=F` |
| 3SET-POLY example 1 | SOLVED | all five variables TRUE |
| 3SET-POLY example 2 | SOLVED | `V1=TRUE V2=TRUE V3=FALSE` |
| 3SET-POLY example 3 | SOLVED | `V6=FALSE`, the other listed variables TRUE |
| 3SET-POLY example 4 | UNSOLVABLE | none |
