#!/usr/bin/env bash

echo "=== README MD ==="
cat README.md

echo "=== ROOT COPIES MATCH RECEIPT SOURCE SHA ==="
sha256sum -c evidence/degree-quotient-clean-rebuild-001/source.sha256

echo "=== FINAL IMPORTS ==="
grep -n '^import' DegreeQuotientFinal.lean
grep -n '^import' NormalFormExists.lean
grep -n '^import' DegreeEqv.lean

echo "=== DECLARATIONS KEY FILES ==="
grep -nE '^(theorem|lemma|def|instance) ' DegreeEqv.lean
grep -nE '^(theorem|lemma|def|instance) ' DegreeQuotient.lean
grep -nE '^(theorem|lemma|def|instance) ' DegreeQuotientFinal.lean
grep -nE '^(theorem|lemma|def|instance) ' NormalFormExists.lean
grep -nE '^(theorem|lemma|def|instance) ' NormalUnique.lean

echo "=== COMMON NORMAL FORM ==="
grep -n -A8 -B2 'common_normal_form' NormalFormExists.lean

echo "=== EXISTS IRRED ==="
grep -n -A8 -B2 'exists_irred' NormalFormExists.lean

echo "=== REACH DEGREE ==="
grep -n -A8 -B2 'reach_degree' NormalFormExists.lean

echo "=== IRREDUCIBLE DEGREE UNIQUE ==="
grep -n -A8 -B2 'irreducible_degree_unique' NormalUnique.lean

echo "=== DEGREE EQV CORE ==="
grep -n -A10 -B3 -E 'Eqv|Setoid|Quotient|deg' DegreeEqv.lean

echo "=== FINAL ADDITIVE BIJECTION ==="
grep -n -A12 -B3 'degreeQuotientMap_additive_bijection' DegreeQuotientFinal.lean

echo "=== DEGREE EQUALITY CHARACTERIZATION ==="
grep -n -A8 -B2 -E 'deg.*=.*deg|Eqv.*deg|deg.*Eqv' DegreeEqv.lean
grep -n -A8 -B2 -E 'deg.*=.*deg|Eqv.*deg|deg.*Eqv' DegreeQuotientInjective.lean
grep -n -A8 -B2 -E 'deg.*=.*deg|Eqv.*deg|deg.*Eqv' DegreeQuotientFinal.lean

echo "=== SORRY ADMIT RECEIPT ROOT FILES ==="
grep -nwE 'sorry|admit' DegreeAdd.lean DegreeEqv.lean DegreeImageMonoid.lean DegreeMonoid.lean DegreeQuotient.lean DegreeQuotientAdd.lean || echo "NO SORRY ADMIT GROUP 1"
grep -nwE 'sorry|admit' DegreeQuotientFinal.lean DegreeQuotientHom.lean DegreeQuotientInjective.lean DegreeQuotientMonoid.lean Irreducible.lean IrreducibleNormal.lean || echo "NO SORRY ADMIT GROUP 2"
grep -nwE 'sorry|admit' NormalCases.lean NormalFormExists.lean NormalUnique.lean P2EndpointCore.lean StepDegree.lean WeightTermination.lean || echo "NO SORRY ADMIT GROUP 3"

echo "DONE"
