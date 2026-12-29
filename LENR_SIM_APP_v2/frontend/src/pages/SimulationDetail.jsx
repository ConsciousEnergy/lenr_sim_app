import { useState, useEffect, useCallback } from 'react';
import { useParams, useLocation, Link as RouterLink } from 'react-router-dom';
import {
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  Button,
  Box,
  Paper,
  Table,
  TableBody,
  TableContainer,
  TableRow,
  TableCell,
  Alert,
} from '@mui/material';
import RefreshIcon from '@mui/icons-material/Refresh';
import { analyticsApi } from '../services/analyticsApi';
import { formatFusionRate } from '../components/analytics/analyticsFormatters';

const formatDate = (dateString) => {
  if (!dateString) return 'unavailable';
  const date = new Date(dateString);
  return Number.isNaN(date.getTime()) ? 'unavailable' : date.toLocaleString();
};

const missingLabel = (value, suffix = '') => {
  if (value == null || value === '') return 'unavailable';
  return `${value}${suffix}`;
};

const DescriptionTable = ({ title, rows }) => (
  <Box>
    <Typography variant="subtitle1" gutterBottom>{title}</Typography>
    <TableContainer component={Paper} variant="outlined">
      <Table size="small">
        <TableBody>
          {rows.map(({ label, value }) => (
            <TableRow key={label}>
              <TableCell component="th" sx={{ fontWeight: 600, width: '40%', bgcolor: 'action.hover' }}>{label}</TableCell>
              <TableCell>{value}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  </Box>
);

function storedResultsFromExperiment(experiment) {
  const results = experiment?.results || {};
  const typed = results.quantity_results?.quantities?.reaction_rate || {};
  const provenance = results.observables_provenance?.reaction_rate || {};
  return {
    id: experiment.id,
    name: experiment.name || `Stored run ${experiment.id}`,
    description: experiment.description || '',
    status: experiment.status || 'completed',
    createdAt: experiment.created_at,
    material: experiment.material,
    temperature: experiment.temperature_k ?? null,
    pressure: experiment.pressure_bar ?? null,
    fusionRate: experiment.fusion_rate ?? typed.value ?? null,
    fusionRateStatus: typed.status || results.fusion_rate_status || experiment.fusion_rate_status || null,
    fusionRateLog10: typed.log10_value ?? null,
    fusionRateUnit: typed.unit || results.fusion_rate_unit || 'm^-3 s^-1',
    fusionRateModelId: typed.model_id || results.fusion_rate_model_id || provenance.model_id || null,
    executionId: results.quantity_results?.execution_id || results.execution_id || null,
    results,
  };
}

function SimulationDetail() {
  const { simulationId } = useParams();
  const location = useLocation();
  const preview = location.state?.simulationPreview || null;
  const [run, setRun] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [notice, setNotice] = useState('');

  const fetchStoredRun = useCallback(async () => {
    if (!simulationId) return;
    setLoading(true);
    setError(null);
    try {
      const experiment = await analyticsApi.getExperiment(simulationId);
      setRun(storedResultsFromExperiment(experiment));
      setNotice('');
    } catch (err) {
      if (preview?.id === simulationId || preview) {
        setRun(storedResultsFromExperiment({
          ...preview,
          temperature_k: preview.temperature_k ?? preview.temperature ?? null,
          pressure_bar: preview.pressure_bar ?? preview.pressure ?? null,
          fusion_rate: preview.fusion_rate ?? preview.fusionRate ?? null,
          results: preview.results || {},
        }));
        setNotice('Live stored-run details were unavailable. Showing the Analytics history snapshot without filling missing values.');
        setError(null);
      } else {
        setError(`Unable to load stored run ${simulationId}. ${err.message ?? ''}`);
      }
    } finally {
      setLoading(false);
    }
  }, [simulationId, preview]);

  useEffect(() => {
    fetchStoredRun();
  }, [fetchStoredRun]);

  if (loading) {
    return (
      <Box sx={{ textAlign: 'center', p: 3 }}>
        <Typography variant="h5" component="h3">Loading stored run details...</Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ textAlign: 'center', p: 3 }}>
        <Typography variant="h5" component="h3">Error</Typography>
        <Typography color="error">{error}</Typography>
        <Box sx={{ mt: 2 }}>
          <Button variant="contained" startIcon={<RefreshIcon />} onClick={fetchStoredRun}>
            Retry
          </Button>
        </Box>
      </Box>
    );
  }

  if (!run) return null;

  const rateLabel = formatFusionRate({
    fusion_rate: run.fusionRate,
    fusionRate: run.fusionRate,
    fusion_rate_status: run.fusionRateStatus,
    fusionRateStatus: run.fusionRateStatus,
    fusion_rate_log10: run.fusionRateLog10,
    results: run.results,
  });

  return (
    <Box data-testid="stored-run-detail">
      <Card sx={{ mb: 2 }}>
        <CardContent>
          {notice ? (
            <Alert severity="warning" sx={{ mb: 2 }}>{notice}</Alert>
          ) : null}
          <Typography variant="h4" component="h2">{run.name}</Typography>
          <Typography sx={{ mb: 2 }}>{run.description}</Typography>
          <Chip size="small" label={run.status} sx={{ mb: 2 }} />
          <Grid container spacing={2}>
            <Grid size={{ xs: 12, md: 6 }}>
              <DescriptionTable
                title="Stored conditions"
                rows={[
                  { label: 'Material', value: missingLabel(run.material) },
                  { label: 'Temperature', value: missingLabel(run.temperature, ' K') },
                  { label: 'Pressure', value: missingLabel(run.pressure, ' bar') },
                  { label: 'Created', value: formatDate(run.createdAt) },
                ]}
              />
            </Grid>
            <Grid size={{ xs: 12, md: 6 }}>
              <DescriptionTable
                title="Stored fusion rate"
                rows={[
                  { label: 'Fusion rate', value: `${rateLabel} ${run.fusionRate == null && rateLabel === 'unavailable' ? '' : run.fusionRateUnit}`.trim() },
                  { label: 'Rate status', value: missingLabel(run.fusionRateStatus) },
                  { label: 'Model ID', value: missingLabel(run.fusionRateModelId) },
                  { label: 'Execution ID', value: missingLabel(run.executionId) },
                ]}
              />
            </Grid>
          </Grid>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
            Values come from GET /api/analytics/experiments/{'{experiment_id}'}. Missing
            quantities stay missing. This view does not invent a schematic series.
          </Typography>
          <Button component={RouterLink} to="/analytics" sx={{ mt: 2 }}>
            Back to Analytics
          </Button>
        </CardContent>
      </Card>
    </Box>
  );
}

export default SimulationDetail;
