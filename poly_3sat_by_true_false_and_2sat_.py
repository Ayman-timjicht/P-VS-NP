"""
Polynomial true / false + 2-SAT walk.

This does not test every combination of the variables.

For each contradictory variable:
  1. Set the variable true, reduce the clauses, and solve 2-SAT
     when every remaining clause has length at most 2.
  2. Set the variable false, reduce the clauses, and solve 2-SAT
     in the same way.
  Those two checks are polynomial.

If one value solves the formula, the remaining variables are completed
by that 2-SAT assignment and the algorithm reports SOLVED.

If neither value can be finished by 2-SAT yet, keep the first value
that leaves a consistent formula and repeat the same two checks on
the new contradictory variables, until the formula is solved or both
values fail.

If both values of the current variable fail, continue the same
polynomial calculations on the related variables: each related
variable is set true, then false, the clauses are reduced, and the
two-check walk finishes the remaining related variables.

Each variable is tested two times in one walk. Continuing once for
each related variable keeps the whole procedure polynomial.

A result is SOLVED only when every original clause has a true literal.
"""

from __future__ import annotations

import itertools
import random
from typing import List, Optional, Sequence, Tuple

from poly_matrix_satisfy import (
    Assignment,
    Clause,
    Literal,
    Matrix,
    complete_assignment,
    eliminate_pure_literals,
    every_clause_satisfied,
    fmt_clause,
    fmt_lit,
    is_two_sat,
    lit_value,
    matrix_to_clauses,
    reduce_by_assignment,
    two_sat_solve,
    variable_counts,
)

EXAMPLES = {
    "middle 3x3": [
        [1, 1, -1],
        [2, -2, -2],
        [3, -3, -3],
    ],
    "unique 3x7": [
        [1, 1, 1, 1, -1, -1, -1],
        [2, 2, -2, -2, 2, -2, -2],
        [3, -3, 3, -3, 3, 3, -3],
    ],
    "unsat 3x8": [
        [1, 1, 1, 1, -1, -1, -1, -1],
        [2, 2, -2, -2, 2, 2, -2, -2],
        [3, -3, 3, -3, 3, -3, 3, -3],
    ],
    "middle plus pure x4, 3x4": [
        [1, 1, -1, 4],
        [2, -2, -2, 4],
        [3, -3, -3, 4],
    ],
    "four contradictory variables, 3x6": [
        [1, 1, -1, -1, 2, -2],
        [2, -2, 3, -3, 3, 4],
        [3, 4, 4, -4, -4, -3],
    ],
    "six contradictory variables, 3x8": [
        [1, 1, -1, 2, -2, 4, -4, 5],
        [2, -2, 3, 3, -3, 5, -5, 6],
        [3, 4, 4, -4, 5, 6, -6, -6],
    ],
    "five variables, every clause must be satisfied, 3x16": [
        [-3, -3, 1, -2, -3, 2, 3, -1, -2, 2, 1, -4, -4, -3, -1, 5],
        [-1, 1, -3, 5, 1, -4, -5, 5, -1, 1, -2, -1, -3, 4, 3, 2],
        [-4, 4, -4, 4, -5, -5, 4, -4, -3, 4, -4, -2, 1, 2, 5, 4],
    ],
}


def shorten_clause(clause: Sequence[Literal]) -> Clause:
    uniq: Clause = []
    for lit in clause:
        if lit not in uniq:
            uniq.append(lit)
    return uniq


def shorten_all(clauses: Sequence[Sequence[Literal]]) -> List[Clause]:
    return [shorten_clause(clause) for clause in clauses]


def formula_is_two_sat(clauses: Sequence[Sequence[Literal]]) -> bool:
    return is_two_sat(shorten_all(clauses))


def contradictory_variables(clauses: Sequence[Sequence[Literal]]) -> List[int]:
    counts = variable_counts(clauses)
    rows = []
    for var, row in counts.items():
        if row["positive"] > 0 and row["negative"] > 0:
            gap = abs(row["positive"] - row["negative"])
            freq = row["positive"] + row["negative"]
            rows.append((gap, freq, -var, var))
    rows.sort(reverse=True)
    return [var for _gap, _freq, _neg, var in rows]


