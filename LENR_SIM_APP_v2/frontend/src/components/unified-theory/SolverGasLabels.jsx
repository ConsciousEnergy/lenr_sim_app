import React from 'react';
import { Typography } from '@mui/material';
import {
  formatModelGasFill,
  formatSolverValidityBand,
  GAS_FILL_HONESTY,
  resolveModelGasFill,
  resolveSolverThatRan,
  resolveSolverValidity,
  VALIDITY_HONESTY,
} from '../../utils/solverGasLabels';

export default function SolverGasLabels({ simulationData, testIdPrefix = '' }) {
  const solver = resolveSolverThatRan(simulationData);
  const validity = resolveSolverValidity(simulationData);
  const gasFill = resolveModelGasFill(simulationData);
  if (!solver && !validity && !gasFill) return null;
  const tid = (id) => (testIdPrefix ? `${testIdPrefix}${id}` : id);

  return (
    <>
      {solver && (
        <Typography data-testid={tid('solver-that-ran')}>
          Solver that ran: <strong>{solver.label}</strong>
          {solver.kmAutoSelected ? ' · KM auto-selected' : ''}
        </Typography>
      )}
      {validity && (
        <Typography data-testid={tid('solver-validity-band')}>
          Validity band for that solver:{' '}
          <strong>{formatSolverValidityBand(validity)}</strong>
          . {VALIDITY_HONESTY}
        </Typography>
      )}
      {gasFill && (
        <Typography data-testid={tid('model-gas-fill')}>
          Model bubble fill: <strong>{formatModelGasFill(gasFill)}</strong>
          . {GAS_FILL_HONESTY}
        </Typography>
      )}
    </>
  );
}
