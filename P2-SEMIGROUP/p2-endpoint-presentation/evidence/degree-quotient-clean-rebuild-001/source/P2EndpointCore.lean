import Lean
set_option autoImplicit false

namespace Aqarion.P2Endpoint

structure Exp where
  a : Nat
  e0 : Nat
  e1 : Nat
  e2 : Nat
  e3 : Nat
  b0 : Nat
  b1 : Nat
  b2 : Nat
  b3 : Nat
  c : Nat
deriving DecidableEq, Repr

def add (x y : Exp) : Exp :=
  ⟨x.a+y.a, x.e0+y.e0, x.e1+y.e1,
   x.e2+y.e2, x.e3+y.e3, x.b0+y.b0,
   x.b1+y.b1, x.b2+y.b2, x.b3+y.b3,
   x.c+y.c⟩

def A : Exp := ⟨1,0,0,0,0,0,0,0,0,0⟩
def E0 : Exp := ⟨0,1,0,0,0,0,0,0,0,0⟩
def E1 : Exp := ⟨0,0,1,0,0,0,0,0,0,0⟩
def E2 : Exp := ⟨0,0,0,1,0,0,0,0,0,0⟩
def E3 : Exp := ⟨0,0,0,0,1,0,0,0,0,0⟩
def B0 : Exp := ⟨0,0,0,0,0,1,0,0,0,0⟩
def B1 : Exp := ⟨0,0,0,0,0,0,1,0,0,0⟩
def B2 : Exp := ⟨0,0,0,0,0,0,0,1,0,0⟩
def B3 : Exp := ⟨0,0,0,0,0,0,0,0,1,0⟩
def C : Exp := ⟨0,0,0,0,0,0,0,0,0,1⟩

def degree (x : Exp) : Int × Int × Int × Int × Int :=
  (Int.ofNat (x.e0+x.b1+x.b2+x.b3+x.c),
   Int.ofNat (x.e1+x.b0+x.b2+x.b3+x.c),
   Int.ofNat (x.e2+x.b0+x.b1+x.b3+x.c),
   Int.ofNat (x.e3+x.b0+x.b1+x.b2+x.c),
   -(Int.ofNat x.a) +
     Int.ofNat (x.b0+x.b1+x.b2+x.b3) +
     2 * Int.ofNat x.c)

def weight (x : Exp) : Nat :=
  4*x.a + 2*(x.e0+x.e1+x.e2+x.e3) +
  4*(x.b0+x.b1+x.b2+x.b3) + x.c

theorem degree_AB0 :
    degree (add A B0) =
    degree (add (add E1 E2) E3) := by decide

theorem weight_AB0 :
    weight (add A B0) >
    weight (add (add E1 E2) E3) := by decide

theorem degree_E0B0 :
    degree (add E0 B0) =
    degree (add A C) := by decide

theorem weight_E0B0 :
    weight (add E0 B0) >
    weight (add A C) := by decide

#print axioms degree_AB0
#print axioms weight_AB0
#print axioms degree_E0B0
#print axioms weight_E0B0

end Aqarion.P2Endpoint
