# Design Memo: poly_true_false_2sat

## 1. Purpose

`poly_true_false_2sat` reads a 3-SAT instance stored as a \(3 \times n\) matrix and searches for an assignment that satisfies every clause.

The search does not test every combination of the variables. For each contradictory variable it tests two values, true and false, and solves 2-SAT when the reduced formula is 2-SAT. If a later variable fails both values, the same polynomial calculations continue on the related variables.

A result is `SOLVED` only when every original clause has at least one true literal.

## 2. Input

The input is a \(3 \times n\) matrix \(M\).

- \(n\) is the number of clauses.
- Column \(j\) is clause \(C_j\).
- The three rows of that column are the three literals of \(C_j\).

| Matrix entry | Meaning |
|---|---|
| \(+k\) | variable \(x_k\) |
| \(-k\) | negated variable \(\neg x_k\) |
| \(0\) | invalid |

Example:

\[
M =
\begin{bmatrix}
 1 &  1 & -1 \\
 2 & -2 & -2 \\
 3 & -3 & -3
\end{bmatrix}
\]

Decoded clauses:

\[
(x_1 \lor x_2 \lor x_3)
\land
(x_1 \lor \neg x_2 \lor \neg x_3)
\land
(\neg x_1 \lor \neg x_2 \lor \neg x_3)
\]

Let \(v\) be the number of variables and \(n\) the number of clauses.

## 3. Output

| Result | Meaning |
|---|---|
| `SOLVED` | An assignment was found, and every original clause is true |
| `UNSOLVED` | The remaining contradictory variables are at most 3, and both values failed |
| `NOT_SOLVED_BY_TWO_CHECKS` | The polynomial walk and the related continuations stopped before every clause was satisfied |

The program also prints the literal counts, the calculation steps, the complexity, and, when a solution exists, the true literal of every clause.

## 4. Main ideas

### 4.1 Uncontradictory statements

A variable is uncontradictory when it appears with only one polarity.

- If \(x_k\) appears only as \(x_k\), set \(x_k = \top\).
- If \(x_k\) appears only as \(\neg x_k\), set \(x_k = \bot\).

Every clause that contains that true literal is removed. Removing clauses can make another variable uncontradictory, so the simplification repeats.

After this step, only contradictory clauses remain. A contradictory variable appears both as \(x_k\) and as \(\neg x_k\).

### 4.2 Two checks for one variable

For a contradictory variable \(x_k\):

1. Set \(x_k = \top\), reduce the clauses, simplify new uncontradictory variables, then solve 2-SAT if every remaining clause has length at most 2.
2. Set \(x_k = \bot\), and do the same.

Each check is polynomial. 2-SAT is solved by an implication graph and strongly connected components.

### 4.3 When 2-SAT can finish the remaining variables

After one variable is set, 2-SAT applies only when every remaining clause has length at most 2. Clauses that contained the chosen variable become shorter. Clauses that use only other variables can stay length 3. In that case 2-SAT is not ready, and the walk continues on the new contradictory variables.

### 4.4 Related variables

Two variables are related when they appear together in a contradictory clause, or when they are linked through a chain of such clauses.

If both values of the current variable fail, the walk returns to the last related variable whose other value was still open, sets that other value, and repeats the same two checks on the new variables.

The number of these continuations is limited to \(v^2\), so the procedure stays polynomial.

## 5. Algorithm

