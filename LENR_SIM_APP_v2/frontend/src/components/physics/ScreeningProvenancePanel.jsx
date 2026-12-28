/**
 * Renders electron-screening provenance from mechanism_provenance.screening.
 *
 * Distinguishes Assenbaum algebraic domain (EQ-ASSEN-DOM-01: Uₑ < E) from the
 * ALR accuracy license (EQ-ASSEN-ACC-01: Uₑ/E ≤ ε; F07) and from the RR-007
 * adiabatic metal/gas-target floor — those must not be conflated in UI copy.
 * Uₑ/E is shown as the expansion parameter, not an error bound, and an omitted
 * physical factor is labelled as omitted (Review 03 P0-05).
 */
import React from 'react';
import {
  Alert,
  Box,
  Chip,
  Divider,
  Paper,
  Stack,
  Tooltip,
  Typography,
} from '@mui/material';

/**
 * Cited U_e range as [min, max]. The backend sends the UQ prior object
 * ({min_eV, typical_eV, max_eV, adiabatic_limit_eV}); older payloads used a pair.
 */
export function citedScreeningRange(range) {
  if (Array.isArray(range) && range.length === 2) {
    const [low, high] = range.map(Number);
    return Number.isFinite(low) && Number.isFinite(high) ? [low, high] : null;
  }
  if (range && typeof range === 'object') {
    const low = Number(range.min_eV);
    const high = Number(range.max_eV);
    return Number.isFinite(low) && Number.isFinite(high) ? [low, high] : null;
  }
  return null;
}

function formatNumber(value, digits = 2) {
  if (value == null || !Number.isFinite(Number(value))) return '—';
  const num = Number(value);
  if (Math.abs(num) >= 1000 || (Math.abs(num) > 0 && Math.abs(num) < 0.01)) {
    return num.toExponential(digits);
  }
  return num.toFixed(digits);
}

