# P2 Endpoint Presentation

Independent Lean formalization of representative endpoint-presentation
identities and weight inequalities for the P2 semigroup project.

## Verification

Toolchain: leanprover/lean4:v4.35.0-rc4

The current module contains four declarations reported by Lean as having
no axiomatic dependencies:

- degree_AB0
- weight_AB0
- degree_E0B0
- weight_E0B0

These are verified representative results. They do not establish the
complete fourteen-relation presentation, rewrite termination, uniqueness
of normal forms, or equality with the full toric ideal.

## Build

From this directory:

    lean P2EndpointCore.lean

See evidence/ for the recorded verification output and source hash.