```
POLY-TRUE-FALSE-2SAT(M)
1. Decode M into clauses C.
2. Simplify every uncontradictory variable and remove the clauses it satisfies.
3. If no clause remains:
     check every original clause.
     if every clause is true: return SOLVED
4. If the remaining formula is 2-SAT:
     solve 2-SAT and check every original clause.
5. Choose the next contradictory variable x_k.
6. Try x_k = true:
     reduce, simplify, and solve 2-SAT if possible.
     if every original clause is true: return SOLVED
7. Try x_k = false:
     reduce, simplify, and solve 2-SAT if possible.
     if every original clause is true: return SOLVED
8. If one value leaves a consistent formula that is not yet 2-SAT:
     keep the first such value and go to step 5 for the new variables.
9. If both values fail:
     continue on the last related variable whose other value is still open.
     repeat from step 5.
     stop continuing after v^2 continuations.
10. If the walk still has no solution and more than 3 contradictory
    variables remain:
      for each related variable, set it true, then false,
      and run the same walk on the remaining clauses.
11. If a found assignment satisfies every original clause: return SOLVED.
12. If at most 3 contradictory variables remain and both values failed:
      return UNSOLVED.
13. Otherwise return NOT_SOLVED_BY_TWO_CHECKS.
```

## 6. Clause condition

A clause is satisfied when at least one of its three literals is true.

The formula is solved when every clause is satisfied.

The program never reports `SOLVED` from a partial check. After 2-SAT, after uncontradictory simplification, and after a related continuation, it scans every original clause.

## 7. Worked continuation

For the \(3 \times 16\) matrix with 5 variables, the walk first keeps \(x_3 = \top\). Then both values of \(x_4\) fail. The related continuation is:

1. Continue \(x_3 = \bot\).
2. Keep \(x_5 = \top\). Both values of \(x_4\) fail again.
3. Continue \(x_5 = \bot\).
4. Complete the remaining variables.

The assignment

\[
x_1 = \bot,\;
x_2 = \bot,\;
x_3 = \bot,\;
x_4 = \top,\;
x_5 = \bot
\]

satisfies every clause, and the program reports `SOLVED`.

## 8. Complexity

One true or false check:

- reduce the clauses: \(O(n)\)
- simplify uncontradictory variables: polynomial in \(v\) and \(n\)
- 2-SAT, when it applies: \(O(v + n)\)

One walk tests two values per variable. With the related continuations limited to \(v^2\), the time is

\[
O\bigl(v^2(v + n)\bigr)
\]

If the first walk fails and the program restarts once for each related variable and each of its two values, the time is

\[
O\bigl(v^3(v + n)\bigr)
\]

Both bounds are polynomial.

Testing every combination of \(v\) variables costs \(O(2^v n)\), which is exponential in \(v\). This design does not use that enumeration.

## 9. Completeness notes

For 3 variables, setting one variable true or false leaves a 2-SAT problem. The two checks then decide that case.

For more than 3 contradictory variables, the walk continues on related variables, and the number of continuations is polynomial. The program accepts a solution only after every original clause is checked.

A general algorithm that is both complete for every 3-SAT matrix and polynomial in the worst case would show that \(P = NP\). This memo describes the polynomial true / false / 2-SAT walk and its related-variable continuation, as implemented in `poly_true_false_2sat.py`.

## 10. Program structure

| Function | Role |
|---|---|
| `eliminate_pure_literals` | Simplify uncontradictory variables |
| `try_value` | One true or false check, then 2-SAT if possible |
| `true_false_walk` | Two checks per variable, then continue related variables |
| `related_variables` | Collect variables linked by contradictory clauses |
| `continue_related_variables` | Restart the walk after fixing one related variable |
| `every_clause_satisfied` | Accept a solution only when every clause is true |
| `poly_true_false` | Run the full procedure on a \(3 \times n\) matrix |

Run:

```
py poly_true_false_2sat.py
```

## 11. Test matrices

| Matrix | Expected result |
|---|---|
| middle 3x3 | `SOLVED` |
| unique 3x7 | `SOLVED` |
| unsat 3x8 | `UNSOLVED` |
| middle plus pure \(x_4\) | `SOLVED` |
| four contradictory variables | `SOLVED` |
| six contradictory variables | `SOLVED` |
| five variables, \(3 \times 16\) | `SOLVED` after related continuation |

On every `SOLVED` result, the printed clause list must show a true literal in every clause.