def solve_two_sat_now(
    clauses: Sequence[Sequence[Literal]],
    forced: Assignment,
    original: Sequence[Sequence[Literal]],
    steps: List[str],
    counter: List[int],
) -> Optional[Assignment]:
    counter[0] += 1
    short = shorten_all(clauses)
    steps.append(f"solve 2-SAT on {len(short)} clauses")
    sub = two_sat_solve(short) if short else {}
    if sub is None:
        steps.append("2-SAT is not solvable")
        return None
    sigma = complete_assignment(original, {**forced, **sub})
    if every_clause_satisfied(original, sigma):
        steps.append("2-SAT completed the remaining variables; every original clause is satisfied")
        return sigma
    steps.append("2-SAT assignment leaves an original clause unsatisfied")
    return None


def try_value(
    clauses: Sequence[Sequence[Literal]],
    assignment: Assignment,
    var: int,
    value: bool,
    original: Sequence[Sequence[Literal]],
    steps: List[str],
    counter: List[int],
) -> Tuple[str, List[Clause], Assignment, Optional[Assignment]]:
    """
    One polynomial trial: set the variable true or false, then 2-SAT if possible.
    Status is SOLVED, OPEN, or FAIL.
    """
    steps.append(f"set x{var}={'T' if value else 'F'} and reduce")
    reduced = reduce_by_assignment(clauses, var, value)
    if reduced is None:
        steps.append("this value produced an empty clause")
        return "FAIL", [], assignment, None

    trial = dict(assignment)
    trial[var] = value
    reduced, pure = eliminate_pure_literals(reduced, steps)
    trial.update(pure)

    if not reduced:
        sigma = complete_assignment(original, trial)
        if every_clause_satisfied(original, sigma):
            steps.append("no contradictory clause remains; every original clause is satisfied")
            return "SOLVED", [], trial, sigma
        return "FAIL", [], trial, None

    if formula_is_two_sat(reduced):
        sigma = solve_two_sat_now(reduced, trial, original, steps, counter)
        if sigma is not None:
            return "SOLVED", reduced, trial, sigma
        return "FAIL", reduced, trial, None

    steps.append("new contradictory variables remain; 2-SAT is not ready yet")
    return "OPEN", reduced, trial, None


def true_false_walk(
    clauses: Sequence[Sequence[Literal]],
    original: Sequence[Sequence[Literal]],
    steps: List[str],
) -> Tuple[Optional[Assignment], int]:
    remaining, forced = eliminate_pure_literals(clauses, steps)
    assignment = dict(forced)
    two_sat_calls = [0]
    steps.append("keep only the clauses that are still contradictory")

    if not remaining:
        sigma = complete_assignment(original, assignment)
        if every_clause_satisfied(original, sigma):
            return sigma, two_sat_calls[0]
        return None, two_sat_calls[0]

    if formula_is_two_sat(remaining):
        sigma = solve_two_sat_now(remaining, assignment, original, steps, two_sat_calls)
        return sigma, two_sat_calls[0]

    history: List[Tuple[int, bool, bool, List[Clause], Assignment]] = []
    guard = 0
    v_all = len(variable_counts(original))
    limit = 2 * (v_all + 2)
    continues = 0
    continue_limit = v_all * v_all

    while remaining and guard < limit + continue_limit:
        guard += 1
        if formula_is_two_sat(remaining):
            sigma = solve_two_sat_now(remaining, assignment, original, steps, two_sat_calls)
            return sigma, two_sat_calls[0]

        variables = contradictory_variables(remaining)
        if not variables:
            remaining, pure = eliminate_pure_literals(remaining, steps)
            assignment.update(pure)
            continue

        var = variables[0]
        steps.append(f"variable x{var}: try true, then false; two polynomial checks")

        status_t, red_t, asg_t, sigma_t = try_value(
            remaining, assignment, var, True, original, steps, two_sat_calls
        )
        if status_t == "SOLVED":
            return sigma_t, two_sat_calls[0]

        status_f, red_f, asg_f, sigma_f = try_value(
            remaining, assignment, var, False, original, steps, two_sat_calls
        )
        if status_f == "SOLVED":
            return sigma_f, two_sat_calls[0]

        if status_t == "OPEN":
            steps.append(f"x{var}=T is not solved yet; go complete the new variables")
            history.append((var, True, status_f == "OPEN", [list(c) for c in remaining], dict(assignment)))
            remaining, assignment = red_t, asg_t
            continue
        if status_f == "OPEN":
            steps.append(f"x{var}=F is not solved yet; go complete the new variables")
            history.append((var, False, False, [list(c) for c in remaining], dict(assignment)))
            remaining, assignment = red_f, asg_f
            continue

        steps.append(f"both true and false failed for x{var}")
        continued = False
        while history and continues < continue_limit:
            prev_var, kept, other_open, prev_remaining, prev_assignment = history.pop()
            if not other_open:
                continue
            continues += 1
            steps.append(
                f"continue related x{prev_var}: the kept value "
                f"{'T' if kept else 'F'} failed later; now calculate "
                f"x{prev_var}={'F' if kept else 'T'}"
            )
            status_o, red_o, asg_o, sigma_o = try_value(
                prev_remaining,
                prev_assignment,
                prev_var,
                (not kept),
                original,
                steps,
                two_sat_calls,
            )
            if status_o == "SOLVED":
                return sigma_o, two_sat_calls[0]
            if status_o == "OPEN":
                remaining, assignment = red_o, asg_o
                history.append(
                    (prev_var, (not kept), False, prev_remaining, prev_assignment)
                )
                continued = True
                break
        if continued:
            continue
        return None, two_sat_calls[0]

    return None, two_sat_calls[0]


