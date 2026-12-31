/**
 * Frozen holdout / typed residual board for Analytics Evidence.
 *
 * Shows each of the 19 literature baseline rows with train / holdout /
 * excluded and typed residual status. Does not invent σ_Q or treat seed
 * watts as measurements. insufficient_holdout_data is not a nature null
 * and not a positive LENR result.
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
import { fetchHoldoutStatusBoard } from './fetchHoldoutStatusBoard';
import { HOLDOUT_STATUS_BOARD_FREEZE } from './holdoutStatusBoardFreeze';

function partitionColor(partition) {
  if (partition === 'holdout') return 'warning';
  if (partition === 'excluded') return 'default';
  return 'info';
}

function statusColor(status) {
  if (status === 'computed') return 'success';
  if (status === 'seed_scale_q_not_a_measurement') return 'error';
  if (status === 'missing_sigma_q') return 'warning';
  return 'default';
}

export default function HoldoutStatusBoardPanel() {
  const [board, setBoard] = useState(HOLDOUT_STATUS_BOARD_FREEZE);
  const [source, setSource] = useState('spa_freeze');

  useEffect(() => {
    const controller = new AbortController();
    let cancelled = false;
    fetchHoldoutStatusBoard({ signal: controller.signal }).then((live) => {
      if (cancelled || !live) return;
      setBoard({
        ...HOLDOUT_STATUS_BOARD_FREEZE,
        ...live,
        closes_eq_open: false,
        lenr_proved: false,
        is_experimental_proof: false,
      });
      setSource('live_api');
    });
    return () => {
      cancelled = true;
      controller.abort();
    };
  }, []);

  const rows = board.rows || [];

  return (
    <Paper sx={{ p: 2, mb: 2 }} data-testid="holdout-status-board-panel">
      <Typography variant="h6" gutterBottom>
        Frozen holdout residual board
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        Each of the 19 <code>literature_baselines.v1.json</code> rows is shown
        with its frozen train / holdout / excluded assignment and typed residual
        status. Acceptance needs {board.min_computable_holdout_rows ?? 3}{' '}
        computable holdout rows. Current computable holdout count is{' '}
        <code>{board.n_computable_holdout}</code>.
      </Typography>

      <Alert severity="warning" sx={{ mb: 1.5 }} data-testid="holdout-status-board-honesty">
        <AlertTitle sx={{ overflowWrap: 'anywhere' }}>
          Verdict:{' '}
          <code data-testid="holdout-status-board-verdict">{board.verdict}</code>
        </AlertTitle>
        <Typography variant="body2" sx={{ mb: 1 }}>
          {board.honesty || HOLDOUT_STATUS_BOARD_FREEZE.honesty}
        </Typography>
        <Stack direction="row" spacing={0.5} useFlexGap flexWrap="wrap">
          <Chip label="lenr_proved: false" size="small" color="warning" variant="outlined" />
          <Chip
            label={`computable holdout: ${board.n_computable_holdout}`}
            size="small"
            variant="outlined"
            data-testid="holdout-status-board-computable"
          />
          <Chip
            size="small"
            variant="outlined"
            color={source === 'live_api' ? 'success' : 'default'}
            label={`source: ${source}`}
            data-testid="holdout-status-board-source"
            sx={{ fontFamily: 'monospace', fontSize: '0.65rem' }}
          />
          <Chip
            size="small"
            variant="outlined"
            label={`rows: ${board.n_rows}`}
            data-testid="holdout-status-board-n-rows"
          />
          <Chip
            size="small"
            variant="outlined"
            label={`holdout studies: ${board.n_holdout_studies ?? HOLDOUT_STATUS_BOARD_FREEZE.n_holdout_studies}`}
            data-testid="holdout-status-board-n-studies"
          />
        </Stack>
      </Alert>

      <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
        No row currently counts toward the holdout verdict. Train and excluded
        residuals stay outside validation.
      </Typography>
      <TableContainer>
        <Table
          size="small"
          data-testid="holdout-status-board-table"
          sx={{ tableLayout: 'fixed', width: '100%' }}
        >
          <TableHead>
            <TableRow>
              <TableCell sx={{ width: '42%' }}>literature_id</TableCell>
              <TableCell>partition / residual status</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {rows.map((row) => (
              <TableRow
                key={row.literature_id}
                data-testid={`holdout-status-board-row-${row.literature_id}`}
              >
                <TableCell sx={{ verticalAlign: 'top', overflowWrap: 'anywhere' }}>
                  <Typography
                    variant="body2"
                    sx={{ fontFamily: 'monospace', fontSize: '0.75rem' }}
                  >
                    {row.literature_id}
                  </Typography>
                </TableCell>
                <TableCell sx={{ overflowWrap: 'anywhere' }}>
                  <Stack direction="row" spacing={0.5} useFlexGap flexWrap="wrap">
                    <Chip
                      size="small"
                      color={partitionColor(row.partition)}
                      variant="outlined"
                      label={row.partition}
                      data-testid={`holdout-status-board-partition-${row.literature_id}`}
                      sx={{ fontFamily: 'monospace', fontSize: '0.6rem', height: 18 }}
                    />
                  </Stack>
                  <Typography
                    variant="caption"
                    display="block"
                    data-testid={`holdout-status-board-status-${row.literature_id}`}
                    data-status={row.residual_status}
                    sx={{
                      mt: 0.5,
                      fontFamily: 'monospace',
                      color: statusColor(row.residual_status) === 'error'
                        ? 'error.main'
                        : statusColor(row.residual_status) === 'success'
                          ? 'success.main'
                          : 'text.primary',
                    }}
                  >
                    {row.residual_status}
                  </Typography>
                  <Typography
                    variant="caption"
                    color="text.secondary"
                    display="block"
                    data-testid={`holdout-status-board-used-${row.literature_id}`}
                  >
                    holdout verdict: {row.used_in_holdout_verdict ? 'yes' : 'no'}
                  </Typography>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Paper>
  );
}
