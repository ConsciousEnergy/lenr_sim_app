/-!
AxiomManifest — per-theorem custom-axiom inventory (Review 02 F01 / F02).

Machine-readable companion to `docs/FORMALIZATION/AXIOM_INVENTORY.md`.
Each entry lists the **application** custom axioms expected for an exported
theorem (`RealShim.expZ_strict_mono` / `expZ_zero`). Foundational Lean
kernel / stdlib dependencies from `#print axioms` are separate and must be
quoted when claiming a full axiom printout.

Generated companion (Review 03 L02): `formalization/lean/axiom_manifest.json`
holds `#print axioms` for **every** public `LenrFormal.*` theorem, with custom
axioms, `sorryAx` and `Lean.ofReduceBool` (`native_decide`) flagged separately.
CI (`formalization/scripts/axiom_manifest.py --check`) fails if any theorem
using a RealShim axiom lacks a matching row here, or a row here is stale.

Refresh procedure:
```
cd formalization/lean && lake build
python ../scripts/axiom_manifest.py --write
```

Does **not** close any `EQ-OPEN-*`. Does **not** flip `lenr_proved`.
-/

namespace LenrFormal.AxiomManifest

/-- One exported theorem's honesty row. -/
structure Entry where
  theoremName : String
  moduleName : String
  customAxioms : List String
  theoremClass : String
  certifies : String
  doesNotCertify : String
  deriving Repr

