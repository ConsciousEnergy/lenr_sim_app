import React from 'react';
import { Alert, Box, Typography } from '@mui/material';
import HeatBridgeHonestyChips from '../physics/HeatBridgeHonestyChips';
import TheoryTogglePanel from '../physics/TheoryTogglePanel';
import { buildTheoryConditions } from '../../utils/theoryConditions';

export default function TheoryTestbedPanel({ parameters, theoryResult }) {
  return (
    <Box>
      <HeatBridgeHonestyChips
        observablesBridge={theoryResult?.observables_bridge}
        analyticsTransparency={theoryResult?.analytics_transparency}
        testIdPrefix="testbed-heat-bridge-honesty"
      />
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
      <TheoryTogglePanel conditions={buildTheoryConditions({ parameters })} />
    </Box>
  );
}
