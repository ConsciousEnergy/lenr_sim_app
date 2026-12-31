/-!
Decision — EQ-UQ-PRIOR-01 / EQ-UQ-BF-01 (definitions + algebraic identities).

Skeptical default priors for Oracle B. The hypothesis set matches Python
`HYPOTHESES`: chemical_null, two_body, trapped_state, phonon_cascade,
three_body. The default phonon_cascade prior is 0 and stays 0 after
normalization. `ANCHORED_PRIORS` are a separate occurrence-anchored set.

Not a theorem that LENR occurs. No `theorem lenr_occurs`. Algebraic
Bayes-factor identities are Int/Nat bookkeeping under stated defs — they do
not flip EQ-OPEN-* or set `lenr_proved`.
-/

namespace LenrFormal.Decision

/-- Default priors in percent. phonon_cascade is present with prior 0. -/
def priorNullPct : Nat := 35
def priorTwoBodyPct : Nat := 50
def priorTrapPct : Nat := 10
def priorPhononCascadePct : Nat := 0
def priorThreeBodyPct : Nat := 5

/-- Occurrence-anchored priors in percent (Python `ANCHORED_PRIORS`). -/
def anchoredNullPct : Nat := 5
def anchoredTwoBodyPct : Nat := 15
def anchoredTrapPct : Nat := 45
def anchoredPhononCascadePct : Nat := 25
def anchoredThreeBodyPct : Nat := 10

inductive Hypothesis where
  | chemicalNull
  | twoBody
  | trappedState
  | phononCascade
  | threeBody
  deriving DecidableEq, Repr

def hypotheses : List Hypothesis :=
  [.chemicalNull, .twoBody, .trappedState, .phononCascade, .threeBody]

def hypothesisCount : Nat := hypotheses.length

def defaultPriorPct : Hypothesis → Nat
  | .chemicalNull => priorNullPct
  | .twoBody => priorTwoBodyPct
  | .trappedState => priorTrapPct
  | .phononCascade => priorPhononCascadePct
  | .threeBody => priorThreeBodyPct

def anchoredPriorPct : Hypothesis → Nat
  | .chemicalNull => anchoredNullPct
  | .twoBody => anchoredTwoBodyPct
  | .trappedState => anchoredTrapPct
  | .phononCascade => anchoredPhononCascadePct
  | .threeBody => anchoredThreeBodyPct

theorem hypothesis_count_is_five : hypothesisCount = 5 := rfl

theorem priors_sum_to_100 :
    priorNullPct + priorTwoBodyPct + priorTrapPct
      + priorPhononCascadePct + priorThreeBodyPct = 100 := by
  decide

theorem anchored_priors_sum_to_100 :
    anchoredNullPct + anchoredTwoBodyPct + anchoredTrapPct
      + anchoredPhononCascadePct + anchoredThreeBodyPct = 100 := by
  decide

theorem phonon_cascade_default_prior_is_zero :
    priorPhononCascadePct = 0 := rfl

theorem zero_prior_stays_zero :
    defaultPriorPct .phononCascade = 0 := rfl

/-- Two-body is the default reference, not a nature theorem. -/
theorem two_body_is_largest_prior : priorTrapPct < priorTwoBodyPct := by
  decide

/-- Log-evidence difference used by the EQ-UQ-BF-01 toy decision model. -/
def logBayesFactor (logEvidenceI logEvidenceJ : Int) : Int :=
  logEvidenceI - logEvidenceJ

/-- EQ-UQ-BF-01. `expApprox` is an explicit numerical-model input.
    This definition supplies odds bookkeeping and does not close open questions. -/
def approxBayesFactor
    (expApprox : Int → Nat)
    (logEvidenceI logEvidenceJ : Int) :
    Nat :=
  expApprox (logBayesFactor logEvidenceI logEvidenceJ)

/-- Homomorphism hypothesis for the numerical `expApprox` model input.
    Mirrors `math.exp(a+b) = math.exp(a)*math.exp(b)` used by Oracle B. -/
