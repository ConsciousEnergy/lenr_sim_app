/**
 * Analytics Evidence catalog: Miles / Kasagi / McKubre literature heat.
 * Comparison only — does not fit the engine or raise claim tiers.
 */
import React, { useEffect, useState } from 'react';
import {
  Alert,
  AlertTitle,
  Chip,
  Paper,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material';
import LiteratureHeatComparison from '../physics/LiteratureHeatComparison';
import { fetchLiteratureHeatComparison } from './fetchLiteratureHeatComparison';
import { LITERATURE_HEAT_COMPARISON_FREEZE } from './literatureHeatComparisonFreeze';

export default function LiteratureHeatComparisonPanel() {
  const [board, setBoard] = useState(LITERATURE_HEAT_COMPARISON_FREEZE);
  const [source, setSource] = useState('spa_freeze');

  useEffect(() => {
    const controller = new AbortController();
    let cancelled = false;
    fetchLiteratureHeatComparison({ signal: controller.signal }).then((live) => {
      if (cancelled || !live) return;
      setBoard({
        ...LITERATURE_HEAT_COMPARISON_FREEZE,
        ...live,
        closes_eq_open: false,
        lenr_proved: false,
        claim_tier_raised: false,
        engine_fitted_to_literature_watts: false,
      });
      setSource('live_api');
    });
    return () => {
      cancelled = true;
      controller.abort();
    };
  }, []);

  return (
    <Paper sx={{ p: 2, mb: 2 }} data-testid="literature-heat-comparison-panel">
      <Typography variant="h6" gutterBottom>
        Literature heat beside model watts
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        Miles, Kasagi, and McKubre literature Q, typed MoE class, and pairing
        status. Model watts stay model watts. The engine is not fitted to
        0.52 W or 1.1 W.
      </Typography>
      <Alert severity="warning" sx={{ mb: 1.5 }} data-testid="literature-heat-comparison-honesty">
        <AlertTitle>Comparison only — not proof</AlertTitle>
        <Typography variant="body2" sx={{ mb: 1 }}>
          {board.honesty || LITERATURE_HEAT_COMPARISON_FREEZE.honesty}
        </Typography>
        <Stack direction="row" spacing={0.5} useFlexGap flexWrap="wrap">
          <Chip label="lenr_proved: false" size="small" color="warning" variant="outlined" />
          <Chip
            size="small"
            variant="outlined"
            color={source === 'live_api' ? 'success' : 'default'}
            label={`source: ${source}`}
            data-testid="literature-heat-comparison-source"
          />
          <Chip
            size="small"
            variant="outlined"
            label={`Kasagi discovery-grade pairs: ${board.n_discovery_grade_calorimetry_pairs}`}
            data-testid="literature-heat-comparison-kasagi-pairs"
          />
        </Stack>
      </Alert>
      <TableContainer>
        <Table size="small" data-testid="literature-heat-comparison-table">
          <TableHead>
            <TableRow>
              <TableCell>literature_id</TableCell>
              <TableCell>literature Q / MoE / pairing</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {(board.rows || []).map((row) => (
              <TableRow
                key={row.literature_id}
                data-testid={`literature-heat-comparison-board-${row.literature_id}`}
              >
                <TableCell sx={{ verticalAlign: 'top', fontFamily: 'monospace', fontSize: '0.75rem' }}>
                  {row.literature_id}
                </TableCell>
                <TableCell>
                  <LiteratureHeatComparison
                    comparison={{
                      associated: true,
                      rows: [row],
                      honesty: board.honesty,
                    }}
                    compact
                    testIdPrefix={`literature-heat-board-${row.literature_id}`}
                  />
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Paper>
  );
}
