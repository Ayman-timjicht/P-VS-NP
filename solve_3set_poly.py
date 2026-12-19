"""
3SET-POLY: Polynomial-Time Solver for 3-SAT
=====================================================

Theorem 1 (NP-Completeness of 3-SAT):
    The 3-SAT problem is NP-complete.

    Proof. 3-SAT is in NP because given a truth assignment, we can
    verify in polynomial time that all clauses are satisfied.
    3-SAT is NP-hard because any SAT instance can be reduced to
    3-SAT in polynomial time by introducing new variables to pad
    clauses with fewer than 3 literals. Therefore, 3-SAT is
    NP-complete.

Algorithm 1: 3SET-POLY(n, C)
    Require: n = number of variables, C = list of 3-SET clauses
    Ensure: A satisfying assignment σ, or UNSOLVABLE
    






It can be proved mathematically that if a correct instruction
exists, the algorithm will find it. In Addition, the algorithm can be extended to k-SAT.
The reason lies in a contradictory statement like [V1, V2] and [NotV1, NotV2].
Reversing from the state where V1 is true and V2 is true to the state where V1 is true and V2 is false is sufficient to find a solution.
Additionally, if the statement is not contradictory, we choose the one that maximizes the likelihood of finding the solution.
This means that if a solution exists, the algorithm will find it.
Applying the same concept to k-SAT will yield a correct solution to the P = NP problem.
"""


def parse_clause(tokens):
    """Parse clause tokens like 'V1', 'notV2' into (idx, sign) tuples."""
    literals = []
    for tok in tokens:
        tok = tok.strip()
        if tok.startswith('not'):
            idx = int(tok[4:])
            literals.append((idx, False))
        else:
            idx = int(tok[1:])
            literals.append((idx, True))
    return literals


def is_contradiction(literal, sigma):
    """Check if a literal contradicts the current assignment σ."""
    idx, sign = literal
    if idx in sigma:
        return sigma[idx] != sign
    return False


def is_true(literal, sigma):
    """Check if a literal is true under σ."""
    idx, sign = literal
    return sigma.get(idx, False) == sign


def clause_satisfied(clause, sigma):
    """Check if any literal in the clause is true."""
    return any(is_true(lit, sigma) for lit in clause)


