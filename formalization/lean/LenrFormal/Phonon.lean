/-!
Phonon — EQ-PHONON-N-01 / EQ-NAIVE-GN-01

Integer identities: N = Q / (ħω). The production default is 10 THz
(about 0.041357 eV), matching `open_questions._phonon_order` and
`hagelstein_phonon.N_PHONONS_AT_10THZ` within one phonon. The paper
50 meV step is a separate labelled identity.

The naive independent product g^N is encoded in log10-milli space, not as
a Nat floor of (1/2)^n. Zero phonon energy is undefined.
-/

namespace LenrFormal.Phonon

/-- Q(D+D→⁴He) in eV. -/
def q_eV : Nat := 23800000

/-- Characteristic paper phonon energy in meV (paper §2.8.1 / §5A.1). -/
def phonon_meV : Nat := 50

/-- Production default phonon energy at 10 THz, in nano-eV.
    scipy: ħ·2π·10^13 Hz / e ≈ 0.041356676969 eV. -/
def phononEnergy_neV_at_10THz : Nat := 41356677

/-- Paper identity: N = 23.8e6 eV / 0.05 eV = 4.76e8.
    50 meV = 50 × 10^{-3} eV, so N = q_eV × 1000 / phonon_meV. -/
def paperFiftyMeVOrderN : Nat := q_eV * 1000 / phonon_meV

theorem paper_fifty_meV_order_identity : paperFiftyMeVOrderN = 476000000 := rfl

/-- Paper §2.8.1: 1 MeV / 50 meV ⇒ N = 2e7. -/
theorem one_MeV_phonon_order : (1000000 * 20) = 20000000 := rfl

/-- N = Q / E_phonon with both energies in eV-compatible integer scales.
    `energy_neV = 0` is undefined. -/
def phononOrderFromEnergy_neV (energy_neV : Nat) : Option Nat :=
  if energy_neV = 0 then none
  else some (q_eV * 1000000000 / energy_neV)

/-- Default order at the Python 10 THz phonon energy. -/
def phononOrderN : Nat := 575481439

theorem phonon_order_identity : phononOrderN = 575481439 := rfl

theorem phonon_order_from_default_energy :
    phononOrderFromEnergy_neV phononEnergy_neV_at_10THz = some phononOrderN := by
  decide

theorem phonon_order_undefined_at_zero :
    phononOrderFromEnergy_neV 0 = none := rfl

theorem phonon_order_matches_python_within_one :
    phononOrderN ≤ 575481440 ∧ 575481439 ≤ phononOrderN + 1 := by
  decide

/-- log10(g^N) in milli-units: N · log10(g)_milli. -/
def naiveGNLog10Milli (log10gMilli : Int) (n : Nat) : Int :=
  (n : Int) * log10gMilli

/-- Default coupling g = 10^{-4} ⇒ log10(g) = -4 = -4000 milli. -/
def defaultLog10gMilli : Int := -4000

theorem naive_gN_default_at_paper_N :
    naiveGNLog10Milli defaultLog10gMilli phononOrderN = -2301925756000 := by
  decide

theorem naive_gN_far_below_minus_100 :
    naiveGNLog10Milli defaultLog10gMilli phononOrderN < -100000 := by
  decide

theorem naive_gN_decreases_when_g_lt_one
    (n : Nat) :
    naiveGNLog10Milli defaultLog10gMilli (n + 1)
      < naiveGNLog10Milli defaultLog10gMilli n := by
  simp [naiveGNLog10Milli, defaultLog10gMilli]
  omega

/-- Compatibility alias: the naive product is negligible at n = 1 in log space
    only for the old (1/2) illustration; production uses g = 10^{-4}. -/
theorem naive_gN_fails_n1 :
    naiveGNLog10Milli (-301) 1 < 0 := by
  decide

theorem naive_gN_fails_n40 :
    naiveGNLog10Milli defaultLog10gMilli 40 < -100000 := by
  decide

end LenrFormal.Phonon
