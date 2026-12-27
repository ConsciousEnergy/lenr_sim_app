/**
 * Collapsed Unified Theory case controls.
 * Engine maturity, electrolyte, and parameter sliders stay available here
 * so the first viewport can lead with named case, Run, and the result.
 */
import React from 'react';
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Box,
  Chip,
  FormControl,
  FormControlLabel,
  InputLabel,
  MenuItem,
  Select,
  Slider,
  Stack,
  Switch,
  TextField,
  Tooltip,
  Typography,
} from '@mui/material';
import Grid from '@mui/material/Grid';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import EngineMaturityBadge from '../EngineMaturityBadge';
import EngineMaturityLegend from '../EngineMaturityLegend';
import { formatCycleTimeChip } from '../../utils/bubblePhaseSchedule';
import { formatPreviewElectrolyteSupport } from '../../utils/review03BadgeLabels';
import { resolveElectrolyteSpecies } from '../../utils/theoryConditions';
import { formatUsedByLabel, BUBBLE_LATTICE_CONTROL_DEPENDENCIES } from '../../utils/controlDependencies';

function UsedByCaption({ controlKey }) {
  const row = BUBBLE_LATTICE_CONTROL_DEPENDENCIES[controlKey];
  return (
    <Typography
      variant="caption"
      color="text.secondary"
      sx={{ display: 'block', mt: 0.25 }}
      data-testid={`used-by-${controlKey}`}
    >
      {formatUsedByLabel(controlKey)}
      {row?.note ? ` ${row.note}` : ''}
    </Typography>
  );
}

const ELECTROLYTE_SPECIES_BY_FAMILY = {
  li: [
    { value: 'lioh', label: 'LiOH (hydroxide)' },
    { value: 'li2co3', label: 'Li2CO3 (carbonate)' },
  ],
  na: [
    { value: 'naoh', label: 'NaOH (hydroxide)' },
    { value: 'na2co3', label: 'Na2CO3 (carbonate)' },
  ],
  k: [
    { value: 'koh', label: 'KOH (hydroxide)' },
    { value: 'k2co3', label: 'K2CO3 (carbonate)' },
  ],
  rb: [{ value: 'other', label: 'Other Rb species (low support)' }],
  cs: [{ value: 'other', label: 'Other Cs species (low support)' }],
  mixed: [{ value: 'mixed', label: 'Mixed electrolyte blend' }],
  other: [{ value: 'other', label: 'Other / custom species' }],
};

function electrolyteSupport(molarity, family) {
  const FAMILY_WEIGHTS = {
    li: 1.0, na: 0.82, k: 0.76, rb: 0.45, cs: 0.4, mixed: 0.7, other: 0.55,
  };
  let level = 'validated';
  let color = 'success';
  let message = 'Electrolyte concentration within configured range (0.01–1.00 mol/L).';
  if (molarity > 2.0) {
    level = 'unsupported';
    color = 'error';
    message = 'Outside supported range (> 2.0 mol/L). Confidence penalties apply.';
  } else if (molarity > 1.0) {
    level = 'soft extrapolation';
    color = 'warning';
    message = 'Soft extrapolation window (1.0–2.0 mol/L). Results less trustworthy.';
  } else if (molarity < 0.01) {
    level = 'unsupported';
    color = 'error';
    message = 'Below supported minimum (0.01 mol/L).';
  }
  return {
    level,
    color,
    message,
    familyWeight: FAMILY_WEIGHTS[family] ?? 0.55,
  };
}

