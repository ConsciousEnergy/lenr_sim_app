import Lean

/-!
AxiomReport — `#print axioms` for every public `LenrFormal.*` theorem, as JSON.

Run from `formalization/lean` after `lake build`:

    lake env lean --run scripts/AxiomReport.lean

Consumed by `formalization/scripts/axiom_manifest.py` (L02 / Review 03), which
classifies custom axioms, `sorryAx` and `Lean.ofReduceBool` (`native_decide`)
separately and diffs against the committed `axiom_manifest.json`.
-/

open Lean

def rootPrefix : Name := `LenrFormal

def isLenrModule (m : Name) : Bool :=
  m == rootPrefix || rootPrefix.isPrefixOf m

def axiomsOf (env : Environment) (c : Name) : Array Name :=
  let ((), st) := ((CollectAxioms.collect c).run env).run {}
  st.axioms.qsort Name.lt

def namesJson (ns : Array Name) : Json :=
  Json.arr (ns.map (Json.str ·.toString))

def main : IO Unit := do
  initSearchPath (← findSysroot)
  let env ← importModules #[{ module := rootPrefix }] {} 0
  let modNames := env.header.moduleNames
  let moduleOf (c : Name) : Option Name :=
    (env.getModuleIdxFor? c).map fun idx => modNames[idx.toNat]!
  let mut theorems : Array (Name × Name) := #[]
  let mut declaredAxioms : Array (Name × Name) := #[]
  for (c, info) in env.constants.map₁.toList do
    let some m := moduleOf c | continue
    if !isLenrModule m || c.isInternal || isPrivateName c then continue
    match info with
    | .thmInfo _ => theorems := theorems.push (c, m)
    | .axiomInfo _ => declaredAxioms := declaredAxioms.push (c, m)
    | _ => pure ()
  let byName := fun (a b : Name × Name) => Name.lt a.1 b.1
  let theoremRows := (theorems.qsort byName).map fun (c, m) =>
    Json.mkObj [("name", c.toString), ("module", m.toString),
      ("axioms", namesJson (axiomsOf env c))]
  let axiomRows := (declaredAxioms.qsort byName).map fun (c, m) =>
    Json.mkObj [("name", c.toString), ("module", m.toString)]
  let modules := (modNames.filter isLenrModule).qsort Name.lt
  IO.println <| Json.compress <| Json.mkObj
    [ ("lean_version", Lean.versionString)
    , ("imported_modules", namesJson modules)
    , ("declared_axioms", Json.arr axiomRows)
    , ("theorems", Json.arr theoremRows) ]