def related_variables(clauses: Sequence[Sequence[Literal]], seed: Sequence[int]) -> List[int]:
    """Variables that share a contradictory clause with the seed variables."""
    related = set(seed)
    changed = True
    while changed:
        changed = False
        for clause in clauses:
            vars_in = {var for var, _pos in clause}
            if vars_in & related and not vars_in <= related:
                related |= vars_in
                changed = True
    return sorted(related)


def continue_related_variables(
    clauses: Sequence[Sequence[Literal]],
    original: Sequence[Sequence[Literal]],
    steps: List[str],
) -> Tuple[Optional[Assignment], int]:
    """
    After a failed two-check walk, continue on each related variable.
    Fix that variable true, then false, and finish the remaining related
    variables with the same polynomial walk. At most 2v walks.
    """
    remaining, forced = eliminate_pure_literals(clauses, steps)
    seeds = contradictory_variables(remaining) if remaining else []
    related = related_variables(remaining, seeds) if remaining else []
    steps.append(
        "continue the calculations for the related variables: "
        + (", ".join(f"x{v}" for v in related) if related else "none")
    )
    total_calls = 0
    for var in related:
        for value in (True, False):
            steps.append(
                f"related x{var}={'T' if value else 'F'}: reduce and continue the two-check walk"
            )
            reduced = reduce_by_assignment(remaining, var, value)
            if reduced is None:
                steps.append("this related value produced an empty clause")
                continue
            trial = dict(forced)
            trial[var] = value
            reduced, pure = eliminate_pure_literals(reduced, steps)
            trial.update(pure)
            if not reduced:
                sigma = complete_assignment(original, trial)
                if every_clause_satisfied(original, sigma):
                    steps.append("related continuation satisfied every original clause")
                    return sigma, total_calls
                continue
            sigma, calls = true_false_walk(reduced, original, steps)
            total_calls += calls
            if sigma is not None:
                merged = complete_assignment(original, {**trial, **sigma})
                if every_clause_satisfied(original, merged):
                    steps.append("related continuation satisfied every original clause")
                    return merged, total_calls
    return None, total_calls


def brute_solve(clauses: Sequence[Sequence[Literal]]) -> Optional[Assignment]:
    variables = sorted(variable_counts(clauses))
    for bits in itertools.product([False, True], repeat=len(variables)):
        sigma = dict(zip(variables, bits))
        if every_clause_satisfied(clauses, sigma):
            return sigma
    return None