def ExpHom (expApprox : Int → Nat) : Prop :=
  ∀ a b : Int, expApprox (a + b) = expApprox a * expApprox b

theorem approx_bayes_factor_self_consistent
    (expApprox : Int → Nat)
    (logEvidence : Int) :
    approxBayesFactor expApprox logEvidence logEvidence = expApprox 0 := by
  simp [approxBayesFactor, logBayesFactor]

/-- Algebraic identity: self log-Bayes factor is zero (not an empirical prior). -/
theorem log_bayes_factor_self_zero (logEvidence : Int) :
    logBayesFactor logEvidence logEvidence = 0 := by
  simp [logBayesFactor]

/-- Algebraic antisymmetry of the log-evidence difference. -/
theorem log_bayes_factor_antisymm (logEvidenceI logEvidenceJ : Int) :
    logBayesFactor logEvidenceI logEvidenceJ
      = -logBayesFactor logEvidenceJ logEvidenceI := by
  simp [logBayesFactor]
  omega

/-- Algebraic telescoping / cocycle identity for three log-evidence inputs. -/
theorem log_bayes_factor_cocycle
    (logEvidenceI logEvidenceJ logEvidenceK : Int) :
    logBayesFactor logEvidenceI logEvidenceJ
      + logBayesFactor logEvidenceJ logEvidenceK
      = logBayesFactor logEvidenceI logEvidenceK := by
  simp [logBayesFactor]
  omega

/-- Multiplicative cocycle for approx Bayes factors under an ExpHom model. -/
theorem approx_bayes_factor_multiplicative_cocycle
    (expApprox : Int → Nat)
    (h : ExpHom expApprox)
    (logEvidenceI logEvidenceJ logEvidenceK : Int) :
    approxBayesFactor expApprox logEvidenceI logEvidenceJ
      * approxBayesFactor expApprox logEvidenceJ logEvidenceK
      = approxBayesFactor expApprox logEvidenceI logEvidenceK := by
  simp only [approxBayesFactor]
  have hlog :=
    log_bayes_factor_cocycle logEvidenceI logEvidenceJ logEvidenceK
  have hmul :=
    (h (logBayesFactor logEvidenceI logEvidenceJ)
      (logBayesFactor logEvidenceJ logEvidenceK)).symm
  calc
    expApprox (logBayesFactor logEvidenceI logEvidenceJ)
        * expApprox (logBayesFactor logEvidenceJ logEvidenceK)
        = expApprox
            (logBayesFactor logEvidenceI logEvidenceJ
              + logBayesFactor logEvidenceJ logEvidenceK) := hmul
    _ = expApprox (logBayesFactor logEvidenceI logEvidenceK) := by
          rw [hlog]

/-- Reciprocal identity: BF(i,j)·BF(j,i) = expApprox(0) under ExpHom. -/
theorem approx_bayes_factor_reciprocal
    (expApprox : Int → Nat)
    (h : ExpHom expApprox)
    (logEvidenceI logEvidenceJ : Int) :
    approxBayesFactor expApprox logEvidenceI logEvidenceJ
      * approxBayesFactor expApprox logEvidenceJ logEvidenceI
      = expApprox 0 := by
  have hcycle :=
    approx_bayes_factor_multiplicative_cocycle
      expApprox h logEvidenceI logEvidenceJ logEvidenceI
  simpa [approx_bayes_factor_self_consistent] using hcycle

/-- Swap identity: BF(i,j) equals BF of the negated log-difference. -/
theorem approx_bayes_factor_swap
    (expApprox : Int → Nat)
    (logEvidenceI logEvidenceJ : Int) :
    approxBayesFactor expApprox logEvidenceI logEvidenceJ
      = expApprox (-logBayesFactor logEvidenceJ logEvidenceI) := by
  change
    expApprox (logBayesFactor logEvidenceI logEvidenceJ)
      = expApprox (-logBayesFactor logEvidenceJ logEvidenceI)
  have hanti := log_bayes_factor_antisymm logEvidenceI logEvidenceJ
  simp [hanti]

end LenrFormal.Decision
