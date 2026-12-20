"""Statistical study: minimize assignment-test iterations on the conversation examples."""

from __future__ import annotations

import itertools
import json
import random
from collections import Counter
from typing import Dict, List, Sequence, Tuple

Literal = Tuple[int, bool]
Clause = Sequence[Literal]
Assignment = Dict[int, bool]

LABELS = ["TTT", "TTF", "TFT", "TFF", "FTT", "FTF", "FFT", "FFF"]


def bits_to_sigma(bits: str) -> Assignment:
    return {i + 1: bits[i] == "T" for i in range(3)}


def all_assignments() -> List[str]:
    return LABELS[:]


def lit_true(lit: Literal, sigma: Assignment) -> bool:
    var, pos = lit
    return sigma[var] if pos else (not sigma[var])


def sat_clause_count(clauses: Sequence[Clause], sigma: Assignment) -> int:
    n = 0
    for clause in clauses:
        if any(lit_true(lit, sigma) for lit in clause):
            n += 1
    return n


def is_solution(clauses: Sequence[Clause], bits: str) -> bool:
    return sat_clause_count(clauses, bits_to_sigma(bits)) == len(clauses)


def iterations(clauses: Sequence[Clause], order: Sequence[str]) -> int:
    for i, bits in enumerate(order, 1):
        if is_solution(clauses, bits):
            return i
    return len(order)


def default_order() -> List[str]:
    return LABELS[:]


def majority_assignment(clauses: Sequence[Clause]) -> str:
    pos = Counter()
    neg = Counter()
    for clause in clauses:
        for var, is_pos in clause:
            if is_pos:
                pos[var] += 1
            else:
                neg[var] += 1
    bits = []
    for var in (1, 2, 3):
        bits.append("T" if pos[var] >= neg[var] else "F")
    return "".join(bits)


def order_majority_first(clauses: Sequence[Clause]) -> List[str]:
    first = majority_assignment(clauses)
    rest = [b for b in LABELS if b != first]
    return [first] + rest


def order_by_clause_score(clauses: Sequence[Clause]) -> List[str]:
    scored = []
    for bits in LABELS:
        score = sat_clause_count(clauses, bits_to_sigma(bits))
        scored.append((-score, LABELS.index(bits), bits))
    scored.sort()
    return [bits for _s, _i, bits in scored]


def jeroslow_wang_assignment(clauses: Sequence[Clause]) -> str:
    weight = { (v, True): 0.0 for v in (1, 2, 3) }
    weight.update({ (v, False): 0.0 for v in (1, 2, 3) })
    for clause in clauses:
        w = 2 ** (-len(clause))
        for lit in clause:
            weight[lit] += w
    bits = []
    for var in (1, 2, 3):
        bits.append("T" if weight[(var, True)] >= weight[(var, False)] else "F")
    return "".join(bits)


def order_jw_first(clauses: Sequence[Clause]) -> List[str]:
    first = jeroslow_wang_assignment(clauses)
    rest = [b for b in LABELS if b != first]
    return [first] + rest


def order_hamming_from_majority(clauses: Sequence[Clause]) -> List[str]:
    start = majority_assignment(clauses)
    def dist(bits: str) -> int:
        return sum(a != b for a, b in zip(bits, start))
    return sorted(LABELS, key=lambda b: (dist(b), LABELS.index(b)))


FORMULAS = {
    "middle": [
        ((1, True), (2, True), (3, True)),
        ((1, True), (2, False), (3, False)),
        ((1, False), (2, False), (3, False)),
    ],
    "unique": [
        ((1, True), (2, True), (3, True)),
        ((1, True), (2, True), (3, False)),
        ((1, True), (2, False), (3, True)),
        ((1, True), (2, False), (3, False)),
        ((1, False), (2, True), (3, True)),
        ((1, False), (2, False), (3, True)),
        ((1, False), (2, False), (3, False)),
    ],
    "unsat8": [
        ((1, s0), (2, s1), (3, s2))
        for s0, s1, s2 in itertools.product([True, False], repeat=3)
    ],
    "simple2": [
        ((1, True), (2, True), (3, True)),
        ((1, False), (2, False), (3, True)),
    ],
}


def formula_solutions(clauses: Sequence[Clause]) -> List[str]:
    return [bits for bits in LABELS if is_solution(clauses, bits)]


