# Verification Status

| Claim | Status |
|---|---|
| Degree identities for all 14 endpoint relations | LEAN_VERIFIED |
| Weight inequalities for all 14 endpoint relations | LEAN_VERIFIED |
| Rewrite termination on arbitrary monomials (15 rules incl. derived) | LEAN_VERIFIED |
| Degree preservation under contextual rewriting | LEAN_VERIFIED |
| Irreducible iff no rule applies (irred_iff) | LEAN_VERIFIED |
| Irreducible implies 15 explicit normal conditions (irred_normal) | LEAN_VERIFIED |
| Irreducible is Type I or Type II (irred_types) | LEAN_VERIFIED |
| Irreducibles of equal degree are equal (irreducible_degree_unique) | LEAN_VERIFIED |
| Unique normal forms | OPEN |
| Full kernel / toric ideal equality | OPEN |
| General-n presentation | CONJECTURAL |

LEAN_VERIFIED applies only to the named declarations in P2EndpointCore.lean
and DegreeRelations.lean. Each is a concrete check of one relation, not a
theorem about arbitrary monomials.