export default function ScreeningProvenancePanel({ screening, title = 'Electron Screening Provenance' }) {
  if (!screening) return null;

  const {
    screening_potential_ev: uEv,
    screening_potential_range_ev: uRange,
    thermal_energy_ev: thermalEv,
    sommerfeld_parameter: eta,
    log10_enhancement_raw: log10Raw,
    is_saturated: isSaturated,
    assenbaum_applicable: assenbaumApplicable,
    formula_claimed: formulaClaimed,
    domain_equation_id: domainEquationId,
    ue_over_e: ueOverE,
    accuracy_licensed: accuracyLicensed,
    accuracy_max_ue_over_e: accuracyMaxUeOverE,
    approximation_license: approximationLicense,
    expansion_parameter: expansionParameter,
    physical_enhancement: physicalEnhancement,
    physical_log10_enhancement: physicalLog10,
    physical_status: physicalStatus,
    scenario_max_enhancement: scenarioMax,
    physical_exceeds_scenario_max: exceedsScenarioMax,
    accuracy_equation_id: accuracyEquationId,
    exceeds_adiabatic_limit: exceedsAdiabatic,
    model,
    citations,
  } = screening;

  const isFormulaClaimed = formulaClaimed ?? assenbaumApplicable;
  const outsideAssenbaumDomain = isFormulaClaimed === false;
  const isAccuracyLicensed = accuracyLicensed === true
    || approximationLicense === 'licensed';
  const isApproxNotLicensed = approximationLicense === 'approximation_not_licensed'
    || (accuracyLicensed === false)
    || (!isAccuracyLicensed && physicalEnhancement == null && !outsideAssenbaumDomain);
  const isPhysicalOmitted = typeof physicalStatus === 'string'
    ? physicalStatus.startsWith('omitted')
    : physicalEnhancement == null;
  const citedRange = citedScreeningRange(uRange);

  return (
    <Paper variant="outlined" sx={{ p: 2 }} data-testid="screening-provenance-panel">
      <Typography variant="h6" gutterBottom>{title}</Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
        Canonical Assenbaum–Rolfs kernel with cited material potential (RR-007).
        The presentation ceiling (10⁵) caps only the displayed sensitivity value;
        the uncapped extrapolation is log₁₀(raw) below. That extrapolation is
        not a physical screening factor outside the license.
        Algebraic gate is Uₑ &lt; E
        ({domainEquationId || 'EQ-ASSEN-DOM-01'}); physical Assenbaum output
        requires the F07 accuracy license Uₑ/E ≤ ε
        ({accuracyEquationId || 'EQ-ASSEN-ACC-01'}, ε=
        {accuracyMaxUeOverE != null ? formatNumber(accuracyMaxUeOverE, 2) : '0.1'}).
        Outside that regime the kernel returns approximation-not-licensed and
        emits no physical enhancement.
      </Typography>
      <Divider sx={{ mb: 2 }} />
      <Stack spacing={1}>
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, alignItems: 'center' }}>
          <Typography variant="body2">
            U<sub>e</sub>: <strong>{formatNumber(uEv, 0)} eV</strong>
          </Typography>
          {citedRange && (
            <Chip
              size="small"
              variant="outlined"
              data-testid="screening-cited-range-chip"
              label={`cited range ${formatNumber(citedRange[0], 0)}–${formatNumber(citedRange[1], 0)} eV`}
            />
          )}
          {model && <Chip size="small" label={model} />}
          {outsideAssenbaumDomain ? (
            <Chip
              size="small"
              color="warning"
              label="Assenbaum: out-of-domain"
              data-testid="assenbaum-domain-chip"
            />
          ) : isAccuracyLicensed ? (
            <Chip
              size="small"
              color="success"
              variant="outlined"
              label="Assenbaum: accuracy-licensed"
              data-testid="assenbaum-domain-chip"
            />
          ) : isFormulaClaimed === true || isApproxNotLicensed ? (
            <Chip
              size="small"
              color="warning"
              label="Assenbaum: approx not licensed"
              data-testid="assenbaum-domain-chip"
            />
          ) : null}
        </Box>
        <Typography variant="body2">
          Thermal energy E: <strong>{formatNumber(thermalEv, 3)} eV</strong>
          {eta != null && (
            <> · Sommerfeld η: <strong>{formatNumber(eta, 2)}</strong></>
          )}
          {ueOverE != null && (
            <> · U<sub>e</sub>/E: <strong>{formatNumber(ueOverE, 3)}</strong></>
          )}
        </Typography>
        <Typography variant="body2">
          log₁₀(enhancement raw): <strong>{formatNumber(log10Raw, 2)}</strong>
          {isSaturated && (
            <Chip label="SATURATED DISPLAY CEILING" size="small" color="warning" sx={{ ml: 1 }} />
          )}
        </Typography>
        {outsideAssenbaumDomain && (
          <Alert severity="warning" sx={{ py: 0 }} data-testid="assenbaum-domain-alert">
            Assenbaum out-of-domain ({domainEquationId || 'EQ-ASSEN-DOM-01'}): algebraic
            gate U<sub>e</sub> ≥ E fails. No physical Assenbaum enhancement
            (approximation-not-licensed). Reported factor is capped sensitivity
            bookkeeping only.
          </Alert>
        )}
        {!outsideAssenbaumDomain && isApproxNotLicensed && (
          <Alert severity="warning" sx={{ py: 0 }} data-testid="assenbaum-accuracy-domain-alert">
            U<sub>e</sub> &lt; E holds (algebraic EQ-ASSEN-DOM-01), but accuracy
            license fails ({accuracyEquationId || 'EQ-ASSEN-ACC-01'}): U<sub>e</sub>/E
            {ueOverE != null ? ` = ${formatNumber(ueOverE, 3)}` : ''} exceeds ε
            {accuracyMaxUeOverE != null ? ` = ${formatNumber(accuracyMaxUeOverE, 2)}` : ''}.
            Status: approximation-not-licensed — no physical Assenbaum output.
          </Alert>
        )}
        {isAccuracyLicensed && (
          <Alert severity="info" sx={{ py: 0 }} data-testid="assenbaum-accuracy-licensed-alert">
            Accuracy-licensed ({accuracyEquationId || 'EQ-ASSEN-ACC-01'}): expansion
            parameter x = U<sub>e</sub>/E
            {(expansionParameter ?? ueOverE) != null
              ? ` = ${formatNumber(expansionParameter ?? ueOverE, 3)}`
              : ''}
            . This is the small parameter of the first-order expansion, not an
            error bound on the enhancement.
            {physicalLog10 != null && (
              <> Physical log₁₀ f = {formatNumber(physicalLog10, 2)} (uncapped by
              the display ceiling).</>
            )}
            {exceedsScenarioMax === true && (
              <> Exceeds the {formatNumber(scenarioMax ?? 1e5, 0)} scenario
              constraint, which is reported here and not applied.</>
            )}
          </Alert>
        )}
        {isPhysicalOmitted && (
          <Typography
            variant="caption"
            color="text.secondary"
            data-testid="screening-omission-note"
          >
            {physicalStatus === 'omitted_overflow'
              ? 'Physical factor omitted: licensed but too large for float64 (log₁₀ shown). '
              : 'Physical factor omitted: approximation not licensed. '}
            The enhancement product uses the identity (1), which means omitted, not a
            measured absence of screening.
          </Typography>
        )}
        {exceedsAdiabatic && (
          <Alert severity="info" sx={{ py: 0 }} data-testid="adiabatic-limit-alert">
            Metal-host U<sub>e</sub> exceeds the ~25 eV adiabatic gas-target floor
            (RR-007 anomalous screening). This is separate from Assenbaum algebraic
            domain validity (U<sub>e</sub> &lt; E) and from ALR accuracy license
            (U<sub>e</sub>/E ≤ ε).
          </Alert>
        )}
        {Array.isArray(citations) && citations.length > 0 && (
          <Tooltip title={citations.join(' · ')}>
            <Typography variant="caption" color="text.secondary" sx={{ cursor: 'help' }}>
              Citations: {citations[0]}
              {citations.length > 1 ? ` (+${citations.length - 1} more)` : ''}
            </Typography>
          </Tooltip>
        )}
      </Stack>
    </Paper>
  );
}
