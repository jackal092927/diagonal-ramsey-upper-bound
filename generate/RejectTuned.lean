import Tuned.Book

namespace Tuned.Proof
def rejectChanges : Bool :=
  match part0.head? with
  | none => false
  | some row =>
    match row.pieces with
    | [z] =>
      let change := fun (q : Piece) => ({row with pieces := [q]} : Strip).ok
      let p := z.l
      row.ok &&
      !({row with pieces := []} : Strip).ok &&
      !({row with i := 511} : Strip).ok &&
      !({row with cap := 0} : Strip).ok &&
      !(change {z with idx := offers.length}) &&
      !(change {z with stop := z.stop-1}) &&
      !(change {z with l := {p with m := 0, n := 0}}) &&
      !(change {z with l := {p with b := p.b+1}}) &&
      !(change {z with l := {p with ia := p.ic}}) &&
      !(change {z with r := {z.r with ic := supportLedger.length}}) &&
      !(change (parsePiece "invalid"))
    | _ => false

example : rejectChanges = true := by native_decide
end Tuned.Proof
