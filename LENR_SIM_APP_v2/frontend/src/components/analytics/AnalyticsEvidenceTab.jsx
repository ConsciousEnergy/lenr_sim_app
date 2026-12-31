/**
 * Evidence tab — holdout verdict and literature comparison first, then σ ladder,
 * science evidence, and History with honest-closure chips.
 */
import React from 'react';
import {
  Box,
  Button,
  Checkbox,
  Chip,
  FormControl,
  IconButton,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TablePagination,
  TableRow,
  Tooltip,
  Typography,
} from '@mui/material';
import {
  Delete as DeleteIcon,
  Refresh as RefreshIcon,
  Visibility as ViewIcon,
} from '@mui/icons-material';
import AnalyticsScienceEvidencePanel from './AnalyticsScienceEvidencePanel';
import ExperimentHonestClosureChips from './ExperimentHonestClosureChips';
import ExperimentSourceChip from './ExperimentSourceChip';
import HoldoutStatusBoardPanel from './HoldoutStatusBoardPanel';
import LiteratureHeatComparisonPanel from './LiteratureHeatComparisonPanel';
import LiteratureHeatComparison, {
  resolveLiteratureHeatComparison,
} from '../physics/LiteratureHeatComparison';
import { associationFromHistoryRow } from './literatureHeatComparisonFreeze';
import SHeatLadderPanel from './SHeatLadderPanel';
import {
  formatAssociation,
  formatEnergyKev,
  formatEnhancement,
  formatFusionRate,
  formatPowerWatts,
} from './analyticsFormatters';

