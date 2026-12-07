/**
 * Scientific Analytics page (≠ PostHog product analytics in src/analytics/*).
 * Theme A IA: Overview / Evidence / Ranking / Compare / Export.
 * Route-local panels live under components/analytics/.
 */
import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Container,
  LinearProgress,
  Paper,
  Snackbar,
  Alert,
  Tabs,
  Tab,
  Typography,
} from '@mui/material';
import { Hub as HubIcon } from '@mui/icons-material';
import { analyticsApi } from '../services/analyticsApi';
import { scoresFromOverlay } from '../components/analytics/analyticsFormatters';
import { useAnalyticsPageData } from '../components/analytics/useAnalyticsPageData';
import AnalyticsTabPanel from '../components/analytics/AnalyticsTabPanel';
import AnalyticsPageHeader from '../components/analytics/AnalyticsPageHeader';
import AnalyticsOverviewTab from '../components/analytics/AnalyticsOverviewTab';
import AnalyticsEvidenceTab from '../components/analytics/AnalyticsEvidenceTab';
import AnalyticsRankingTab from '../components/analytics/AnalyticsRankingTab';
import AnalyticsCompareTab from '../components/analytics/AnalyticsCompareTab';
import AnalyticsExportTab from '../components/analytics/AnalyticsExportTab';

/** Tab indices — Ranking loads graph on select. */
const TAB = {
  OVERVIEW: 0,
  EVIDENCE: 1,
  RANKING: 2,
  COMPARE: 3,
  EXPORT: 4,
};