export default function UnifiedCaseDetails({
  expanded,
  onExpandedChange,
  selectedSystem,
  parameters,
  isLoading,
  onParameterChange,
  rateMode,
  onRateModeChange,
  includeUncertainty,
  onIncludeUncertaintyChange,
  uncertaintySamples,
  onUncertaintySamplesChange,
  randomSeed,
  onRandomSeedChange,
}) {
  const molarity = parameters.electrolyteMolarityMolL == null
    ? 0.3
    : Number(parameters.electrolyteMolarityMolL);
  const family = parameters.electrolyteFamily || 'li';
  const support = electrolyteSupport(molarity, family);
  const speciesOptions = ELECTROLYTE_SPECIES_BY_FAMILY[family] || ELECTROLYTE_SPECIES_BY_FAMILY.other;

  return (
    <Accordion
      expanded={expanded}
      onChange={(_event, next) => onExpandedChange(next)}
      disableGutters
      sx={{ mb: 3, '&:before': { display: 'none' } }}
      data-testid="unified-case-details"
    >
      <AccordionSummary
        expandIcon={<ExpandMoreIcon />}
        aria-controls="unified-case-details-content"
        id="unified-case-details-header"
      >
        <Typography variant="h6">Case details</Typography>
      </AccordionSummary>
      <AccordionDetails id="unified-case-details-content">
        <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap sx={{ mb: 1 }}>
          <EngineMaturityBadge engineId="ENG-WKB-01" />
          <EngineMaturityBadge engineId="ENG-RP-KM-01" />
          <EngineMaturityBadge engineId="ENG-THEORY-PIPELINE-01" />
          <EngineMaturityBadge engineId="ENG-ASPIRATIONAL-FEM-01" />
        </Stack>
        <Typography
          variant="caption"
          color="text.secondary"
          sx={{ display: 'block', mb: 1 }}
          data-testid="unified-aspirational-note"
        >
          FEM / Poisson–Schrödinger continuum solvers are aspirational — not running on this page.
        </Typography>
        <EngineMaturityLegend dense sx={{ mb: 2, maxWidth: 720 }} />

        <Typography variant="subtitle2" gutterBottom>Electrolyte System</Typography>
        <Grid container spacing={2} sx={{ mb: 3 }}>
          <Grid size={{ xs: 12, md: 4 }}>
            <FormControl size="small" fullWidth>
              <InputLabel>Family</InputLabel>
              <Select
                value={family}
                label="Family"
                onChange={(e) => onParameterChange('electrolyteFamily', e.target.value)}
                disabled={isLoading}
              >
                <MenuItem value="li">Li</MenuItem>
                <MenuItem value="na">Na</MenuItem>
                <MenuItem value="k">K</MenuItem>
                <MenuItem value="rb">Rb (low support)</MenuItem>
                <MenuItem value="cs">Cs (low support)</MenuItem>
                <MenuItem value="mixed">Mixed</MenuItem>
                <MenuItem value="other">Other</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid size={{ xs: 12, md: 4 }}>
            <FormControl size="small" fullWidth>
              <InputLabel>Species</InputLabel>
              <Select
                value={resolveElectrolyteSpecies(family, parameters.electrolyteSpecies)}
                label="Species"
                onChange={(e) => onParameterChange('electrolyteSpecies', e.target.value)}
                disabled={isLoading}
              >
                {speciesOptions.map((option) => (
                  <MenuItem key={option.value} value={option.value}>{option.label}</MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
          <Grid size={{ xs: 12, md: 4 }}>
            <Typography variant="caption" color="text.secondary">
              Electrolyte Molarity: {molarity.toFixed(2)} mol/L
            </Typography>
            <Slider
              value={molarity}
              onChange={(_, v) => onParameterChange('electrolyteMolarityMolL', v)}
              min={0.01}
              max={2.0}
              step={0.01}
              disabled={isLoading}
              size="small"
            />
            <Box sx={{ mt: 0.5, display: 'flex', flexWrap: 'wrap', gap: 0.5, alignItems: 'center' }}>
              <Tooltip title={support.message} arrow>
                <Chip
                  label={formatPreviewElectrolyteSupport(support.level)}
                  size="small"
                  color={support.color}
                  sx={{ height: 18, fontSize: '0.65rem' }}
                />
              </Tooltip>
              <Tooltip
                title={`Family evidence weight: ${support.familyWeight.toFixed(2)}× (${family.toUpperCase()}). Li has the strongest empirical support; other families are down-weighted.`}
                arrow
              >
                <Chip
                  label={`${family.toUpperCase()} weight: ${support.familyWeight.toFixed(2)}×`}
                  size="small"
                  variant="outlined"
                  color={support.familyWeight >= 0.8 ? 'success' : support.familyWeight >= 0.6 ? 'info' : 'warning'}
                  sx={{ height: 18, fontSize: '0.65rem' }}
                />
              </Tooltip>
            </Box>
            <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 0.5 }}>
              Configured range 0.01–1.00 mol/L; soft extrapolation up to 2.00 mol/L.
            </Typography>
          </Grid>
        </Grid>

        <Typography variant="subtitle1" gutterBottom>Parameters</Typography>
        <Grid container spacing={3}>
          <Grid size={{ xs: 12, md: 6 }}>
            <Box sx={{ mb: 2 }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                <Typography variant="subtitle2">Loading Ratio: {parameters.loadingRatio}</Typography>
                {parameters.loadingRatio > 0.9 && (
                  <Chip label="High Loading" size="small" color="success" sx={{ fontSize: '0.65rem' }} />
                )}
              </Box>
              <Slider
                value={parameters.loadingRatio}
                onChange={(_, v) => onParameterChange('loadingRatio', v)}
                min={selectedSystem === 'custom' ? 0 : 0.5}
                max={1.0}
                step={0.05}
                marks={[{ value: 0.9, label: '0.9' }]}
                disabled={isLoading}
              />
              <Typography variant="caption" color="text.secondary" sx={{ mt: 0.5, display: 'block' }}>
                {parameters.loadingRatio > 0.9 ? '  Higher modeled enhancement expected' : 'Loading affects reaction sites'}
                {' '}The 0.85 loading gate is the McKubre Pd-D literature correlation, reused on every host.
              </Typography>
            </Box>
            <Box sx={{ mb: 2 }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                <Typography variant="subtitle2">Temperature: {parameters.temperature} K</Typography>
                {parameters.temperature > 400 && (
                  <Chip label="High Temp" size="small" color="warning" sx={{ fontSize: '0.65rem' }} />
                )}
              </Box>
              <Slider
                value={parameters.temperature}
                onChange={(_, v) => onParameterChange('temperature', v)}
                min={selectedSystem === 'custom' ? 100 : 200}
                max={selectedSystem === 'custom' ? 2000 : 800}
                step={10}
                disabled={isLoading}
              />
              <Typography variant="caption" color="text.secondary" sx={{ mt: 0.5, display: 'block' }}>
                {parameters.temperature > 400 ? '  Affects screening length & enhancement' : 'Lower temp = longer screening length'}
              </Typography>
            </Box>
          </Grid>
          <Grid size={{ xs: 12, md: 6 }}>
            <Box sx={{ mb: 2 }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                <Typography variant="subtitle2">Driving Pressure: {parameters.drivingPressure} bar</Typography>
                {parameters.drivingPressure > 2.0 && (
                  <Chip label="High Pressure" size="small" color="error" sx={{ fontSize: '0.65rem' }} />
                )}
              </Box>
              <Slider
                value={parameters.drivingPressure}
                onChange={(_, v) => onParameterChange('drivingPressure', v)}
                min={selectedSystem === 'custom' ? 0.1 : 0.5}
                max={selectedSystem === 'custom' ? 10 : 5.0}
                step={0.1}
                disabled={isLoading}
              />
              <Typography variant="caption" color="text.secondary" sx={{ mt: 0.5, display: 'block' }}>
                {parameters.drivingPressure > 2.0 ? '  Faster collapse, higher compression' : 'Controls bubble collapse rate'}
              </Typography>
            </Box>
            <Box sx={{ mb: 2 }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                <Typography variant="subtitle2">Frequency: {parameters.frequency} kHz</Typography>
                <Chip
                  label={formatCycleTimeChip(parameters.frequency)}
                  size="small"
                  color="info"
                  sx={{ fontSize: '0.65rem' }}
                />
              </Box>
              <Slider
                value={parameters.frequency}
                onChange={(_, v) => onParameterChange('frequency', v)}
                min={selectedSystem === 'custom' ? 1 : 5}
                max={selectedSystem === 'custom' ? 100 : 50}
                step={1}
                disabled={isLoading}
                aria-label="Frequency kHz"
              />
              <Typography variant="caption" color="text.secondary" sx={{ mt: 0.5, display: 'block' }}>
                Higher frequency shortens the physical period (20 kHz = 50 μs). The 3D cycle is stretched to a few seconds so Expansion → Collapse → Minimum → Rebound can be watched.
              </Typography>
            </Box>
          </Grid>
        </Grid>

        <Accordion sx={{ mb: 2, '&:before': { display: 'none' } }} disableGutters>
          <AccordionSummary expandIcon={<ExpandMoreIcon />} sx={{ minHeight: 36, '& .MuiAccordionSummary-content': { my: 0.5 } }}>
            <Typography variant="subtitle2" color="text.secondary">Advanced Parameters</Typography>
          </AccordionSummary>
          <AccordionDetails sx={{ pt: 0 }}>
            <Box sx={{ mb: 2 }}>
              <Typography variant="caption" color="text.secondary">
                Initial Bubble Radius: {parameters.initialBubbleRadius} μm
              </Typography>
              <Slider
                value={parameters.initialBubbleRadius}
                onChange={(_, v) => onParameterChange('initialBubbleRadius', v)}
                min={1}
                max={50}
                step={0.1}
                disabled={isLoading}
                size="small"
              />
              <UsedByCaption controlKey="initialBubbleRadius" />
            </Box>
            <Box sx={{ mb: 2 }}>
              <Typography variant="caption" color="text.secondary">
                Defect Density: {(parameters.defectDensity == null ? 1e16 : Number(parameters.defectDensity)).toExponential(0)} m^-3
              </Typography>
              <Slider
                value={Math.log10(parameters.defectDensity || 1e16)}
                onChange={(_, v) => onParameterChange('defectDensity', Math.pow(10, v))}
                min={14}
                max={18}
                step={0.5}
                disabled={isLoading}
                size="small"
              />
              <UsedByCaption controlKey="defectDensity" />
            </Box>
            <Box sx={{ mb: 2 }}>
              <Typography variant="caption" color="text.secondary">
                Surface Roughness: {((parameters.surfaceRoughness || 5e-9) * 1e9).toFixed(1)} nm
              </Typography>
              <Slider
                value={Math.log10((parameters.surfaceRoughness || 5e-9) * 1e9)}
                onChange={(_, v) => onParameterChange('surfaceRoughness', Math.pow(10, v) * 1e-9)}
                min={-1}
                max={2}
                step={0.1}
                disabled={isLoading}
                size="small"
              />
              <UsedByCaption controlKey="surfaceRoughness" />
            </Box>
            <Box sx={{ mb: 2 }}>
              <Typography variant="caption" color="text.secondary">
                Grain Size: {((parameters.grainSize || 50e-9) * 1e9).toFixed(0)} nm
              </Typography>
              <Slider
                value={(parameters.grainSize || 50e-9) * 1e9}
                onChange={(_, v) => onParameterChange('grainSize', v * 1e-9)}
                min={10}
                max={500}
                step={10}
                disabled={isLoading}
                size="small"
              />
              <UsedByCaption controlKey="grainSize" />
            </Box>
            <Box sx={{ mb: 1 }}>
              <Typography variant="caption" color="text.secondary">
                Acoustic Cycles: {parameters.numCycles || 2}
              </Typography>
              <Slider
                value={parameters.numCycles || 2}
                onChange={(_, v) => onParameterChange('numCycles', v)}
                min={1}
                max={10}
                step={1}
                disabled={isLoading}
                size="small"
                marks={[{ value: 1, label: '1' }, { value: 5, label: '5' }, { value: 10, label: '10' }]}
              />
              <UsedByCaption controlKey="numCycles" />
            </Box>
          </AccordionDetails>
        </Accordion>

        <Accordion sx={{ mb: 1, '&:before': { display: 'none' } }} disableGutters>
          <AccordionSummary expandIcon={<ExpandMoreIcon />} sx={{ minHeight: 36, '& .MuiAccordionSummary-content': { my: 0.5 } }}>
            <Typography variant="subtitle2" color="text.secondary">Reaction Rate &amp; Uncertainty</Typography>
          </AccordionSummary>
          <AccordionDetails sx={{ pt: 0 }}>
            <FormControl size="small" fullWidth sx={{ mb: 2 }}>
              <InputLabel>Rate Formalism</InputLabel>
              <Select
                value={rateMode}
                label="Rate Formalism"
                onChange={(e) => onRateModeChange(e.target.value)}
                disabled={isLoading}
              >
                <MenuItem value="two_body">Two-body (reference baseline)</MenuItem>
                <MenuItem value="trapped_state">Trapped-state (speculative TSC)</MenuItem>
                <MenuItem value="three_body">Three-body p+e+d (cavitation chain)</MenuItem>
              </Select>
            </FormControl>
            <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 1.5 }}>
              {rateMode === 'trapped_state'
                ? 'Speculative: trapped-state cluster rate from simulator assumptions (RR-006; trap separation is not Takahashi\'s TSC minimum). Many orders above the baseline; exploratory only.'
                : rateMode === 'three_body'
                  ? 'Speculative: p+e⁻→n then n+d under cavitation compression (Widom–Larsen class + OP/NASA LCF). Default conversion ≪ 1; not a validated LENR proof.'
                  : 'Conservative textbook thermonuclear rate; reported as a lower bound.'}
            </Typography>
            <FormControlLabel
              control={
                <Switch
                  checked={includeUncertainty}
                  onChange={(e) => onIncludeUncertaintyChange(e.target.checked)}
                  disabled={isLoading}
                  size="small"
                />
              }
              label={<Typography variant="caption">Quantify uncertainty (Sobol)</Typography>}
            />
            {includeUncertainty && (
              <Box sx={{ mt: 1 }}>
                <Typography variant="caption" color="text.secondary">
                  Sobol samples: {uncertaintySamples}
                </Typography>
                <Slider
                  value={uncertaintySamples}
                  onChange={(_, v) => onUncertaintySamplesChange(v)}
                  min={16}
                  max={1024}
                  step={16}
                  disabled={isLoading}
                  size="small"
                  marks={[{ value: 256, label: '256' }, { value: 1024, label: '1024' }]}
                />
                <TextField
                  label="Random seed (optional)"
                  type="number"
                  size="small"
                  fullWidth
                  value={randomSeed}
                  onChange={(e) => onRandomSeedChange(e.target.value)}
                  disabled={isLoading}
                  placeholder="deterministic if set"
                  sx={{ mt: 1 }}
                />
                <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 0.5 }}>
                  Higher sample counts increase accuracy but add backend time.
                </Typography>
              </Box>
            )}
          </AccordionDetails>
        </Accordion>
      </AccordionDetails>
    </Accordion>
  );
}
