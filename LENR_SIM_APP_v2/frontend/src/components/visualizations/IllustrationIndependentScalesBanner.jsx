import React, { useMemo } from 'react';
import PropTypes from 'prop-types';
import { Alert, Stack, Typography } from '@mui/material';
import {
  BUBBLE_VIS_RADIUS_FACTOR_MAX,
  BUBBLE_VIS_RADIUS_FACTOR_MIN,
} from '../../utils/bubbleVisualScale';
import { buildLatticeScaleDescriptor } from '../../utils/materialScale';
import { ILLUSTRATION_INDEPENDENT_SCALES_NOTE } from '../../utils/vizPresentationMode';

const DEFAULT_LATTICE_SPACING_VIS = 1;

export default function IllustrationIndependentScalesBanner({ parameters }) {
  const hostMaterial = parameters?.hostMaterial || parameters?.material || 'palladium';
  const latticeDescriptor = useMemo(
    () => buildLatticeScaleDescriptor({
      material: hostMaterial,
      latticeSpacingVisUnits: DEFAULT_LATTICE_SPACING_VIS,
    }),
    [hostMaterial],
  );

  return (
    <Alert
      severity="info"
      icon={false}
      sx={{ mb: 1 }}
      data-testid="illustration-independent-scales-banner"
    >
      <Typography variant="body2" sx={{ fontWeight: 600 }}>
        {ILLUSTRATION_INDEPENDENT_SCALES_NOTE}
      </Typography>
      <Stack component="ul" sx={{ m: '6px 0 0', pl: 2.5 }} spacing={0.25}>
        <Typography component="li" variant="caption" color="text.secondary">
          Bubble display: R/R₀ clamped {BUBBLE_VIS_RADIUS_FACTOR_MIN}–{BUBBLE_VIS_RADIUS_FACTOR_MAX}{' '}
          with an additional phase envelope (not shared with the lattice nm ruler).
        </Typography>
        <Typography component="li" variant="caption" color="text.secondary" data-testid="illustration-lattice-scale-label">
          Lattice display: {latticeDescriptor.label} — {latticeDescriptor.note}
        </Typography>
      </Stack>
    </Alert>
  );
}

IllustrationIndependentScalesBanner.propTypes = {
  parameters: PropTypes.object,
};

IllustrationIndependentScalesBanner.defaultProps = {
  parameters: {},
};