# Prospective RP/KM radius protocol

**Status:** frozen protocol note. Camera lab scoring stays parked. This note
does not score a laboratory trace, unpark camera scoring, or change the 0.3
Mach switch, the production Keller–Miksis derivative, or the default pressure
law. Markers stay `0.4.4-beta`. `lenr_proved` stays false. `EQ-OPEN-*` stay
OPEN. A radius match does not validate a nuclear rate.

The 50-point enhancement timeline cannot decide scientific questions. Current
1–4 cycle KG-RP traces return insufficient evidence for phase locking. The
Fourier peak bin remains a diagnostic.

## What a later experiment must freeze before the trace is revealed

1. Continuous Rayleigh–Plesset (RP) and Keller–Miksis (KM) predictions on the
   same declared inputs.
2. Event order, including the first and second radius minima.
3. The real camera exposure model, not a display interpolation.
4. The startup convention that maps the measured trigger onto simulated time.
5. Exclusion rules for a missing, shifted, or saturated dip.
6. Blinded run IDs.
7. A simple empirical baseline that uses the same input record.

Score with **one independently measured input record**. Do not choose separate
nuisance inputs for RP and for KM after seeing which model wins. The 26
December check confirmed the nominal fine RP/KM minimum gap of 0.24118 µm on
the 0.9 bar Pd–D reference. It did not re-run the reviewer’s 18-camera /
81-pair table. Those offline digits are not a landed scoring result.

## Window, frames, and scoring

- Name a 55–65 µs window only if the measured start convention matches the
  simulated trigger. Otherwise record the measured start and do not reuse that
  window by default.
- Record how to handle an absent or shifted second dip before unlocking data.
- For measured frame vector \( y \) and simulated camera output \( \mu \), use
  residuals \( y - \mu \). If an independently estimated covariance \( C \) is
  reliable, score the quadratic residual with its inverse and include a log
  determinant when comparing Gaussian models with different covariance.
  Otherwise use a predeclared descriptive trace error and report uncertainty
  by resampling independent runs.
- Never count adjacent frames as independent experiments.

## Outcomes the protocol must allow

- Set an equivalence margin from replicate precision and scientific relevance
  before unlocking data.
- If uncertainty spans both decisions, report **unresolved**.
- If both models miss the predeclared absolute-error criterion, reject both in
  this regime.
- A preferred model must also beat the baseline and reproduce on a fresh
  condition.
- Keep rejected runs and the reason.

## Claim limit

A successful radius prediction supports that acoustic model in the measured
domain only. Run heater-blank and calibrated excess-power tests in parallel.
The restored 0.60 W measured residual is not a nuclear identification. Camera
scoring remains parked until a later armed pass.

## Calibration that stays outside the score

Measure the driving waveform and phase at the relevant location, liquid
temperature and properties, initial radius distribution, exposure response,
pixel scale, timing jitter, and segmentation bias on separate calibration
runs. Check the site’s gas and solvent defaults against the specimen. Use
repeated calibration runs to estimate correlated errors. Do not fit those
quantities after seeing which solver is closer.
