/**
 * Export tab — CSV / JSON download surfaces (API contract unchanged).
 */
import React from 'react';
import {
  Alert,
  AlertTitle,
  Button,
  Grid,
  Paper,
  Typography,
} from '@mui/material';
import { Download as DownloadIcon } from '@mui/icons-material';

export default function AnalyticsExportTab({
  selectedCount = 0,
  onExportCSV,
  onExportJSON,
}) {
  return (
    <>
      <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600, mb: 2 }}>
        Export
      </Typography>
      <Grid container spacing={3}>
        <Grid size={{ xs: 12, md: 6 }}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600 }} gutterBottom>
              Export as CSV
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              Export all simulation data as a comma-separated values file for use in spreadsheet
              applications. Export envelopes keep honest_closure / discovery_grade fields —
              Eligible ≠ OPEN closed.
            </Typography>
            <Button variant="contained" startIcon={<DownloadIcon />} onClick={onExportCSV}>
              Download CSV
            </Button>
          </Paper>
        </Grid>

        <Grid size={{ xs: 12, md: 6 }}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600 }} gutterBottom>
              Export as JSON
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              Export simulation data as JSON with full parameter details.
              {selectedCount > 0 && ` (${selectedCount} selected)`}
            </Typography>
            <Button variant="contained" startIcon={<DownloadIcon />} onClick={onExportJSON}>
              Download JSON
            </Button>
          </Paper>
        </Grid>

        <Grid size={12}>
          <Alert severity="info">
            <AlertTitle>Tip</AlertTitle>
            Select specific simulations from the Evidence tab to export only those results.
            Otherwise, all simulation data will be exported.
          </Alert>
        </Grid>
      </Grid>
    </>
  );
}
