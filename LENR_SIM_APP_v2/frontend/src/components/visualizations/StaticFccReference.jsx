/**
 * Static geometric FCC reference panel (Review 06 item 6).
 *
 * Ideal FCC spacing in nm only. No simulated occupancy, no atomic motion,
 * and not the animated bubble–lattice scene.
 */
import React, { useMemo } from 'react';
import PropTypes from 'prop-types';
import {
  Alert,
  Box,
  Chip,
  Paper,
  Stack,
  Typography,
} from '@mui/material';
import { CLAIM_TIERS } from '../../utils/theoryGovernance';
import {
  buildStaticFccReference,
  FCC_REFERENCE_COPY,
  formatNm,
  projectFccIsometric,
} from '../../utils/fccReference';

const SPACING_TIER = CLAIM_TIERS.established_reference;

const DIAGRAM = {
  width: 280,
  height: 220,
  originX: 140,
  originY: 168,
  cellPx: 78,
};

function StaticFccDiagram({ reference }) {
  const layout = {
    originX: DIAGRAM.originX,
    originY: DIAGRAM.originY,
    cellPx: DIAGRAM.cellPx,
  };
  const projectedSites = reference.sites.map((site) => ({
    ...site,
    ...projectFccIsometric(site.frac, layout),
  }));
  const projectedEdges = reference.edges.map(([a, b], index) => {
    const start = projectFccIsometric(a, layout);
    const end = projectFccIsometric(b, layout);
    return { key: `edge-${index}`, start, end };
  });
  const aStart = projectFccIsometric([0, 0, 0], layout);
  const aEnd = projectFccIsometric([1, 0, 0], layout);

  return (
    <Box
      data-testid="static-fcc-reference-frame"
      sx={{
        width: '100%',
        maxWidth: DIAGRAM.width,
        border: '1px solid',
        borderColor: 'divider',
        bgcolor: 'background.default',
        overflow: 'hidden',
      }}
    >
      <svg
        width="100%"
        height={DIAGRAM.height}
        viewBox={`0 0 ${DIAGRAM.width} ${DIAGRAM.height}`}
        role="img"
        aria-label="Static ideal FCC conventional cell, geometric spacing only"
        data-testid="static-fcc-reference-svg"
      >
        {projectedEdges.map((edge) => (
          <line
            key={edge.key}
            x1={edge.start.x}
            y1={edge.start.y}
            x2={edge.end.x}
            y2={edge.end.y}
            stroke="currentColor"
            strokeOpacity={0.45}
            strokeWidth={1}
          />
        ))}
        <line
          x1={aStart.x}
          y1={aStart.y}
          x2={aEnd.x}
          y2={aEnd.y}
          stroke="currentColor"
          strokeWidth={2}
          data-testid="static-fcc-reference-a-edge"
        />
        <text
          x={(aStart.x + aEnd.x) / 2}
          y={(aStart.y + aEnd.y) / 2 + 14}
          fill="currentColor"
          fontSize="10"
          textAnchor="middle"
          data-testid="static-fcc-reference-a-label"
        >
          {`a = ${formatNm(reference.latticeConstantNm)}`}
        </text>
        {projectedSites.map((site) => (
          <circle
            key={site.id}
            cx={site.x}
            cy={site.y}
            r={site.role === 'face' ? 4.5 : 5.5}
            fill="currentColor"
            fillOpacity={site.role === 'face' ? 0.75 : 1}
            data-testid={`static-fcc-site-${site.id}`}
            data-role={site.role}
          />
        ))}
      </svg>
    </Box>
  );
}

StaticFccDiagram.propTypes = {
  reference: PropTypes.shape({
    latticeConstantNm: PropTypes.number.isRequired,
    sites: PropTypes.arrayOf(PropTypes.shape({
      id: PropTypes.string.isRequired,
      frac: PropTypes.arrayOf(PropTypes.number).isRequired,
      role: PropTypes.string.isRequired,
    })).isRequired,
    edges: PropTypes.arrayOf(PropTypes.array).isRequired,
  }).isRequired,
};

export default function StaticFccReference({ parameters }) {
  const reference = useMemo(
    () => buildStaticFccReference(parameters),
    [parameters],
  );

  return (
    <Paper
      variant="outlined"
      sx={{ p: 1.5 }}
      data-testid="static-fcc-reference"
      component="section"
      aria-label="Static geometric FCC reference"
    >
      <Stack direction="row" spacing={1} alignItems="center" flexWrap="wrap" useFlexGap>
        <Typography variant="subtitle1">{FCC_REFERENCE_COPY.title}</Typography>
        <Chip
          size="small"
          variant="outlined"
          color={SPACING_TIER.color}
          label={SPACING_TIER.label}
          data-testid="static-fcc-reference-claim-tier"
        />
        <Chip
          size="small"
          color="default"
          variant="outlined"
          label="Geometric only"
          data-testid="static-fcc-reference-geometric-chip"
        />
      </Stack>
      <Typography
        variant="caption"
        color="text.secondary"
        display="block"
        sx={{ mt: 0.5 }}
        data-testid="static-fcc-reference-contract"
      >
        {FCC_REFERENCE_COPY.contract}
      </Typography>

      {!reference.ok ? (
        <Alert severity="warning" sx={{ mt: 1 }} data-testid="static-fcc-reference-error">
          {reference.reason}
        </Alert>
      ) : (
        <Box sx={{ mt: 1 }}>
          <StaticFccDiagram reference={reference} />
          <Typography variant="body2" data-testid="static-fcc-reference-material" sx={{ mt: 0.5 }}>
            Host material: <strong>{reference.materialLabel}</strong>
            {' · '}
            host structure: <strong>{reference.hostStructure.toUpperCase()}</strong>
          </Typography>
          <Typography variant="body2" data-testid="static-fcc-reference-lattice-constant">
            Lattice constant a: <strong>{formatNm(reference.latticeConstantNm)}</strong>
            {' '}
            (
            {reference.spacingSourceLabel}
            {' '}
            FCC spacing source)
          </Typography>
          <Typography variant="body2" data-testid="static-fcc-reference-nearest-neighbor">
            Nearest-neighbor spacing: <strong>{formatNm(reference.nearestNeighborNm)}</strong>
          </Typography>
          <Typography
            variant="caption"
            color="text.secondary"
            display="block"
            sx={{ mt: 0.5 }}
            data-testid="static-fcc-reference-note"
          >
            {reference.note}
          </Typography>
          {!reference.hostIsFcc && (
            <Alert severity="info" sx={{ mt: 1 }} data-testid="static-fcc-reference-non-fcc">
              Host is not FCC. The diagram remains an ideal FCC geometric reference.
            </Alert>
          )}
        </Box>
      )}
    </Paper>
  );
}

StaticFccReference.propTypes = {
  parameters: PropTypes.object,
};

StaticFccReference.defaultProps = {
  parameters: null,
};