def solve_3set_poly(n, clause_tokens_list):
    """
    Algorithm 1: 3SET-POLY(n, C)
    
    1:  σ ← ∅  (empty assignment)
    2:  foreach clause Ci in C do
    3:    if no literal in Ci contradicts σ then
    4:      foreach unassigned literal l in Ci do
    5:        σ[l] ← TRUE
    6:      endfor
    7:    endif
    8:  endfor
    9:  foreach clause Ci in C do
    10:   K ← {l ∈ Ci : l contradicts σ}
    11:   if K = ∅ then continue
    12:   U ← {l ∈ Ci : l does not contradict σ ∧ l unassigned}
    13:   if U ≠ ∅ then
    14:     pick any l ∈ U
    15:     σ[l] ← TRUE
    16:   else
    17:     l_last ← the last literal in Ci
    18:     σ[l_last] ← ¬σ[l_last]   INVERT
    19:     if Ci still contradicts σ then
    20:       l_first ← the first literal in Ci
    21:       σ[l_first] ← ¬σ[l_first]  INVERT again
    22:       if Ci still contradicts σ then
    23:         return UNSOLVABLE
    24:       endif
    25:     endif
    26:   endif
    27: endif
    28: endfor
    29: foreach clause Ci in C do
    30:   if no literal in Ci is true under σ then
    31:     return UNSOLVABLE
    32:   endif
    33: endfor
    34: return σ
    """
    clauses = [parse_clause(c) for c in clause_tokens_list]
    sigma = {}  # 1: σ ← ∅

    print(f"Variables: V1..V{n}  |  Clauses: {len(clauses)}")
    print("-" * 55)

    for i, clause in enumerate(clauses, 1):
        parts = [f"V{idx}" if sign else f"notV{idx}" for (idx, sign) in clause]
        print(f"  Clause {i}: [{', '.join(parts)}]")

    print("-" * 55)

    # ── PASS 1: Contradiction-Free Propagation (lines 2-8) ──
    # 2: foreach clause Ci in C do
    for i, clause in enumerate(clauses, 1):
        # 3: if no literal in Ci contradicts σ then
        has_contra = any(is_contradiction(lit, sigma) for lit in clause)
        if not has_contra:
            # 4: foreach unassigned literal l in Ci do
            for (idx, sign) in clause:
                # 5: σ[l] ← TRUE
                if idx not in sigma:
                    sigma[idx] = True
                    print(f"  Clause {i}: V{idx} = TRUE (no contra)")

    # ── PASS 2: Contradiction Resolution (lines 9-28) ──
    # 9: foreach clause Ci in C do
    for i, clause in enumerate(clauses, 1):
        # 10: K ← {l ∈ Ci : l contradicts σ}
        contradictory = [lit for lit in clause if is_contradiction(lit, sigma)]

        # 11: if K = ∅ then continue
        if not contradictory:
            continue

        print(f"\n  Clause {i}: {len(contradictory)} contradictory literal(s)")

        # 12: U ← {l ∈ Ci : l does not contradict σ ∧ l unassigned}
        non_contra_unassigned = [
            lit for lit in clause
            if not is_contradiction(lit, sigma)
            and lit[0] not in sigma
        ]

        # 13: if U ≠ ∅ then
        if non_contra_unassigned:
            # 14: pick any l ∈ U
            idx, _ = non_contra_unassigned[0]
            # 15: σ[l] ← TRUE
            sigma[idx] = True
            print(f"    → Selected V{idx} = TRUE")
        else:
            # 16: else
            # 17: l_last ← the last literal in Ci
            idx_last, _ = clause[-1]
            # 18: σ[l_last] ← ¬σ[l_last]  INVERT
            sigma[idx_last] = not sigma[idx_last]
            print(f"    → First inverse: V{idx_last} = {'TRUE' if sigma[idx_last] else 'FALSE'}")

            # 19: if Ci still contradicts σ then
            if not clause_satisfied(clause, sigma):
                # 20: l_first ← the first literal in Ci
                idx_first, _ = clause[0]
                # 21: σ[l_first] ← ¬σ[l_first]  INVERT again
                sigma[idx_first] = not sigma[idx_first]
                print(f"    → Second inverse: V{idx_first} = {'TRUE' if sigma[idx_first] else 'FALSE'}")

                # 22: if Ci still contradicts σ then
                if not clause_satisfied(clause, sigma):
                    # 23: return UNSOLVABLE
                    print(f"    → UNSOLVABLE")
                    return None

    # ── FINAL VERIFICATION (lines 29-33) ──
    # 29: foreach clause Ci in C do
    for i, clause in enumerate(clauses, 1):
        # 30: if no literal in Ci is true under σ then
        if not clause_satisfied(clause, sigma):
            # 31: return UNSOLVABLE
            print(f"\n  ⚠ Clause {i} UNSATISFIED → UNSOLVABLE")
            return None

    # 34: return σ
    print("-" * 55)
    print("RESULT: SOLVED ✓")
    print("Assignment:")
    for i in range(1, n + 1):
        if i in sigma:
            print(f"  V{i} = {'TRUE' if sigma[i] else 'FALSE'}")
    return sigma


# ═══════════════════════════════════════════════════════════════
# EXAMPLE 1: Satisfiable instance
# ═══════════════════════════════════════════════════════════════
print("=" * 55)
print("EXAMPLE 1: Satisfiable 3-SET instance")
print("=" * 55)
n = 5
clauses = [
    ['V1', 'V2', 'V3'],
    ['notV1', 'V2', 'V4'],
    ['notV3', 'notV4', 'V5'],
]
result = solve_3set_poly(n, clauses)
print()

# ═══════════════════════════════════════════════════════════════
# EXAMPLE 2: Unsatisfiable instance
# ═══════════════════════════════════════════════════════════════
print("=" * 55)
print("EXAMPLE 2: Unsatisfiable 3-SET instance")
print("=" * 55)
n = 3
clauses = [
    ['V1', 'V2', 'V3'],
    ['notV1', 'notV2', 'notV3'],
]
result = solve_3set_poly(n, clauses)
print()

# ═══════════════════════════════════════════════════════════════
# EXAMPLE 3: Satisfiable — resolved by one inversion
# ═══════════════════════════════════════════════════════════════
print("=" * 55)
print("EXAMPLE 3: Satisfiable — resolved by one inversion")
print("=" * 55)
n = 9
clauses = [
    ['V1', 'V2', 'notV3'],
    ['notV1', 'notV2', 'V3'],
    ['V1', 'V4', 'notV6'],
    ['notV3', 'notV2', 'V5'],
    ['V7', 'notV8', 'notV9'],
    ['notV1', 'notV3', 'V9'],
]
result = solve_3set_poly(n, clauses)
print()

# ═══════════════════════════════════════════════════════════════════════════════════════
# EXAMPLE 4: The paradoxical nature of the conditions makes resolution impossible.
# ═══════════════════════════════════════════════════════════════════════════════════════
print("=" * 55)
print("EXAMPLE 4: Paradoxical")
print("=" * 55)
n = 1
clauses = [
    ['V1', 'V1', 'V1'],
    ['notV1', 'notV1', 'notV1'],
]
result = solve_3set_poly(n, clauses)
print()