export default function AnalyticsEvidenceTab({
  simulationHistory = [],
  selectedSimulations = [],
  onSelectSimulation,
  onSelectAll,
  onRefresh,
  onClearHistory,
  onDeleteExperiment,
  onViewDetails,
  historySourceClass,
  onHistorySourceClass,
  historySortBy,
  onHistorySortBy,
  page,
  rowsPerPage,
  totalExperiments,
  onPageChange,
  onRowsPerPageChange,
}) {
  return (
    <Stack spacing={2}>
      <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600 }}>
        Holdout verdict and literature comparison
      </Typography>
      <Typography variant="body2" color="text.secondary" data-testid="evidence-landing-blurb">
        The frozen holdout verdict and Miles / Kasagi / McKubre literature heat
        sit first. SQL session averages and charts stay on Overview.
      </Typography>
      <HoldoutStatusBoardPanel />
      <LiteratureHeatComparisonPanel />
      <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600 }}>
        Science evidence & honest closure
      </Typography>
      <Typography variant="body2" color="text.secondary" data-testid="evidence-honesty-blurb">
        Scores are model association, not laboratory measurements.
      </Typography>
      <Box
        component="details"
        data-testid="evidence-honesty-details"
        sx={{ mt: -1 }}
      >
        <Box component="summary" sx={{ cursor: 'pointer' }}>
          <Typography component="span" variant="body2" sx={{ fontWeight: 600 }}>
            Details
          </Typography>
        </Box>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.75 }}>
          Eligible / AFFIRM payloads are bookkeeping only — they do not close EQ-OPEN-*
          or set <code>lenr_proved</code>. Soft chips stay <code>analytics_gates_clear</code>,
          never “≥5σ met”.
        </Typography>
      </Box>
      <AnalyticsScienceEvidencePanel />
      <SHeatLadderPanel />

      <Paper sx={{ p: 2 }} data-testid="evidence-history-panel">
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            mb: 2,
            flexWrap: 'wrap',
            gap: 1,
          }}
        >
          <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600 }}>
            Simulation history
          </Typography>
          <Stack direction="row" spacing={1}>
            <Button startIcon={<RefreshIcon />} onClick={onRefresh}>
              Refresh
            </Button>
            <Button startIcon={<DeleteIcon />} color="error" onClick={onClearHistory}>
              Clear History
            </Button>
          </Stack>
        </Box>
        <Typography
          variant="caption"
          color="text.secondary"
          display="block"
          sx={{ mb: 1 }}
          data-testid="association-history-caption"
        >
          Model association % is five-factor GM × claim-tier of scored modules, not a laboratory probability
          that LENR occurs. Uncalibrated D17 scalings (Iwamura, Swartz, Hagelstein, non-equilibrium thermo)
          stay inspectable and are excluded from that mean, including older stored runs. Huge enhancement is not contribution probability — values at 1e5
          are the governance ceiling, not a laboratory tunneling measurement. Energy (keV) is
          literature-seed estimates; Power (W) is stored heat and names its source when known. Pipeline scenario watts are not canonical nuclear heat. Units are not converted.
        </Typography>
        <Stack
          direction="row"
          spacing={0.5}
          sx={{ mb: 2, flexWrap: 'wrap', gap: 0.5 }}
          data-testid="history-source-class-chips"
        >
          {['Campaign', 'Baseline', 'Auto', 'User'].map((label) => (
            <Chip
              key={label}
              size="small"
              label={label}
              color={historySourceClass === label ? 'primary' : 'default'}
              variant={historySourceClass === label ? 'filled' : 'outlined'}
              onClick={() => onHistorySourceClass(label)}
              data-testid={`history-source-chip-${label.toLowerCase()}`}
            />
          ))}
          <FormControl size="small" sx={{ minWidth: 180, ml: 1 }}>
            <InputLabel id="history-sort-label">Sort</InputLabel>
            <Select
              labelId="history-sort-label"
              label="Sort"
              value={historySortBy}
              onChange={(event) => onHistorySortBy(event.target.value)}
              data-testid="history-sort-select"
            >
              <MenuItem value="created_at">Date (newest)</MenuItem>
              <MenuItem value="enhancement_factor">Enhancement</MenuItem>
              <MenuItem value="mean_final_score">Model association %</MenuItem>
            </Select>
          </FormControl>
        </Stack>

        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell padding="checkbox">
                  <Checkbox
                    indeterminate={
                      selectedSimulations.length > 0 &&
                      selectedSimulations.length < simulationHistory.length
                    }
                    checked={
                      simulationHistory.length > 0 &&
                      selectedSimulations.length === simulationHistory.length
                    }
                    onChange={(e) => onSelectAll(e.target.checked)}
                  />
                </TableCell>
                <TableCell>Name</TableCell>
                <TableCell>Type</TableCell>
                <TableCell>Source</TableCell>
                <TableCell>Status</TableCell>
                <TableCell>Material</TableCell>
                <TableCell align="right">Temp (K)</TableCell>
                <TableCell align="right">Enhancement</TableCell>
                <TableCell align="right" data-testid="association-percent-header">
                  Model association %
                </TableCell>
                <TableCell>Top theory</TableCell>
                <TableCell>Literature id</TableCell>
                <TableCell data-testid="history-gap-header">≥5σ / closure</TableCell>
                <TableCell align="right">Energy (keV)</TableCell>
                <TableCell align="right">Fusion rate</TableCell>
                <TableCell align="right">Power (W)</TableCell>
                <TableCell>Date</TableCell>
                <TableCell>Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {simulationHistory.map((row) => (
                <TableRow key={row.id} hover selected={selectedSimulations.includes(row.id)}>
                  <TableCell padding="checkbox">
                    <Checkbox
                      checked={selectedSimulations.includes(row.id)}
                      onChange={() => onSelectSimulation(row.id)}
                    />
                  </TableCell>
                  <TableCell>{row.name || 'Unnamed'}</TableCell>
                  <TableCell>{row.type}</TableCell>
                  <TableCell>
                    <ExperimentSourceChip row={row} />
                  </TableCell>
                  <TableCell>
                    <Chip
                      size="small"
                      label={row.status}
                      color={row.status === 'completed' ? 'success' : 'error'}
                    />
                  </TableCell>
                  <TableCell>{row.material}</TableCell>
                  <TableCell align="right">
                    {row.temperature == null ? 'unavailable' : row.temperature.toFixed(1)}
                  </TableCell>
                  <TableCell align="right">
                    {(() => {
                      const shown = formatEnhancement(
                        row.enhancementFactor,
                        row.enhancementSaturated,
                        row.log10EnhancementRaw,
                      );
                      if (shown.capped) {
                        return (
                          <Tooltip title={shown.title}>
                            <Chip
                              size="small"
                              label={shown.label}
                              data-testid="history-enhancement-capped"
                            />
                          </Tooltip>
                        );
                      }
                      return shown.label;
                    })()}
                  </TableCell>
                  <TableCell align="right">{formatAssociation(row.meanFinalScore)}</TableCell>
                  <TableCell>
                    {row.topTheoryId ? String(row.topTheoryId).replace(/_/g, ' ') : '—'}
                  </TableCell>
                  <TableCell>{row.literatureId || '—'}</TableCell>
                  <TableCell>
                    <ExperimentHonestClosureChips
                      experiment={row}
                      testIdPrefix={`history-gap-${row.id}`}
                    />
                  </TableCell>
                  <TableCell align="right" data-testid="history-energy-kev">
                    {formatEnergyKev(row.energyOutput)}
                  </TableCell>
                  <TableCell align="right" data-testid="history-fusion-rate">
                    {row.fusionRateLabel || formatFusionRate(row)}
                  </TableCell>
                  <TableCell align="right">
                    <Box data-testid="history-power-watts">
                      {formatPowerWatts(row.excessHeatWatts)}
                    </Box>
                    {row.excessHeatSource && (
                      <Typography
                        variant="caption"
                        color="text.secondary"
                        display="block"
                        data-testid="history-power-source"
                      >
                        {row.excessHeatKind === 'canonical_nuclear'
                          ? `Canonical nuclear heat (${row.excessHeatStatus || 'status unknown'})`
                          : `Stored heat source: ${row.excessHeatSource}`}
                      </Typography>
                    )}
                    <LiteratureHeatComparison
                      comparison={resolveLiteratureHeatComparison(
                        associationFromHistoryRow(row),
                      )}
                      compact
                      testIdPrefix={`history-literature-heat-${row.id}`}
                    />
                  </TableCell>
                  <TableCell>
                    {row.timestamp ? new Date(row.timestamp).toLocaleDateString() : 'N/A'}
                  </TableCell>
                  <TableCell>
                    <Tooltip title="View Details">
                      <IconButton size="small" onClick={() => onViewDetails(row)}>
                        <ViewIcon fontSize="small" />
                      </IconButton>
                    </Tooltip>
                    {!row.isBaseline && (
                      <Tooltip title="Delete">
                        <IconButton
                          size="small"
                          color="error"
                          onClick={() => onDeleteExperiment(row.id)}
                        >
                          <DeleteIcon fontSize="small" />
                        </IconButton>
                      </Tooltip>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>

        <TablePagination
          rowsPerPageOptions={[5, 10, 25, 50]}
          component="div"
          count={totalExperiments}
          rowsPerPage={rowsPerPage}
          page={page}
          onPageChange={onPageChange}
          onRowsPerPageChange={onRowsPerPageChange}
        />
      </Paper>
    </Stack>
  );
}
