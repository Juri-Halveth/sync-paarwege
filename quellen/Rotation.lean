import Init

namespace HALVETH.Rotation

universe u
variable {Q : Type u}

-- U,V are the state transformations of words u,v read left to right.
-- Applying the written word uv therefore means V after U.
def power (f : Q → Q) : Nat → Q → Q
  | 0, x => x
  | Nat.succ k, x => f (power f k x)

def Resets (f : Q → Q) : Prop := ∃ z, ∀ q, f q = z

theorem shiftIdentity (U V : Q → Q) (k : Nat) (q : Q) :
    power (fun x => U (V x)) (Nat.succ k) q =
    U (power (fun x => V (U x)) k (V q)) := by
  induction k with
  | zero => rfl
  | succ _k ih => exact congrArg (fun z => U (V z)) ih

theorem resetAfterRotation (U V : Q → Q) (k : Nat)
    (h : Resets (power (fun x => V (U x)) k)) :
    Resets (power (fun x => U (V x)) (Nat.succ k)) :=
  Exists.elim h (fun z same =>
    Exists.intro (U z) (fun q =>
      Eq.trans (shiftIdentity U V k q) (congrArg U (same (V q)))))

theorem twiceSuffices (U V : Q → Q) (h : Resets (fun x => V (U x))) :
    Resets (power (fun x => U (V x)) 2) :=
  resetAfterRotation U V 1 h

#print axioms shiftIdentity
#print axioms resetAfterRotation
#print axioms twiceSuffices
end HALVETH.Rotation