def poly_true_false(matrix: Matrix) -> dict:
    clauses = matrix_to_clauses(matrix)
    counts = variable_counts(clauses)
    steps: List[str] = []
    v = len(counts)
    n = len(clauses)

    steps.append("choose uncontradictory statements and simplify the list")
    sigma, two_sat_calls = true_false_walk(clauses, clauses, steps)
    remaining_after_pure, _forced = eliminate_pure_literals(clauses, [])
    n_con = len(contradictory_variables(remaining_after_pure)) if remaining_after_pure else 0
    method = "for each variable try true then false, solve 2-SAT, then complete new variables"
    complexity = f"2 checks per variable, plus at most v^2 related continuations, O(v^2 (v + n)) with v={v}, n={n}"

    if (sigma is None or not every_clause_satisfied(clauses, sigma)) and n_con > 3:
        steps.append("both values of a variable failed; continue on the related variables")
        sigma, extra_calls = continue_related_variables(clauses, clauses, steps)
        two_sat_calls += extra_calls
        method = "two-check walk, then continue true/false 2-SAT on the related variables"
        complexity = f"O(v) related restarts, each polynomial, O(v^3 (v + n)) with v={v}, n={n}"

    if sigma is not None and every_clause_satisfied(clauses, sigma):
        steps.append("SOLVED: every original clause is satisfied")
        return {
            "result": "SOLVED",
            "solution": sigma,
            "method": method,
            "polynomial": True,
            "complexity": complexity,
            "two_sat_calls": two_sat_calls,
            "complete_for_this_matrix": True,
            "counts": counts,
            "clauses": clauses,
            "steps": steps,
        }

    if n_con <= 3:
        steps.append("true and false both failed; no assignment satisfies every clause")
        result = "UNSOLVED"
        complete = True
    else:
        steps.append("the related polynomial continuations stopped before every clause was satisfied")
        result = "NOT_SOLVED_BY_TWO_CHECKS"
        complete = False

    return {
        "result": result,
        "solution": None,
        "method": method,
        "polynomial": True,
        "complexity": complexity,
        "two_sat_calls": two_sat_calls,
        "complete_for_this_matrix": complete,
        "counts": counts,
        "clauses": clauses,
        "steps": steps,
    }


def report(name: str, matrix: Matrix) -> None:
    print("=" * 64)
    print(name)
    solved = poly_true_false(matrix)
    print("counts:")
    for var in sorted(solved["counts"]):
        row = solved["counts"][var]
        print(f"  x{var}: +{row['positive']} -{row['negative']}")
    for step in solved["steps"]:
        print(" ", step)
    print("result:", solved["result"])
    print("method:", solved["method"])
    print("complexity:", solved["complexity"])
    print("2-SAT calls:", solved["two_sat_calls"])
    print("polynomial:", solved["polynomial"])
    if solved["solution"] is not None:
        sigma = solved["solution"]
        print("solution:", " ".join(f"x{v}={'T' if sigma[v] else 'F'}" for v in sorted(sigma)))
        for i, clause in enumerate(solved["clauses"], 1):
            trues = [fmt_lit(lit) for lit in clause if lit_value(lit, sigma) is True]
            status = "SAT" if trues else "FAIL"
            print(f"  C{i} {fmt_clause(clause)} true: {', '.join(trues) or 'NONE'} [{status}]")
        print("every clause satisfied:", every_clause_satisfied(solved["clauses"], sigma))
    print()


def random_matrix(n_vars: int, n_clauses: int, rng: random.Random) -> List[List[int]]:
    cols = []
    for _ in range(n_clauses):
        vs = rng.sample(range(1, n_vars + 1), 3)
        clause = [v if rng.random() < 0.5 else -v for v in vs]
        cols.append(clause)
    return [[cols[j][i] for j in range(n_clauses)] for i in range(3)]


def completeness_sample(n_vars: int, n_clauses: int, trials: int, seed: int) -> Tuple[int, int, int, int]:
    rng = random.Random(seed)
    sat = found = missed = false_solved = 0
    for _ in range(trials):
        matrix = random_matrix(n_vars, n_clauses, rng)
        clauses = matrix_to_clauses(matrix)
        brute = brute_solve(clauses)
        solved = poly_true_false(matrix)
        if brute is None:
            if solved["result"] == "SOLVED":
                false_solved += 1
        else:
            sat += 1
            if solved["result"] == "SOLVED" and every_clause_satisfied(clauses, solved["solution"]):
                found += 1
            else:
                missed += 1
    return sat, found, missed, false_solved


def main() -> None:
    for name, matrix in EXAMPLES.items():
        report(name, matrix)

    print("=" * 64)
    print("check versus brute force")
    for n_vars, n_clauses, trials in ((3, 8, 40), (4, 12, 40), (5, 16, 40), (6, 20, 24)):
        sat, found, missed, false_solved = completeness_sample(n_vars, n_clauses, trials, seed=21)
        print(
            f"  v={n_vars} n={n_clauses} trials={trials}: "
            f"SAT {sat}, found {found}, missed {missed}, false SOLVED {false_solved}"
        )


if __name__ == "__main__":
    main()