const AnalyticsPage = () => {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState(TAB.OVERVIEW);
  const data = useAnalyticsPageData();

  useEffect(() => {
    if (activeTab === TAB.RANKING) {
      data.loadTheoryGraph();
    }
  }, [activeTab, data.loadTheoryGraph]);

  const handleViewDetails = useCallback(
    (experiment) => {
      if (!experiment?.id) {
        data.setSnackbar({
          open: true,
          message: 'Missing simulation id for details view',
          severity: 'warning',
        });
        return;
      }
      navigate(`/simulation/${experiment.id}`, {
        state: { simulationPreview: experiment },
      });
    },
    [navigate, data],
  );

  if (data.loading && !data.stats) {
    return (
      <Container maxWidth="xl" sx={{ py: 4 }}>
        <LinearProgress />
        <Typography sx={{ mt: 2, textAlign: 'center' }}>Loading analytics...</Typography>
      </Container>
    );
  }

  return (
    <Container maxWidth="xl" sx={{ py: 4 }}>
      <AnalyticsPageHeader
        isOffline={data.isOffline}
        includeBaseline={data.includeBaseline}
        onIncludeBaseline={(checked) => {
          data.setIncludeBaseline(checked);
          data.setPage(0);
        }}
        simulationHistoryLength={data.simulationHistory.length}
        stats={data.stats}
      />

      <Paper sx={{ mb: 3 }}>
        <Tabs
          value={activeTab}
          onChange={(e, v) => setActiveTab(v)}
          variant="scrollable"
          scrollButtons="auto"
        >
          <Tab id="analytics-tab-0" label="Overview" />
          <Tab id="analytics-tab-1" label="Evidence" />
          <Tab id="analytics-tab-2" icon={<HubIcon />} iconPosition="start" label="Ranking" />
          <Tab id="analytics-tab-3" label="Compare" />
          <Tab id="analytics-tab-4" label="Export" />
        </Tabs>
      </Paper>

      <AnalyticsTabPanel value={activeTab} index={TAB.OVERVIEW}>
        <AnalyticsOverviewTab
          chartData={data.chartData}
          pieData={data.pieData}
          sourcePieData={data.sourcePieData}
          temperatureData={data.temperatureData}
        />
      </AnalyticsTabPanel>

      <AnalyticsTabPanel value={activeTab} index={TAB.EVIDENCE}>
        <AnalyticsEvidenceTab
          simulationHistory={data.simulationHistory}
          selectedSimulations={data.selectedSimulations}
          onSelectSimulation={(id) =>
            data.setSelectedSimulations((prev) =>
              prev.includes(id) ? prev.filter((s) => s !== id) : [...prev, id],
            )
          }
          onSelectAll={(checked) => {
            if (checked) {
              data.setSelectedSimulations(data.simulationHistory.map((s) => s.id));
            } else {
              data.setSelectedSimulations([]);
            }
          }}
          onRefresh={() => {
            data.loadData();
            data.setSnackbar({ open: true, message: 'Data refreshed', severity: 'info' });
          }}
          onClearHistory={() => {
            if (window.confirm('Are you sure you want to clear all simulation history?')) {
              try {
                localStorage.removeItem('lenr_simulation_history');
                data.setSimulationHistory([]);
                data.setSelectedSimulations([]);
              } catch (error) {
                console.error('Failed to clear simulation history:', error);
                alert('Failed to clear history. Please try again.');
              }
            }
          }}
          onDeleteExperiment={async (experimentId) => {
            if (!window.confirm('Delete this experiment?')) return;
            try {
              await analyticsApi.deleteExperiment(experimentId);
              data.setSimulationHistory((prev) => prev.filter((s) => s.id !== experimentId));
              data.setSelectedSimulations((prev) => prev.filter((id) => id !== experimentId));
              data.setSnackbar({ open: true, message: 'Experiment deleted', severity: 'success' });
            } catch (error) {
              console.error('Delete error:', error);
              data.setSnackbar({
                open: true,
                message: 'Failed to delete experiment',
                severity: 'error',
              });
            }
          }}
          onViewDetails={handleViewDetails}
          historySourceClass={data.historySourceClass}
          onHistorySourceClass={(label) => {
            data.setPage(0);
            data.setHistorySourceClass((current) => (current === label ? '' : label));
          }}
          historySortBy={data.historySortBy}
          onHistorySortBy={(value) => {
            data.setPage(0);
            data.setHistorySortBy(value);
          }}
          page={data.page}
          rowsPerPage={data.rowsPerPage}
          totalExperiments={data.totalExperiments}
          onPageChange={(e, newPage) => data.setPage(newPage)}
          onRowsPerPageChange={(event) => {
            data.setRowsPerPage(parseInt(event.target.value, 10));
            data.setPage(0);
          }}
        />
      </AnalyticsTabPanel>

      <AnalyticsTabPanel value={activeTab} index={TAB.RANKING}>
        <AnalyticsRankingTab
          campaignOverlay={data.campaignOverlay}
          graphData={data.graphData}
          theoryScores={data.theoryScores}
          graphLoading={data.graphLoading}
          graphError={data.graphError}
          selectedCategory={data.selectedCategory}
          onSelectedCategory={data.setSelectedCategory}
          selectedProperty={data.selectedProperty}
          onSelectedProperty={data.setSelectedProperty}
          propertiesTaxonomy={data.propertiesTaxonomy}
          minScoreFilter={data.minScoreFilter}
          onMinScoreFilter={data.setMinScoreFilter}
          scoreMode={data.scoreMode}
          onScoreMode={data.setScoreMode}
          literatureScoreMode={data.literatureScoreMode}
          onLiteratureScoreMode={data.setLiteratureScoreMode}
          onRunScores={data.handleRunScores}
          onUsePersistedScores={() => {
            if (data.campaignOverlay?.n_runs > 0) {
              data.setScoreMode('persisted_mean');
              data.setTheoryScores(scoresFromOverlay(data.campaignOverlay));
            }
          }}
          onNodeClick={(node) => {
            data.setSnackbar({
              open: true,
              message: `Selected: ${node.theory_name} — ${node.researcher} (${node.year})`,
              severity: 'info',
            });
          }}
        />
      </AnalyticsTabPanel>

      <AnalyticsTabPanel value={activeTab} index={TAB.COMPARE}>
        <AnalyticsCompareTab
          selectedSimulations={data.selectedSimulations}
          simulationHistory={data.simulationHistory}
        />
      </AnalyticsTabPanel>

      <AnalyticsTabPanel value={activeTab} index={TAB.EXPORT}>
        <AnalyticsExportTab
          selectedCount={data.selectedSimulations.length}
          onExportCSV={data.handleExportCSV}
          onExportJSON={data.handleExportJSON}
        />
      </AnalyticsTabPanel>

      <Snackbar
        open={data.snackbar.open}
        autoHideDuration={4000}
        onClose={() => data.setSnackbar({ ...data.snackbar, open: false })}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
      >
        <Alert
          onClose={() => data.setSnackbar({ ...data.snackbar, open: false })}
          severity={data.snackbar.severity}
          sx={{ width: '100%' }}
        >
          {data.snackbar.message}
        </Alert>
      </Snackbar>
    </Container>
  );
};

export default AnalyticsPage;
