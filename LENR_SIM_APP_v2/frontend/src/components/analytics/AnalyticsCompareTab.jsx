/**
 * Compare tab — side-by-side selected History rows.
 */
import React from 'react';
import {
  Alert,
  Box,
  Divider,
  Grid,
  Paper,
  Stack,
  Typography,
} from '@mui/material';
import { Compare as CompareIcon } from '@mui/icons-material';
import {
  formatEnergyKev,
  formatEnhancement,
  formatFusionRate,
  formatPowerWatts,
} from './analyticsFormatters';
import ClaimTierChip from './ClaimTierChip';
import LiteratureHeatComparison, {
  resolveLiteratureHeatComparison,
} from '../physics/LiteratureHeatComparison';
import { associationFromHistoryRow } from './literatureHeatComparisonFreeze';

export default function AnalyticsCompareTab({
  selectedSimulations = [],
  simulationHistory = [],
}) {
  return (
    <>
      <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600, mb: 1 }}>
        Compare selected runs
      </Typography>
      <Alert severity="info" sx={{ mb: 3 }} data-testid="compare-select-hint">
        Select 2 or more simulations from the Evidence tab (History) to compare them side by
        side. Compared values are SQL/model fields — not lab posteriors.
      </Alert>

      {selectedSimulations.length >= 2 ? (
        <Grid container spacing={3}>
          {selectedSimulations.slice(0, 4).map((id) => {
            const sim = simulationHistory.find((s) => s.id === id);
            if (!sim) return null;

            return (
              <Grid size={{ xs: 12, md: 6, lg: 3 }} key={id}>
                <Paper sx={{ p: 2 }}>
                  <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
                    {sim.name || sim.type}
                  </Typography>
                  <Divider sx={{ my: 1 }} />
                  <Stack spacing={1}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                      <Typography variant="body2" color="text.secondary">
                        Material:
                      </Typography>
                      <Typography variant="body2">{sim.material}</Typography>
                    </Box>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                      <Typography variant="body2" color="text.secondary">
                        Temperature:
                      </Typography>
                      <Typography variant="body2">
                        {sim.temperature == null ? 'unavailable' : `${sim.temperature.toFixed(1)} K`}
                      </Typography>
                    </Box>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                      <Typography variant="body2" color="text.secondary">
                        Pressure:
                      </Typography>
                      <Typography variant="body2">
                        {sim.pressure == null ? 'unavailable' : `${sim.pressure.toFixed(2)} bar`}
                      </Typography>
                    </Box>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 0.5 }}>
                      <Typography variant="body2" color="text.secondary">
                        Enhancement:
                      </Typography>
                      <Stack direction="row" spacing={0.5} alignItems="center">
                        <Typography variant="body2" sx={{ fontWeight: 600, color: 'primary.main' }}>
                          {
                            formatEnhancement(
                              sim.enhancementFactor,
                              sim.enhancementSaturated,
                              sim.log10EnhancementRaw,
                            ).label
                          }
                        </Typography>
                        <ClaimTierChip
                          tier="speculative_exploratory"
                          testId={`compare-enhancement-tier-${id}`}
                        />
                      </Stack>
                    </Box>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                      <Typography variant="body2" color="text.secondary">
                        Energy (keV):
                      </Typography>
                      <Typography variant="body2">{formatEnergyKev(sim.energyOutput)}</Typography>
                    </Box>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                      <Typography variant="body2" color="text.secondary">
                        Power (W):
                      </Typography>
                      <Typography variant="body2">
                        {formatPowerWatts(sim.excessHeatWatts)}
                      </Typography>
                    </Box>
                    <LiteratureHeatComparison
                      comparison={resolveLiteratureHeatComparison(
                        associationFromHistoryRow(sim),
                      )}
                      compact
                      testIdPrefix={`compare-literature-heat-${id}`}
                    />
                    <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                      <Typography variant="body2" color="text.secondary">
                        Fusion Rate (m⁻³ s⁻¹):
                      </Typography>
                      <Typography variant="body2" data-testid={`compare-fusion-rate-${id}`}>
                        {sim.fusionRateLabel || formatFusionRate(sim)}
                      </Typography>
                    </Box>
                  </Stack>
                </Paper>
              </Grid>
            );
          })}
        </Grid>
      ) : (
        <Paper sx={{ p: 4, textAlign: 'center' }}>
          <CompareIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
          <Typography variant="h6" color="text.secondary">
            Select simulations to compare
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
            Go to the Evidence tab and check at least 2 simulations
          </Typography>
        </Paper>
      )}
    </>
  );
}