/-- RealShim / Gamow / FC-bridge / typed-proxy family (Review 02). -/
def realShimFamily : List Entry :=
  [ { theoremName := "LenrFormal.RealShim.expZ_mono"
    , moduleName := "RealShim"
    , customAxioms := ["LenrFormal.RealShim.expZ_strict_mono"]
    , theoremClass := "ordering"
    , certifies := "non-strict mono of Int expZ proxy"
    , doesNotCertify := "Probability; Real.exp; physical magnitude" }
  , { theoremName := "LenrFormal.RealShim.expZ_neg_le_expZ_zero"
    , moduleName := "RealShim"
    , customAxioms := ["LenrFormal.RealShim.expZ_strict_mono"]
    , theoremClass := "ordering"
    , certifies := "Int proxy expZ(-S) ≤ expZ 0 for S ≥ 0"
    , doesNotCertify := "Probability; Real.exp; physical magnitude" }
  , { theoremName := "LenrFormal.RealShim.expZ_neg_le_one"
    , moduleName := "RealShim"
    , customAxioms :=
        ["LenrFormal.RealShim.expZ_strict_mono", "LenrFormal.RealShim.expZ_zero"]
    , theoremClass := "bound"
    , certifies := "Int upper bound expZ(-S) ≤ 1 for S ≥ 0"
    , doesNotCertify := "Probability; certified real enclosure; EQ-OPEN-RAD-01" }
  , { theoremName := "LenrFormal.RealShim.expZ_neg_mul_le"
    , moduleName := "RealShim"
    , customAxioms :=
        ["LenrFormal.RealShim.expZ_strict_mono", "LenrFormal.RealShim.expZ_zero"]
    , theoremClass := "bound"
    , certifies := "multiplicative Int transfer expZ(-S)·t ≤ t"
    , doesNotCertify := "physical Poisson weight; Probability" }
  , { theoremName := "LenrFormal.RealShim.expZ_neg_one_nonpos"
    , moduleName := "RealShim"
    , customAxioms :=
        ["LenrFormal.RealShim.expZ_strict_mono", "LenrFormal.RealShim.expZ_zero"]
    , theoremClass := "ordering"
    , certifies := "F01 nonpositivity at expZ(-1)"
    , doesNotCertify := "mathlib Real.exp repair; Probability" }
  , { theoremName := "LenrFormal.RealShim.expZ_negative_argument_not_positive"
    , moduleName := "RealShim"
    , customAxioms :=
        ["LenrFormal.RealShim.expZ_strict_mono", "LenrFormal.RealShim.expZ_zero"]
    , theoremClass := "ordering"
    , certifies := "F01 ¬(0 < expZ(-1))"
    , doesNotCertify := "mathlib migration; lenr_proved; EQ-OPEN-*" }
  , { theoremName := "LenrFormal.TypedProxies.expZ_neg_one_proxy_not_positive"
    , moduleName := "TypedProxies"
    , customAxioms :=
        ["LenrFormal.RealShim.expZ_strict_mono", "LenrFormal.RealShim.expZ_zero"]
    , theoremClass := "policy"
    , certifies := "OrderingProxy.ofExpZ(-1) not strictly positive"
    , doesNotCertify := "Probability construction; real attenuation" }
  , { theoremName := "LenrFormal.TypedProxies.int_proxy_bound_at_one_not_positive"
    , moduleName := "TypedProxies"
    , customAxioms :=
        ["LenrFormal.RealShim.expZ_strict_mono", "LenrFormal.RealShim.expZ_zero"]
    , theoremClass := "policy"
    , certifies := "IntProxyBound at S=1 not strictly positive"
    , doesNotCertify := "Probability; certified real enclosure" }
  , { theoremName := "LenrFormal.TypedProxies.IntProxyBound.ofExpZNeg_le_one"
    , moduleName := "TypedProxies"
    , customAxioms :=
        ["LenrFormal.RealShim.expZ_strict_mono", "LenrFormal.RealShim.expZ_zero"]
    , theoremClass := "bound"
    , certifies := "IntProxyBound.value ≤ 1 for S ≥ 0"
    , doesNotCertify := "Probability; Real enclosure" }
  , { theoremName := "LenrFormal.Gamow.penetration_strict_anti_mono"
    , moduleName := "Gamow"
    , customAxioms := ["LenrFormal.RealShim.expZ_strict_mono"]
    , theoremClass := "ordering"
    , certifies := "OrderingProxy antitonicity in η"
    , doesNotCertify := "Probability magnitude; WKB integral; log-domain" }
  , { theoremName := "LenrFormal.Gamow.penetrationRank_strict_anti_mono"
    , moduleName := "Gamow"
    , customAxioms := ["LenrFormal.RealShim.expZ_strict_mono"]
    , theoremClass := "ordering"
    , certifies := "raw Int rank antitonicity (still OrderingProxy-sourced)"
    , doesNotCertify := "Probability; physical penetration" }
  , { theoremName := "LenrFormal.RadiationBounds.poisson_exp_neg_le_one"
    , moduleName := "RadiationBounds"
    , customAxioms :=
        ["LenrFormal.RealShim.expZ_strict_mono", "LenrFormal.RealShim.expZ_zero"]
    , theoremClass := "bound"
    , certifies := "FC Int bridge e^{-S} ≤ 1 under proxy"
    , doesNotCertify := "EQ-OPEN-RAD-01 closure; Probability" }
  , { theoremName := "LenrFormal.RadiationBounds.poisson_weight_factor_mul_le"
    , moduleName := "RadiationBounds"
    , customAxioms :=
        ["LenrFormal.RealShim.expZ_strict_mono", "LenrFormal.RealShim.expZ_zero"]
    , theoremClass := "bound"
    , certifies := "FC Int multiplicative transfer"
    , doesNotCertify := "empirical γ suppression; Probability" }
  ]

/-- Application custom axioms declared by the pilot (count lock = 2). -/
def applicationCustomAxioms : List String :=
  [ "LenrFormal.RealShim.expZ_strict_mono"
  , "LenrFormal.RealShim.expZ_zero"
  ]

theorem application_custom_axiom_count_is_two :
    applicationCustomAxioms.length = 2 := by
  decide

/-- Smoke: manifest nonempty and includes Gamow antitonicity. -/
theorem manifest_includes_gamow :
    (realShimFamily.map (·.theoremName)).contains
      "LenrFormal.Gamow.penetration_strict_anti_mono" = true := by
  decide

/-- Smoke: TypedProxies quarantine rows are inventoried. -/
theorem manifest_includes_typed_proxies :
    (realShimFamily.map (·.moduleName)).contains "TypedProxies" = true := by
  decide

/-- Hard lock reminder (documentation Bool, not a nature proof). -/
def lenrProved : Bool := false

theorem lenr_proved_false : lenrProved = false := rfl

end LenrFormal.AxiomManifest