def permutation_stats(clauses: Sequence[Clause]) -> Dict[str, float]:
    sols = set(formula_solutions(clauses))
    if not sols:
        return {"min": 8, "max": 8, "mean": 8.0, "median": 8}
    counts = []
    # 8! = 40320
    for order in itertools.permutations(LABELS):
        counts.append(iterations(clauses, order))
    counts.sort()
    n = len(counts)
    return {
        "min": counts[0],
        "max": counts[-1],
        "mean": sum(counts) / n,
        "median": counts[n // 2],
        "p_stop_1": sum(1 for c in counts if c == 1) / n,
    }


def all_3var_formulas():
    base = []
    for signs in itertools.product([True, False], repeat=3):
        base.append(((1, signs[0]), (2, signs[1]), (3, signs[2])))
    formulas = []
    for r in range(0, 9):
        for combo in itertools.combinations(base, r):
            formulas.append(list(combo))
    return formulas


def heuristic_eval(formulas):
    methods = {
        "default_TTT_first": lambda c: default_order(),
        "majority_first": order_majority_first,
        "jw_first": order_jw_first,
        "clause_score": order_by_clause_score,
        "hamming_majority": order_hamming_from_majority,
    }
    out = {}
    for name, builder in methods.items():
        iters = [iterations(f, builder(f)) for f in formulas]
        sat_iters = [iterations(f, builder(f)) for f in formulas if formula_solutions(f)]
        unsat_iters = [iterations(f, builder(f)) for f in formulas if not formula_solutions(f)]
        out[name] = {
            "mean_all": sum(iters) / len(iters),
            "mean_sat": sum(sat_iters) / len(sat_iters) if sat_iters else 0,
            "mean_unsat": sum(unsat_iters) / len(unsat_iters) if unsat_iters else 0,
            "max": max(iters),
            "solved_in_1": sum(1 for x in sat_iters if x == 1),
            "sat_count": len(sat_iters),
        }
    # oracle: try a known solution first if SAT
    oracle = []
    for f in formulas:
        sols = formula_solutions(f)
        oracle.append(1 if sols else 8)
    out["oracle_solution_first"] = {
        "mean_all": sum(oracle) / len(oracle),
        "mean_sat": 1.0,
        "mean_unsat": 8.0,
        "max": 8,
        "solved_in_1": sum(1 for f in formulas if formula_solutions(f)),
        "sat_count": sum(1 for f in formulas if formula_solutions(f)),
    }
    return out


def random_larger(n: int, m: int, trials: int, seed: int):
    rng = random.Random(seed)
    labels = ["".join(bits) for bits in itertools.product("TF", repeat=n)]

    def sigma_of(bits: str) -> Assignment:
        return {i + 1: bits[i] == "T" for i in range(n)}

    def is_sol(clauses, bits):
        sigma = sigma_of(bits)
        return all(any(lit_true(lit, sigma) for lit in clause) for clause in clauses)

    def score(clauses, bits):
        sigma = sigma_of(bits)
        return sum(1 for clause in clauses if any(lit_true(lit, sigma) for lit in clause))

    def maj(clauses):
        pos = Counter(); neg = Counter()
        for clause in clauses:
            for var, is_pos in clause:
                (pos if is_pos else neg)[var] += 1
        return "".join("T" if pos[v] >= neg[v] else "F" for v in range(1, n + 1))

    default = labels[:]
    results = {"default": [], "majority": [], "score": [], "oracle": []}
    sat_n = 0
    for _ in range(trials):
        clauses = []
        for _c in range(m):
            vs = rng.sample(range(1, n + 1), 3)
            clauses.append(tuple((v, rng.choice([True, False])) for v in vs))
        sols = [b for b in labels if is_sol(clauses, b)]
        if sols:
            sat_n += 1
        # default
        it = next((i for i, b in enumerate(default, 1) if is_sol(clauses, b)), len(default))
        results["default"].append(it)
        first = maj(clauses)
        order_m = [first] + [b for b in labels if b != first]
        it = next((i for i, b in enumerate(order_m, 1) if is_sol(clauses, b)), len(order_m))
        results["majority"].append(it)
        order_s = sorted(labels, key=lambda b: (-score(clauses, b), labels.index(b)))
        it = next((i for i, b in enumerate(order_s, 1) if is_sol(clauses, b)), len(order_s))
        results["score"].append(it)
        results["oracle"].append(1 if sols else len(labels))
    def mean(xs):
        return sum(xs) / len(xs)
    return {
        "n": n,
        "m": m,
        "trials": trials,
        "sat": sat_n,
        "space": 2 ** n,
        "mean_default": mean(results["default"]),
        "mean_majority": mean(results["majority"]),
        "mean_score": mean(results["score"]),
        "mean_oracle": mean(results["oracle"]),
        "max_default": max(results["default"]),
        "max_score": max(results["score"]),
    }


def main():
    report = {"examples": {}, "perm": {}, "all256": {}, "larger": []}

    print("=== Example formulas ===")
    for name, clauses in FORMULAS.items():
        sols = formula_solutions(clauses)
        row = {
            "solutions": sols,
            "n_solutions": len(sols),
            "default": iterations(clauses, default_order()),
            "majority": iterations(clauses, order_majority_first(clauses)),
            "jw": iterations(clauses, order_jw_first(clauses)),
            "score": iterations(clauses, order_by_clause_score(clauses)),
            "hamming": iterations(clauses, order_hamming_from_majority(clauses)),
            "majority_bits": majority_assignment(clauses),
            "jw_bits": jeroslow_wang_assignment(clauses),
            "score_order": order_by_clause_score(clauses),
            "scores": {bits: sat_clause_count(clauses, bits_to_sigma(bits)) for bits in LABELS},
        }
        report["examples"][name] = row
        print(name, row)

    print("\n=== All 8! orders on examples ===")
    for name, clauses in FORMULAS.items():
        stats = permutation_stats(clauses)
        report["perm"][name] = stats
        print(name, stats)

    print("\n=== All 256 three-variable formulas ===")
    formulas = all_3var_formulas()
    report["all256"] = heuristic_eval(formulas)
    print(json.dumps(report["all256"], indent=2))

    print("\n=== Larger random instances ===")
    for n, m, trials in [(6, 26, 200), (8, 34, 120), (10, 42, 60)]:
        row = random_larger(n, m, trials, seed=n * 10 + m)
        report["larger"].append(row)
        print(row)

    with open("iteration_stat_study.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)


if __name__ == "__main__":
    main()
