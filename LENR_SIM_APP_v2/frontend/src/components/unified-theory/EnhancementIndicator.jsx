/**
 * Log-scale scenario reference for peak enhancement (Review 03 §3).
 * The bar is linear vs the 1e5× scenario reference — not progress toward detectable fusion.
 * Top-mechanism chips use the applied screening factor, not the presentation ceiling.
 */
import React from 'react';
import {
  Box,
  Chip,
  LinearProgress,
  Paper,
  Tooltip,
  Typography,
} from '@mui/material';
import {
  deriveEnhancementIndicatorMetrics,
  deriveEnhancementStatusKey,
  enhancementStatusColor,
  formatEnhancementStatusLabel,
  isScreeningAccuracyLicensed,
  OBSERVABLE_SCENARIO_REFERENCE,
} from '../../utils/review03BadgeLabels';
import {
  deriveTopMechanismChips,
  formatScreeningLicenseBrief,
} from '../../utils/appliedScreeningDisplay';
import { formatReactionIdentity, reactionIdentityFromRun } from '../../utils/reactionIdentity';

export default function EnhancementIndicator({ simulationData, parameters }) {
  const enhancementMetrics = React.useMemo(() => {
    if (!simulationData) return null;

    const peakEnhancement = simulationData.peak_conditions?.enhancement_factor || 1;
    const screening = simulationData.collapse_results?.mechanism_provenance?.screening;
    const screeningLicensed = isScreeningAccuracyLicensed(screening);
    const scale = deriveEnhancementIndicatorMetrics(peakEnhancement, OBSERVABLE_SCENARIO_REFERENCE);
    const statusKey = deriveEnhancementStatusKey(peakEnhancement, screeningLicensed);
    const color = enhancementStatusColor(statusKey);

    const breakdown = simulationData.peak_conditions?.enhancement_breakdown || {};
    const exploratoryPeak = breakdown.total ?? peakEnhancement;
    const mechanisms = deriveTopMechanismChips(simulationData);
    const licenseBrief = formatScreeningLicenseBrief(simulationData);

    return {
      ...scale,
      peakEnhancement,
      statusKey,
      color,
      mechanisms,
      screeningLicensed,
      exploratoryPeak,
      licenseBrief,
      material: parameters?.hostMaterial || 'palladium',
      reactant: parameters?.reactant || 'deuterium',
      reactionIdentity: formatReactionIdentity(reactionIdentityFromRun(simulationData, parameters)),
    };
  }, [simulationData, parameters]);

  if (!enhancementMetrics) return null;

  return (
    <Paper
      elevation={2}
      sx={{
        p: 2,
        mb: 2,
        background: 'linear-gradient(135deg, rgba(25,35,60,0.9) 0%, rgba(35,45,80,0.9) 100%)',
        border: '1px solid',
        borderColor: `${enhancementMetrics.color}.main`,
      }}
      data-testid="enhancement-scenario-reference"
    >
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
        <Typography variant="subtitle2" sx={{ color: 'text.secondary' }}>
          Log-scale scenario reference — {enhancementMetrics.material.toUpperCase()}-
          {enhancementMetrics.reactant.charAt(0).toUpperCase()}
        </Typography>
        <Chip
          label={formatEnhancementStatusLabel(enhancementMetrics.statusKey)}
          color={enhancementMetrics.color}
          size="small"
        />
      </Box>

      <Typography
        variant="caption"
        sx={{ color: 'text.secondary', display: 'block', mb: 0.5 }}
        data-testid="reaction-identity"
      >
        Reaction: {enhancementMetrics.reactionIdentity}
      </Typography>

      <Typography variant="caption" sx={{ color: 'text.secondary', display: 'block', mb: 1 }}>
        Bar = linear fraction of the {OBSERVABLE_SCENARIO_REFERENCE.toExponential(0)}× scenario reference
        (not fusion progress). log₁₀(peak) / log₁₀(ref) = {enhancementMetrics.log10Peak.toFixed(2)} /{' '}
        {enhancementMetrics.log10Reference.toFixed(2)}.
      </Typography>

      <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
        <Box sx={{ flexGrow: 1 }}>
          <LinearProgress
            variant="determinate"
            value={enhancementMetrics.linearBarValue}
            color={enhancementMetrics.color}
            sx={{
              height: 10,
              borderRadius: 5,
              backgroundColor: 'rgba(255,255,255,0.1)',
            }}
          />
        </Box>
        <Typography variant="body2" sx={{ minWidth: 96, textAlign: 'right', color: 'white' }}>
          {enhancementMetrics.linearFractionOfReference < 0.01
            ? `${enhancementMetrics.linearFractionOfReference.toExponential(2)}%`
            : `${enhancementMetrics.linearFractionOfReference.toFixed(2)}%`} of ref
        </Typography>
      </Box>

      <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 1, gap: 2, flexWrap: 'wrap' }}>
        <Tooltip title="Peak multiplicative enhancement at the production output-grid collapse minimum (exploratory product)">
          <Typography variant="caption" sx={{ color: 'text.secondary' }} data-testid="peak-enhancement-follows-production">
            Peak (production): {enhancementMetrics.peakEnhancement.toExponential(2)}×
          </Typography>
        </Tooltip>
        <Tooltip title="Fixed internal scenario reference for charts; not an experimental detectability threshold">
          <Typography variant="caption" sx={{ color: 'text.secondary' }}>
            Scenario reference: {OBSERVABLE_SCENARIO_REFERENCE.toExponential(0)}×
          </Typography>
        </Tooltip>
      </Box>
      {!enhancementMetrics.screeningLicensed && (
        <Box sx={{ mt: 1, display: 'flex', gap: 1, flexWrap: 'wrap', alignItems: 'center' }}>
          <Chip
            size="small"
            color="warning"
            label="Screening approximation unavailable"
          />
          <Chip
            size="small"
            variant="outlined"
            label={`Exploratory sensitivity (total): ${Number(enhancementMetrics.exploratoryPeak).toExponential(2)}×`}
          />
        </Box>
      )}
      {enhancementMetrics.licenseBrief && (
        <Typography
          variant="caption"
          sx={{ color: 'text.secondary', display: 'block', mt: 1 }}
          data-testid="screening-license-brief"
        >
          {enhancementMetrics.licenseBrief}
        </Typography>
      )}

      {enhancementMetrics.mechanisms.length > 0 && (
        <Box sx={{ mt: 1, display: 'flex', gap: 1, flexWrap: 'wrap' }} data-testid="top-mechanisms">
          <Typography variant="caption" sx={{ color: 'text.secondary', mr: 1 }}>Top mechanisms:</Typography>
          {enhancementMetrics.mechanisms.map((chip) => (
            <Chip
              key={chip.name}
              label={chip.label}
              size="small"
              data-testid={`top-mechanism-${chip.name}`}
              sx={{
                fontSize: '0.65rem',
                height: 20,
                bgcolor: 'rgba(255,255,255,0.1)',
                color: 'white',
              }}
            />
          ))}
        </Box>
      )}
    </Paper>
  );
}
