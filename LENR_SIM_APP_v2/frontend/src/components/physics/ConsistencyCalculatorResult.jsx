import React from 'react';
import { Box, Table, TableBody, TableCell, TableHead, TableRow, Typography } from '@mui/material';
import { formatSci } from '../../utils/consistencyCalculatorFormat';

function CountCell({ value }) {
  return (
    <TableCell align="right">
      {value === null || value === undefined ? 'not supplied' : formatSci(value)}
    </TableCell>
  );
}

export function ConsistencySection4Table({ section4 }) {
  if (!section4) return null;
  return (
    <Box sx={{ mb: 3 }} data-testid="cc-section4-table">
      <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
        Review 03 §4 table (named full-deposition case ε = 1)
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
        {section4.deposited_fraction_label} Q = {section4.q_MeV} MeV on the hypothetical D+D → ⁴He
        energy account. Sink: {section4.energy_momentum_sink}.
      </Typography>
      <Table size="small">
        <TableHead>
          <TableRow>
            <TableCell>Assumed excess heat</TableCell>
            <TableCell align="right">Required events/s</TableCell>
            <TableCell align="right">Produced ⁴He / day</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {(section4.rows || []).map((row) => (
            <TableRow key={row.power_W}>
              <TableCell>{row.power_W} W</TableCell>
              <TableCell align="right" data-testid={`cc-section4-rate-${row.power_W}`}>
                {formatSci(row.required_event_rate_s, 2)}
              </TableCell>
              <TableCell align="right">{formatSci(row.produced_he4_per_day, 2)}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </Box>
  );
}

function AssumptionsBlock({ assumptionsUsed, stale }) {
  if (!assumptionsUsed) return null;
  const lines = [
    `Mode: ${assumptionsUsed.mode}`,
    `Channel: ${assumptionsUsed.channel_id}`,
    assumptionsUsed.mode === 'inverse'
      ? `Assumed excess heat P = ${assumptionsUsed.power_W} W`
      : `Event rate = ${assumptionsUsed.event_rate_s} s⁻¹ · duration = ${assumptionsUsed.duration_s} s`,
    `Deposited fraction ε = ${assumptionsUsed.deposited_fraction}`,
    `Sink: ${assumptionsUsed.energy_momentum_sink}`,
  ];
  return (
    <Box
      sx={{ mt: 1, p: 1.5, borderRadius: 1, bgcolor: 'action.hover' }}
      data-testid="cc-assumptions-used"
      aria-live="polite"
    >
      <Typography variant="caption" color="text.secondary" display="block" sx={{ fontWeight: 600 }}>
        Assumptions for this answer{stale ? ' (stale — inputs edited)' : ''}
      </Typography>
      {lines.map((line) => (
        <Typography key={line} variant="caption" color="text.secondary" display="block">
          {line}
        </Typography>
      ))}
    </Box>
  );
}

export default function ConsistencyCalculatorResult({ result, assumptionsUsed, stale }) {
  if (!result) return null;
  return (
    <Box sx={{ mt: 3 }} data-testid="cc-result">
      <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
        {result.output_kind === 'conditional_requirement'
          ? 'Conditional requirement'
          : result.output_kind}
      </Typography>
      <Typography variant="body2" data-testid="cc-result-q">
        Channel {result.channel_id}: Q = {result.q_MeV} MeV ({formatSci(result.q_J)} J). Sink:{' '}
        {result.energy_momentum_sink}. ε = {result.deposited_fraction}.
      </Typography>
      {result.mode === 'inverse' ? (
        <Typography variant="body2" data-testid="cc-result-rate">
          Required events/s: {formatSci(result.required_event_rate_s)}. Produced ⁴He/day:{' '}
          {formatSci(result.produced_he4_per_day)}.
        </Typography>
      ) : (
        <Box data-testid="cc-result-forward">
          <Typography variant="body2">
            Deposited power: {formatSci(result.deposited_power_W)} W. Deposited energy:{' '}
            {formatSci(result.deposited_energy_J)} J.
          </Typography>
          <Table size="small" sx={{ mt: 1 }}>
            <TableHead>
              <TableRow>
                <TableCell>Product</TableCell>
                <TableCell align="right">Produced</TableCell>
                <TableCell align="right">Recovered</TableCell>
                <TableCell align="right">Detected</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {Object.keys(result.inventory?.produced || {}).map((product) => (
                <TableRow key={product}>
                  <TableCell>{product}</TableCell>
                  <CountCell value={result.inventory.produced[product]} />
                  <CountCell value={result.inventory.recovered[product]} />
                  <CountCell value={result.inventory.detected[product]} />
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </Box>
      )}
      <AssumptionsBlock assumptionsUsed={assumptionsUsed} stale={stale} />
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }}>
        {result.notes}
      </Typography>
    </Box>
  );
}
