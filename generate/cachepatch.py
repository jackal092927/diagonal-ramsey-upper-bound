"""Patch Grenfell v3's checker to check distinct supports once per certificate.

Call patch(cert_source, sound_source, [(w,a,b,t), ...]) after rescaling the
mesh. The Book parser must read each Point as m,n,b,e,ia,ic. The support
indices ia,ic are zero-based and the rows are in unscaled integer units.
All rows and every link from every checked point are verified in Lean.
"""
from __future__ import annotations


def _replace(src: str, old: str, new: str) -> str:
    if src.count(old) != 1:
        raise ValueError(f"expected one occurrence of {old!r}")
    return src.replace(old, new)


def _cache(table: list[tuple[int, int, int, int]]) -> str:
    if not table or any(len(row)!=4 or any(x<0 or int(x)!=x for x in row) for row in table):
        raise ValueError("invalid support table")
    strings = [' '.join(str(int(x)) for x in row) for row in table]
    raw = ',\n  '.join('"'+ '|'.join(strings[i:i+200]) + '"' for i in range(0,len(table),200))
    return '''-- The ledger is untrusted. Every entry is tested against every knot,
-- and each Point must retrieve its exact two certified tuples.
abbrev SupportKey := ℕ × ℕ × ℕ × ℕ

def readSupportKey (s : String) : SupportKey :=
  match (s.splitOn " ").map fun n => n.toNat?.getD 0 with
  | [w,a,b,t] => (w,a,b,t)
  | _ => (0,0,0,0)

def supportLedger : List SupportKey :=
  ([''' + raw + '''] : List String).flatMap fun s => (s.splitOn "|").map readSupportKey

def supportArray := supportLedger.toArray

def checkSupportKey (r : SupportKey) : Bool :=
  knots.all (supportTest r.1 r.2.1 r.2.2.1 r.2.2.2)

def supportLink (i w a b t : ℕ) : Bool :=
  decide (supportArray[i]? = some (w,a,b,t))

theorem bracketed :
    indices.all brackets = true ∧ supportLedger.all checkSupportKey = true := by
  native_decide

theorem linked_support {i w a b t : ℕ} (h : supportLink i w a b t = true) :
    knots.all (supportTest w a b t) = true := by
  have he : supportArray[i]? = some (w,a,b,t) := of_decide_eq_true h
  rw [supportArray,List.getElem?_toArray] at he
  exact List.all_eq_true.mp bracketed.2 _ (List.mem_of_getElem? he)

'''


def patch(cert: str, sound: str, table: list[tuple[int,int,int,int]]) -> tuple[str,str]:
    cert = _replace(cert, '  e : ℕ\ndef Point.t', '  e : ℕ\n  ia : ℕ\n  ic : ℕ\ndef Point.t')
    cert = _replace(cert, 'theorem bracketed : indices.all brackets = true := by native_decide', '')
    cert = _replace(cert, 'def budget (p : Point)', _cache(table) + 'def budget (p : Point)')
    cert = _replace(cert, 'knots.all (supportTest S (p.A a) p.b p.t)',
                    'supportLink p.ia S (p.A a) p.b p.t')
    cert = _replace(cert, 'knots.all (supportTest a.o.u (p.C a) p.e p.t)',
                    'supportLink p.ic a.o.u (p.C a) p.e p.t')
    cert = _replace(cert, 'def get (j : ℕ) : Offer := offers.getD j (outer Table.block4.red)',
                    'def offerArray := offers.toArray\ndef get (j : ℕ) : Offer := offerArray[j]?.getD (outer Table.block4.red)')
    sound = _replace(sound, '[get,List.getD,List.getElem?_eq_getElem hj,Option.getD_some]',
                     '[get,offerArray,List.getElem?_toArray,List.getElem?_eq_getElem hj,Option.getD_some]')
    sound = _replace(sound, 'List.all_eq_true.mp bracketed j hj', 'List.all_eq_true.mp bracketed.1 j hj')
    sound = _replace(sound, 'support_ok ht hA', 'support_ok ht (linked_support hA)')
    sound = _replace(sound, 'support_ok ht hC', 'support_ok ht (linked_support hC)')
    return cert, sound
