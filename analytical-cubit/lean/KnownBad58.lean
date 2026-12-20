/-! known-bad v0+57 file for v0+57: "maxsplit 2 changes the first piece", on 'a;b;c' and 'x;;y'. A self-contained copy of
    Split.splitN (no import, like every known-bad file). Both claims must be rejected by decide. -/
def cutKB (s : Char) : List Char → Option (List Char × List Char)
  | [] => none
  | c :: cs => if c = s then some ([], cs) else
      match cutKB s cs with
      | none => none
      | some (a, b) => some (c :: a, b)
def splitKB (s : Char) : Nat → List Char → List (List Char)
  | 0, l => [l]
  | n + 1, l =>
      match cutKB s l with
      | none => [l]
      | some (a, b) => a :: splitKB s n b
theorem two_changes_it : (splitKB ';' 2 ['a', ';', 'b', ';', 'c']).head? ≠ (splitKB ';' 1 ['a', ';', 'b', ';', 'c']).head? := by decide
theorem two_changes_it_too : (splitKB ';' 2 ['x', ';', ';', 'y']).head? ≠ (splitKB ';' 1 ['x', ';', ';', 'y']).head? := by decide
