/**
 * Read-only laboratory coverage matrix for /lab-experiments.
 * Thresholds are recommended and provisional. Model output is not a measurement.
 */
import React, { useEffect, useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Chip,
  Paper,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material';
import { apiClient } from '../../api/client';

export const EXPERIMENT_COVERAGE_PATH = '/api/physics/experiment-coverage';

function downloadTemplate(template) {
  const blob = new Blob([JSON.stringify(template, null, 2)], {
    type: 'application/json',
  });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'lab-protocol-freeze-v1.json';
  link.click();
  URL.revokeObjectURL(url);
}

function formatThreshold(rec, unit) {
  const value = rec.threshold_value;
  if (value == null) {
    return `withheld: ${rec.withheld_reason || 'unspecified'}`;
  }
  if (typeof value === 'object' && value.lo != null && value.hi != null) {
    return `${value.lo}–${value.hi}${unit ? ` ${unit}` : ''}`;
  }
  return `${value}${unit ? ` ${unit}` : ''}`;
}

function AssessmentDetail({ row }) {
  const assessment = row.assessment || {};
  const rec = assessment.recommendation || {};
  const modelU = assessment.model_uncertainty || {};
  const measU = assessment.measurement_uncertainty || {};
  const rule = rec.decision_rule || assessment.decision_rule || {};
  return (
    <Box data-testid={`lab-coverage-assessment-${row.id}`} sx={{ mt: 1 }}>
      <Typography variant="caption" display="block">
        Decision rule: {rule.kind || 'unspecified'}
        {rule.boundary_operator ? ` (${rule.boundary_operator})` : ''}
      </Typography>
      <Typography variant="caption" display="block">
        Model uncertainty: {modelU.standard_uncertainty ?? 'none justified'}
        {modelU.scenario_range
          ? `; scenario range ${JSON.stringify(modelU.scenario_range)}`
          : ''}
      </Typography>
      <Typography variant="caption" display="block">
        Measurement uncertainty: {measU.label || measU.instrument_precision || 'missing'}
      </Typography>
      {rec.derived_model_rate_per_s_per_w != null ? (
        <Typography variant="caption" display="block">
          Derived model rate: {rec.derived_model_rate_per_s_per_w} {row.unit}. Not a
          detector threshold.
        </Typography>
      ) : null}
      {(assessment.assumptions || []).length ? (
        <Typography variant="caption" display="block">
          Assumptions: {assessment.assumptions.join('; ')}
        </Typography>
      ) : null}
      {row.missing ? (
        <Typography variant="caption" display="block">
          Missing: {row.missing}
          {row.missing_who ? ` (${row.missing_who})` : ''}
        </Typography>
      ) : null}
    </Box>
  );
}

export default function ExperimentCoverageMatrix() {
  const [payload, setPayload] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    apiClient
      .get(EXPERIMENT_COVERAGE_PATH)
      .then((response) => {
        if (cancelled) return;
        const data = response.data || {};
        if (data.lenr_proved !== false || data.closes_eq_open !== false) {
          setError('Coverage payload failed honesty locks.');
          return;
        }
        setPayload(data);
      })
      .catch(() => {
        if (!cancelled) setError('Coverage matrix unavailable.');
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <Paper elevation={1} sx={{ p: 2, mb: 3 }} data-testid="lab-coverage-matrix">
      <Typography variant="h6" sx={{ fontWeight: 700, mb: 1 }}>
        Experiment coverage matrix
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        Each threshold is recommended and provisional. Researchers confirm or
        adjust it before viewing outcomes. A met lab ask does not close an
        EQ-OPEN row. Model output is not a measurement.
      </Typography>
      <Stack direction="row" spacing={0.5} useFlexGap flexWrap="wrap" sx={{ mb: 1 }}>
        <Chip size="small" label="Recommended, provisional" data-testid="lab-coverage-provisional-chip" />
        <Chip size="small" variant="outlined" label="k = 3 discrepancy screen" />
        <Chip size="small" variant="outlined" label="discovery bar ≥5σ" />
      </Stack>
      {error ? (
        <Alert severity="warning" data-testid="lab-coverage-error">
          {error}
        </Alert>
      ) : null}
      {payload ? (
        <>
          <Typography variant="body2" sx={{ mb: 1 }} data-testid="lab-coverage-complete">
            {payload.completeness?.complete
              ? 'Coverage enumerated for this closeout.'
              : 'Coverage incomplete.'}{' '}
            Rows: {payload.rows?.length ?? 0}.
          </Typography>
          <Button
            size="small"
            variant="outlined"
            sx={{ mb: 1 }}
            data-testid="lab-coverage-download-template"
            onClick={() => downloadTemplate(payload.record_template)}
          >
            Download protocol freeze template
          </Button>
          <Box sx={{ overflowX: 'auto' }}>
            <Table size="small" data-testid="lab-coverage-table">
              <TableHead>
                <TableRow>
                  <TableCell>Row</TableCell>
                  <TableCell>Observable</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell>Threshold and assessment</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {(payload.rows || []).map((row) => {
                  const rec = row.assessment?.recommendation || {};
                  return (
                    <TableRow key={row.id} data-testid={`lab-coverage-row-${row.id}`}>
                      <TableCell>{row.id}</TableCell>
                      <TableCell>{row.observable}</TableCell>
                      <TableCell>{row.status}</TableCell>
                      <TableCell>
                        <Typography variant="caption" display="block">
                          Recommended, provisional
                        </Typography>
                        {formatThreshold(rec, row.unit)}
                        {rec.scenario_sweep ? (
                          <Typography variant="caption" display="block">
                            Scenario sweep: {JSON.stringify(rec.scenario_sweep)}
                          </Typography>
                        ) : null}
                        <AssessmentDetail row={row} />
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </Box>
        </>
      ) : null}
    </Paper>
  );
}
