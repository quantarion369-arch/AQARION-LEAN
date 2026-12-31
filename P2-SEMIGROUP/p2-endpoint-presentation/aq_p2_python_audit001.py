#!/usr/bin/env python3
"""AQARION AQ-P2-PY-001: exact bounded rewrite-system audit."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

NAMES = (
    "a", "e0", "e1", "e2", "e3",
    "b0", "b1", "b2", "b3", "c",
)

WEIGHTS = (4, 2, 2, 2, 2, 4, 4, 4, 4, 1)

EXPECTED_HASHES = {
    "NormalFormExists.lean":
        "b1c866bee4ea39be88dc24fe7a11ae641e84fa67a6dfa9dd64f95e7e66b647ff",
    "WeightTermination.lean":
        "1aac670d9f3efeddd86253f4754935ec26f2f98f2e634859095e26ecba1ca2f6",
    "NormalUnique.lean":
        "3efa5751477584790257061f075bbab56feb5e2e5e680d7995da37b5eedcf866",
    "Irreducible.lean":
        "be3b7083ddd237fe4b17f7f2300ae7fc04d40a28d729500786c747cc641d3a9a",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def unit(i: int) -> tuple[int, ...]:
    return tuple(1 if j == i else 0 for j in range(10))


def add(*vectors: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(sum(v[i] for v in vectors) for i in range(10))


A = unit(0)
E = [unit(i) for i in range(1, 5)]
B = [unit(i) for i in range(5, 9)]
C = unit(9)


def make_rules():
    rules = []

    # A + B_i -> sum of the other three E variables.
    for i in range(4):
        rhs = add(*(E[j] for j in range(4) if j != i))
        rules.append((add(A, B[i]), rhs))

    # E_i + B_i -> A + C.
    for i in range(4):
        rules.append((add(E[i], B[i]), add(A, C)))

    # B_i + B_j -> C + the two remaining E variables.
    for i, j in (
        (0, 1), (0, 2), (0, 3),
        (1, 2), (1, 3), (2, 3),
    ):
        remaining = [k for k in range(4) if k not in (i, j)]
        rules.append((
            add(B[i], B[j]),
            add(C, E[remaining[0]], E[remaining[1]])
        ))

    # 2A + C -> E0 + E1 + E2 + E3.
    rules.append((add(A, A, C), add(*E)))

    return rules


RULES = make_rules()


def weight(x):
    return sum(a * b for a, b in zip(x, WEIGHTS))


def degree(x):
    a, e0, e1, e2, e3, b0, b1, b2, b3, c = x

    return (
        e0 + b1 + b2 + b3 + c,
        e1 + b0 + b2 + b3 + c,
        e2 + b0 + b1 + b3 + c,
        e3 + b0 + b1 + b2 + c,
        -a + b0 + b1 + b2 + b3 + 2 * c,
    )


def successors(x):
    """Yield (one-based rule number, resulting expression)."""
    for index, (lhs, rhs) in enumerate(RULES, start=1):
        if all(x[i] >= lhs[i] for i in range(10)):
            y = tuple(x[i] - lhs[i] + rhs[i] for i in range(10))
            yield index, y


def enumerate_states(bound):
    """Enumerate every nonnegative 10-vector with weight <= bound."""
    result = []
    current = [0] * 10

    def visit(i, remaining):
        if i == 10:
            result.append(tuple(current))
            return

        wi = WEIGHTS[i]
        for value in range(remaining // wi + 1):
            current[i] = value
            visit(i + 1, remaining - value * wi)

        current[i] = 0

    visit(0, bound)
    return result


def vector_text(x):
    return ",".join(str(v) for v in x)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-weight", type=int, default=12)
    parser.add_argument(
        "--out",
        default="evidence/python-audit-001"
    )
    args = parser.parse_args()

    if not 0 <= args.max_weight <= 30:
        raise SystemExit("STOP: choose a weight bound between 0 and 30")

    root = Path.cwd()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    print("AQARION_AQ_P2_PY_001")
    print("MODE=EXACT_INTEGER_BOUNDED_ENUMERATION")
    print("PYTHON=STANDARD_LIBRARY_ONLY")
    print("MAX_WEIGHT=", args.max_weight)

    # Bind this experiment to the source files previously audited.
    source_hashes = {}

    for name, expected in EXPECTED_HASHES.items():
        path = root / name
        if not path.is_file():
            raise SystemExit("STOP: missing source file " + name)

        actual = sha256(path)
        source_hashes[name] = actual
        print("SOURCE", name, actual)

        if actual != expected:
            raise SystemExit(
                "STOP: source hash mismatch for " + name
            )

    core = root / "P2EndpointCore.lean"
    if not core.is_file():
        raise SystemExit("STOP: P2EndpointCore.lean missing")

    source_hashes["P2EndpointCore.lean"] = sha256(core)
    print(
        "SOURCE P2EndpointCore.lean",
        source_hashes["P2EndpointCore.lean"]
    )

    # Audit the 15 defining rules.
    if len(RULES) != 15:
        raise SystemExit("FAIL: rule count is not 15")

    rule_rows = []
    rule_degree_failures = []
    rule_weight_failures = []

    for i, (lhs, rhs) in enumerate(RULES, start=1):
        wl, wr = weight(lhs), weight(rhs)
        degree_ok = degree(lhs) == degree(rhs)
        decrease_ok = wr < wl

        if not degree_ok:
            rule_degree_failures.append(i)
        if not decrease_ok:
            rule_weight_failures.append(i)

        rule_rows.append({
            "rule": i,
            "lhs": vector_text(lhs),
            "rhs": vector_text(rhs),
            "lhs_weight": wl,
            "rhs_weight": wr,
            "degree_preserved": degree_ok,
            "strict_weight_decrease": decrease_ok,
        })

    # Enumerate the complete finite weight-bounded state space.
    states = enumerate_states(args.max_weight)
    states.sort(key=lambda x: (weight(x), x))
    state_set = set(states)

    normal_forms = {}
    transition_count = 0
    transition_degree_failures = 0
    transition_weight_failures = 0
    terminal_states = []

    # Every successor has smaller weight, so its result has
    # already been computed when this dynamic program reaches x.
    for x in states:
        outgoing = list(successors(x))
        transition_count += len(outgoing)

        for rule_id, y in outgoing:
            if y not in state_set:
                raise SystemExit(
                    "FAIL: successor escaped the bounded state space"
                )
            if degree(x) != degree(y):
                transition_degree_failures += 1
            if weight(y) >= weight(x):
                transition_weight_failures += 1

        if not outgoing:
            normal_forms[x] = frozenset((x,))
            terminal_states.append(x)
            continue

        descendants = set()

        for rule_id, y in outgoing:
            if y not in normal_forms:
                raise SystemExit(
                    "FAIL: dynamic-programming order is invalid"
                )
            descendants.update(normal_forms[y])

        normal_forms[x] = frozenset(descendants)

    # Test uniqueness of irreducible descendants for each state.
    multi_normal_form_states = [
        x for x in states if len(normal_forms[x]) > 1
    ]

    # Test that degree determines the irreducible descendant.
    terminal_by_degree = defaultdict(set)
    normal_forms_by_degree = defaultdict(set)

    for x in terminal_states:
        terminal_by_degree[degree(x)].add(x)

    for x in states:
        normal_forms_by_degree[degree(x)].update(normal_forms[x])

    terminal_degree_violations = {
        d: sorted(v) for d, v in terminal_by_degree.items()
        if len(v) > 1
    }

    degree_fiber_violations = {
        d: sorted(v) for d, v in normal_forms_by_degree.items()
        if len(v) > 1
    }

    max_nf_per_state = max(
        (len(v) for v in normal_forms.values()),
        default=0
    )

    max_nf_per_degree = max(
        (len(v) for v in normal_forms_by_degree.values()),
        default=0
    )

    # Write the full bounded state census.
    with (out / "states.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.writer(f)
        writer.writerow([
            "coordinates", "weight", "degree",
            "successor_count", "normal_forms",
            "normal_form_count"
        ])

        for x in states:
            nfs = sorted(normal_forms[x])
            writer.writerow([
                vector_text(x),
                weight(x),
                vector_text(degree(x)),
                sum(1 for _ in successors(x)),
                json.dumps([vector_text(y) for y in nfs]),
                len(nfs),
            ])

    with (out / "rules.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(rule_rows[0].keys())
        )
        writer.writeheader()
        writer.writerows(rule_rows)

    report = {
        "project": "AQARION",
        "experiment": "AQ-P2-PY-001",
        "status": "PASS" if (
            not rule_degree_failures
            and not rule_weight_failures
            and not transition_degree_failures
            and not transition_weight_failures
            and not multi_normal_form_states
            and not terminal_degree_violations
            and not degree_fiber_violations
        ) else "FAIL",
        "method": "exact integer exhaustive bounded enumeration",
        "max_weight": args.max_weight,
        "coordinate_order": list(NAMES),
        "weight_coefficients": list(WEIGHTS),
        "rule_count": len(RULES),
        "state_count": len(states),
        "transition_count": transition_count,
        "terminal_state_count": len(terminal_states),
        "degree_class_count": len(terminal_by_degree),
        "rule_degree_failures": rule_degree_failures,
        "rule_weight_failures": rule_weight_failures,
        "transition_degree_failures": transition_degree_failures,
        "transition_weight_failures": transition_weight_failures,
        "states_with_multiple_normal_forms":
            len(multi_normal_form_states),
        "terminal_degree_violations":
            len(terminal_degree_violations),
        "degree_fiber_violations":
            len(degree_fiber_violations),
        "max_normal_forms_per_state": max_nf_per_state,
        "max_normal_forms_per_degree": max_nf_per_degree,
        "source_sha256": source_hashes,
        "scope_warning": (
            "Finite bounded evidence only; not a replacement "
            "for the universal Lean proof."
        ),
    }

    report_path = out / "report.json"
    report_path.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8"
    )

    with (out / "rules.csv").open(
        "r", encoding="utf-8"
    ) as f:
        pass

    print("RULE_COUNT=", len(RULES))
    print("STATE_COUNT=", len(states))
    print("TRANSITION_COUNT=", transition_count)
    print("TERMINAL_STATE_COUNT=", len(terminal_states))
    print("DEGREE_CLASS_COUNT=", len(terminal_by_degree))
    print("MAX_NORMAL_FORMS_PER_STATE=", max_nf_per_state)
    print("MAX_NORMAL_FORMS_PER_DEGREE=", max_nf_per_degree)
    print("MULTIPLE_NORMAL_FORM_STATES=", len(multi_normal_form_states))
    print("TERMINAL_DEGREE_VIOLATIONS=", len(terminal_degree_violations))
    print("DEGREE_FIBER_VIOLATIONS=", len(degree_fiber_violations))
    print("REPORT=", report_path)
    print("AUDIT_STATUS=", report["status"])

    if report["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
