import React from 'react';
import { Alert, Box, Typography } from '@mui/material';
import HeatBridgeHonestyChips from '../physics/HeatBridgeHonestyChips';
import LiteratureHeatComparison, {
  resolveLiteratureHeatComparison,
} from '../physics/LiteratureHeatComparison';
import TheoryTogglePanel from '../physics/TheoryTogglePanel';
import { buildTheoryConditions } from '../../utils/theoryConditions';

export default function TheoryTestbedPanel({ parameters, theoryResult }) {
  const comparison = resolveLiteratureHeatComparison({
    simulationData: theoryResult,
    literatureId: parameters?.literatureId || parameters?.literature_id,
    hostMaterial: parameters?.hostMaterial || parameters?.host_material,
    reactant: parameters?.reactant,
    radiant: Boolean(parameters?.radiantCalorimetry || parameters?.radiant_calorimetry),
    heatingMode: parameters?.heatingMode || parameters?.heating_mode,
  });
  return (
    <Box>
      <HeatBridgeHonestyChips
        observablesBridge={theoryResult?.observables_bridge}
        analyticsTransparency={theoryResult?.analytics_transparency}
        testIdPrefix="testbed-heat-bridge-honesty"
      />
      {comparison && (
        <Box sx={{ mb: 2 }} data-testid="testbed-literature-heat">
          <LiteratureHeatComparison
            comparison={comparison}
            modelWatts={theoryResult?.total_energy_watts}
            testIdPrefix="testbed-literature-heat-readout"
          />
        </Box>
      )}
      <Alert severity="info" sx={{ mb: 3 }}>
        <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 1 }}>
          LENR Theory Testbed
        </Typography>
        <Typography variant="body2">
          Toggle individual theory modules on/off, adjust parameters, and compare
          their contributions side-by-side. Run the pipeline to see each theory&apos;s
          enhancement factor and confidence under the current simulation conditions.
        </Typography>
      </Alert>
      <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 2 }}>
        Electron density follows the selected host
        ({buildTheoryConditions({ parameters }).electron_density.toExponential(2)} m⁻³).
        Handbook host values are not a LENR claim.
      </Typography>
      <Typography
        variant="caption"
        color="text.secondary"
        sx={{ display: 'block', mb: 2 }}
        data-testid="testbed-roughness-gap-assumption"
      >
        Theory Testbed maps surface roughness to gap and crack width
        ({buildTheoryConditions({ parameters }).gap_width_nm.toFixed(1)} nm).
        That roughness-to-gap mapping is a Testbed assumption, not a bubble-lattice coupling.
      </Typography>
      <TheoryTogglePanel conditions={buildTheoryConditions({ parameters })} />
    </Box>
  );
}
