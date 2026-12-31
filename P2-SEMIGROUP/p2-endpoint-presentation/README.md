# P2 Endpoint Presentation

Independent Lean formalization for the P2 endpoint presentation.

Governance: FROZEN / EXACT / NO PROMOTION
Publication: BLOCKED
promotable=false

Toolchain: leanprover/lean4:v4.35.0-rc4

## Exact verified scope

- Degree identities and weight inequalities for all 14 endpoint relations.
- Rewrite termination on arbitrary monomials, 15 rules incl. derived.
- Degree preservation under contextual rewriting.
- Irreducible characterization and Type I or Type II classification.
- Irreducibles of equal degree are equal.
- Every monomial reaches an irreducible normal form.
- Equal-degree monomials reach a common irreducible normal form.
- RewriteEqv x y iff degree x = degree y.
- degreeQuotientMap is an additive bijection from Quotient rewriteSetoid
  to DegreeImage, the attainable degree image.

Unique reachable irreducible normal form is derivable exactly from
exists_irred, reach_degree, and irreducible_degree_unique.

## Boundaries

The target DegreeImage is not all of Z^5.
Full toric ideal equality remains OPEN.
General-n presentation remains CONJECTURAL.
Nothing in this directory promotes the claim or unblocks publication.

## Evidence

Clean rebuild receipt:
evidence/degree-quotient-clean-rebuild-001

The receipt contains 18 Lean sources, build.log, source.sha256,
LEAN_VERSION.txt, LEAN_TOOLCHAIN.txt, and SHA256SUMS.
Root copies match receipt source.sha256.
Final theorem axioms: propext, Classical.choice, Quot.sound.
No sorryAx was reported in the clean rebuild receipt.

See STATUS.md for the exact claim table.
