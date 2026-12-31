#!/usr/bin/env python3
import hashlib
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

PINNED = {
    "P2EndpointCore.lean":
        "15b1b441a3f07a65ecc3e92606db901d62389e10b62e9b94079301a42e121e9b",
    "WeightTermination.lean":
        "1aac670d9f3efeddd86253f4754935ec26f2f98f2e634859095e26ecba1ca2f6",
}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def require(condition, message):
    if not condition:
        raise SystemExit("SPEC_AUDIT_FAIL: " + message)

print("AQARION_AQ_P2_SPEC_001")
print("MODE=SOURCE_PINNED_SPECIFICATION_COMPARISON")

for name, expected in PINNED.items():
    actual = digest(ROOT / name)
    print("SOURCE", name, actual)
    require(actual == expected, name + " hash changed")

script = ROOT / "aq_p2_python_audit001.py"
spec = importlib.util.spec_from_file_location("p2audit", script)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

names = (
    "a", "e0", "e1", "e2", "e3",
    "b0", "b1", "b2", "b3", "c",
)
weights = (4, 2, 2, 2, 2, 4, 4, 4, 4, 1)

require(mod.NAMES == names, "coordinate ordering mismatch")
require(mod.WEIGHTS == weights, "weight coefficients mismatch")

def unit(i):
    return tuple(int(j == i) for j in range(10))

def add(*vectors):
    return tuple(sum(v[i] for v in vectors) for i in range(10))

A = unit(0)
E = [unit(i) for i in range(1, 5)]
B = [unit(i) for i in range(5, 9)]
C = unit(9)

expected = []

for i in range(4):
    expected.append((
        add(A, B[i]),
        add(*(E[j] for j in range(4) if j != i))
    ))

for i in range(4):
    expected.append((add(E[i], B[i]), add(A, C)))

for i, j in (
    (0, 1), (0, 2), (0, 3),
    (1, 2), (1, 3), (2, 3),
):
    remaining = [k for k in range(4) if k not in (i, j)]
    expected.append((
        add(B[i], B[j]),
        add(C, E[remaining[0]], E[remaining[1]])
    ))

expected.append((add(A, A, C), add(*E)))

require(len(expected) == 15, "internal specification rule count")
require(tuple(mod.RULES) == tuple(expected),
        "Python rewrite rules differ from pinned specification")

# Degree images of the ten coordinate basis vectors.
degree_basis = (
    (0, 0, 0, 0, -1),
    (1, 0, 0, 0, 0),
    (0, 1, 0, 0, 0),
    (0, 0, 1, 0, 0),
    (0, 0, 0, 1, 0),
    (0, 1, 1, 1, 1),
    (1, 0, 1, 1, 1),
    (1, 1, 0, 1, 1),
    (1, 1, 1, 0, 1),
    (1, 1, 1, 1, 2),
)

for i, expected_degree in enumerate(degree_basis):
    require(
        tuple(mod.degree(unit(i))) == expected_degree,
        "degree map mismatch at coordinate " + names[i]
    )
    require(
        mod.weight(unit(i)) == weights[i],
        "weight map mismatch at coordinate " + names[i]
    )

# Check degree preservation and strict weight decrease for every rule.
for i, (lhs, rhs) in enumerate(expected, start=1):
    require(mod.degree(lhs) == mod.degree(rhs),
            "degree not preserved by rule " + str(i))
    require(mod.weight(rhs) < mod.weight(lhs),
            "weight does not decrease at rule " + str(i))

print("COORDINATE_ORDER=PASS")
print("WEIGHT_COEFFICIENTS=PASS")
print("DEGREE_BASIS=PASS")
print("RULE_COUNT=15")
print("ORDERED_RULE_COMPARISON=PASS")
print("ALL_RULES_PRESERVE_DEGREE=PASS")
print("ALL_RULES_STRICTLY_DECREASE_WEIGHT=PASS")
print("SPEC_AUDIT_STATUS=PASS")
