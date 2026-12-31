/**
 * Data + graph loaders for scientific Analytics page (API contract unchanged).
 */
import { useState, useEffect, useCallback } from 'react';
import { analyticsApi } from '../../services/analyticsApi';
import { normalizeExperimentDiscoveryEnvelopes } from './experimentDiscoveryEnvelopes';
import { formatFusionRate, scoresFromOverlay } from './analyticsFormatters';

export function useAnalyticsPageData() {
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(10);
  const [selectedSimulations, setSelectedSimulations] = useState([]);
  const [simulationHistory, setSimulationHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState(null);
  const [pieData, setPieData] = useState([]);
  const [chartData, setChartData] = useState([]);
  const [temperatureData, setTemperatureData] = useState([]);
  const [totalExperiments, setTotalExperiments] = useState(0);
  const [isOffline, setIsOffline] = useState(false);
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'info' });

  const [graphData, setGraphData] = useState(null);
  const [theoryScores, setTheoryScores] = useState(null);
  const [campaignOverlay, setCampaignOverlay] = useState(null);
  const [graphLoading, setGraphLoading] = useState(false);
  const [graphError, setGraphError] = useState(null);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [selectedProperty, setSelectedProperty] = useState('');
  const [minScoreFilter, setMinScoreFilter] = useState(0);
  const [propertiesTaxonomy, setPropertiesTaxonomy] = useState({});
  const [includeBaseline, setIncludeBaseline] = useState(true);
  const [sourcePieData, setSourcePieData] = useState([]);
  const [scoreMode, setScoreMode] = useState('live');
  const [literatureScoreMode, setLiteratureScoreMode] = useState('five_factor');
  const [historySortBy, setHistorySortBy] = useState('created_at');
  const [historySourceClass, setHistorySourceClass] = useState('');

  const loadData = useCallback(async () => {
    setLoading(true);
    const queryOpts = { includeBaseline };
    try {
      const [statsData, typeDistData, timelineData, experimentsData, tempDistData, sourceDistData] =
        await Promise.all([
          analyticsApi.getStats(queryOpts),
          analyticsApi.getTypeDistribution(queryOpts),
          analyticsApi.getTimeline({ limit: 30, ...queryOpts }),
          analyticsApi.getExperiments({
            limit: rowsPerPage,
            offset: page * rowsPerPage,
            sortBy: historySortBy,
            sortOrder: 'desc',
            sourceClass: historySourceClass || undefined,
            ...queryOpts,
          }),
          analyticsApi.getTemperatureDistribution(10, queryOpts),
          analyticsApi.getSourceDistribution(queryOpts),
        ]);

      setStats({
        totalSimulations: statsData.totalSimulations || 0,
        successRate: statsData.successRate?.toFixed(1) || '0.0',
        completionRate: (statsData.completionRate ?? statsData.successRate)?.toFixed(1) || '0.0',
        scientificPositiveRate: statsData.scientificPositiveRate?.toFixed(1) || '0.0',
        avgEnhancement: statsData.avgEnhancement?.toFixed(2) || '0.00',
        totalEnergy: statsData.totalEnergy?.toFixed(2) || '0.00',
        maxEnhancement: statsData.maxEnhancement?.toFixed(2) || '0.00',
        outcomeCounts: statsData.outcomeCounts || {},
        claimTierCounts: statsData.claimTierCounts || {},
        openQuestionCounts: statsData.openQuestionCounts || {},
        openQuestionCountsCampaign: statsData.openQuestionCountsCampaign || {},
        sourceClassCounts: statsData.sourceClassCounts || {},
      });

      setPieData(typeDistData || []);
      setSourcePieData(sourceDistData || []);
      setChartData(
        (timelineData || []).map((item, i) => ({
          name: item.name || `Sim ${i + 1}`,
          enhancement: item.enhancementFactor || 0,
          energy: item.energyOutput || 0,
          date: item.date,
          isBaseline: item.is_baseline || false,
          source: item.source,
          sourceClass: item.sourceClass,
        })),
      );
      setTemperatureData(tempDistData || []);

      const transformedExperiments = (experimentsData.experiments || []).map((exp) => {
        const envelopes = normalizeExperimentDiscoveryEnvelopes(exp);
        return {
          id: exp.id,
          name: exp.name || 'Unnamed',
          type: exp.type || exp.experiment_type || 'Unknown',
          status: exp.status || 'completed',
          material: exp.material
            ? exp.material.charAt(0).toUpperCase() + exp.material.slice(1)
            : 'Unknown',
          temperature: exp.temperature_k ?? exp.temperature ?? null,
          pressure: exp.pressure_bar ?? exp.pressure ?? null,
          enhancementFactor: exp.enhancement_factor,
          fusionRate: exp.fusion_rate ?? null,
          fusionRateStatus:
            exp.results?.quantity_results?.quantities?.reaction_rate?.status
            || exp.fusion_rate_status
            || (exp.fusion_rate == null ? 'unavailable' : null),
          fusionRateLog10:
            exp.results?.quantity_results?.quantities?.reaction_rate?.log10_value
            ?? null,
          fusionRateLabel: formatFusionRate(exp),
          energyOutput: exp.energy_output_kev,
          excessHeatWatts: exp.excessHeatWatts ?? exp.excess_heat_watts,
          excessHeatSource: exp.excessHeatSource || null,
          excessHeatKind: exp.excessHeatKind || null,
          excessHeatStatus: exp.excessHeatStatus || null,
          enhancementSaturated: Boolean(exp.enhancementSaturated),
          log10EnhancementRaw: exp.log10EnhancementRaw,
          timestamp: exp.created_at,
          isBaseline: exp.is_baseline || false,
          source: exp.source || 'User Simulation',
          sourceClass: exp.sourceClass,
          literatureId: exp.literatureId,
          meanFinalScore: exp.meanFinalScore,
          topTheoryId: exp.topTheoryId,
          parameters: exp.parameters || {},
          discovery_grade_eligible: envelopes.discoveryGradeEligible,
          discovery_grade_gap: envelopes.discoveryGradeGap,
          honest_closure: envelopes.honestClosure,
          lenr_proved: false,
          bayesian_summary: exp.bayesian_summary || exp.results?.bayesian_summary,
          results: exp.results || {},
        };
      });

      setSimulationHistory(transformedExperiments);
      setTotalExperiments(experimentsData.total || transformedExperiments.length);
      setIsOffline(false);
    } catch (error) {
      console.warn('API unavailable, using local fallback:', error);
      setIsOffline(true);
      try {
        const stored = localStorage.getItem('lenr_simulation_history');
        if (stored) {
          const localData = JSON.parse(stored);
          setSimulationHistory(localData);
          setTotalExperiments(localData.length);
          if (localData.length > 0) {
            const localStats =
              typeof analyticsApi.getLocalStats === 'function'
                ? analyticsApi.getLocalStats()
                : null;
            const completed = localData.filter((s) => s.status === 'completed');
            setStats({
              totalSimulations: localStats?.totalSimulations ?? localData.length,
              successRate: Number(
                localStats?.successRate ?? (completed.length / localData.length) * 100,
              ).toFixed(1),
              completionRate: Number(
                localStats?.completionRate ?? (completed.length / localData.length) * 100,
              ).toFixed(1),
              scientificPositiveRate: Number(localStats?.scientificPositiveRate ?? 0).toFixed(1),
              avgEnhancement: localStats
                ? Number(localStats.avgEnhancement || 0).toFixed(2)
                : completed.length > 0
                  ? (
                      completed.reduce((acc, s) => acc + (s.enhancementFactor || 0), 0) /
                      completed.length
                    ).toFixed(2)
                  : '0.00',
              totalEnergy: localStats
                ? Number(localStats.totalEnergy || 0).toFixed(2)
                : completed.reduce((acc, s) => acc + (s.energyOutput || 0), 0).toFixed(2),
              outcomeCounts: localStats?.outcomeCounts || {},
              claimTierCounts: localStats?.claimTierCounts || {},
              openQuestionCounts: localStats?.openQuestionCounts || {},
              openQuestionCountsCampaign: localStats?.openQuestionCountsCampaign || {},
              sourceClassCounts: localStats?.sourceClassCounts || {},
            });
            const typeCounts = {};
            localData.forEach((exp) => {
              const type = exp.type || 'Unknown';
              typeCounts[type] = (typeCounts[type] || 0) + 1;
            });
            setPieData(Object.entries(typeCounts).map(([name, value]) => ({ name, value })));
            setChartData(
              localData
                .slice(0, 20)
                .reverse()
                .map((s, i) => ({
                  name: `Sim ${i + 1}`,
                  enhancement: s.enhancementFactor || 0,
                  energy: s.energyOutput || 0,
                })),
            );
          }
        }
      } catch (localError) {
        console.error('Local storage error:', localError);
      }
    } finally {
      setLoading(false);
    }
  }, [page, rowsPerPage, includeBaseline, historySortBy, historySourceClass]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const loadTheoryGraph = useCallback(async () => {
    setGraphLoading(true);
    setGraphError(null);
    try {
      const [graph, propsResult, historyResult] = await Promise.all([
        analyticsApi.getTheoryGraph(),
        analyticsApi.getTheoryProperties(),
        analyticsApi.getTheoryRunHistory().catch(() => null),
      ]);
      setGraphData(graph);
      setPropertiesTaxonomy(propsResult?.properties || {});
      setCampaignOverlay(historyResult);
      if (historyResult?.n_runs > 0) {
        setScoreMode('persisted_mean');
        setTheoryScores(scoresFromOverlay(historyResult));
      } else {
        const scoresResult = await analyticsApi.computeTheoryScores();
        setScoreMode('live');
        setTheoryScores(scoresResult?.scores || null);
      }
    } catch (err) {
      console.error('Failed to load theory graph:', err);
      setGraphError('Failed to load theory network. Is the backend running?');
    } finally {
      setGraphLoading(false);
    }
  }, []);

  const handleRunScores = useCallback(
    async (conditions) => {
      setGraphLoading(true);
      try {
        const result = await analyticsApi.computeTheoryScores({
          ...(conditions || {}),
          score_mode: literatureScoreMode,
        });
        setScoreMode('live');
        setTheoryScores(result?.scores || null);
      } catch (err) {
        console.error('Failed to compute scores:', err);
      } finally {
        setGraphLoading(false);
      }
    },
    [literatureScoreMode],
  );

  const handleExportCSV = async () => {
    try {
      const blob = await analyticsApi.exportCSV();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `lenr_experiments_${new Date().toISOString().split('T')[0]}.csv`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      setSnackbar({ open: true, message: 'CSV exported successfully', severity: 'success' });
    } catch (error) {
      console.error('CSV export error:', error);
      const headers = [
        'id',
        'name',
        'type',
        'status',
        'material',
        'temperature_k',
        'pressure_bar',
        'enhancement_factor',
        'energy_output_kev',
        'fusion_rate',
        'fusion_rate_status',
        'fusion_rate_unit',
        'fusion_rate_model_id',
        'execution_id',
        'timestamp',
      ];
      const cell = (value) => (value == null || value === '' ? '' : String(value));
      const rows = simulationHistory.map((s) => {
        const typed = s.results?.quantity_results?.quantities?.reaction_rate || {};
        const fusionValue = typed.value !== undefined ? typed.value : s.fusionRate;
        return [
          s.id,
          s.name || '',
          s.type,
          s.status,
          s.material,
          cell(s.temperature),
          cell(s.pressure),
          cell(s.enhancementFactor),
          cell(s.energyOutput),
          cell(fusionValue),
          typed.status || s.fusionRateStatus || '',
          typed.unit || '',
          typed.model_id || '',
          s.results?.quantity_results?.execution_id || '',
          s.timestamp || '',
        ];
      });
      const csvContent = [headers.join(','), ...rows.map((r) => r.join(','))].join('\n');
      const blob = new Blob([csvContent], { type: 'text/csv' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `lenr_simulations_${new Date().toISOString().split('T')[0]}.csv`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      setSnackbar({ open: true, message: 'CSV exported (local data)', severity: 'info' });
    }
  };

  const handleExportJSON = async () => {
    try {
      const data = await analyticsApi.exportJSON();
      const dataToExport =
        selectedSimulations.length > 0
          ? data.filter((s) => selectedSimulations.includes(s.id))
          : data;
      const blob = new Blob([JSON.stringify(dataToExport, null, 2)], {
        type: 'application/json',
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `lenr_experiments_${new Date().toISOString().split('T')[0]}.json`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      setSnackbar({ open: true, message: 'JSON exported successfully', severity: 'success' });
    } catch (error) {
      console.error('JSON export error:', error);
      const dataToExport =
        selectedSimulations.length > 0
          ? simulationHistory.filter((s) => selectedSimulations.includes(s.id))
          : simulationHistory;
      const blob = new Blob([JSON.stringify(dataToExport, null, 2)], {
        type: 'application/json',
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `lenr_simulations_${new Date().toISOString().split('T')[0]}.json`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      setSnackbar({ open: true, message: 'JSON exported (local data)', severity: 'info' });
    }
  };

  return {
    page,
    setPage,
    rowsPerPage,
    setRowsPerPage,
    selectedSimulations,
    setSelectedSimulations,
    simulationHistory,
    setSimulationHistory,
    loading,
    stats,
    pieData,
    chartData,
    temperatureData,
    totalExperiments,
    isOffline,
    snackbar,
    setSnackbar,
    graphData,
    theoryScores,
    setTheoryScores,
    campaignOverlay,
    graphLoading,
    graphError,
    selectedCategory,
    setSelectedCategory,
    selectedProperty,
    setSelectedProperty,
    minScoreFilter,
    setMinScoreFilter,
    propertiesTaxonomy,
    includeBaseline,
    setIncludeBaseline,
    sourcePieData,
    scoreMode,
    setScoreMode,
    literatureScoreMode,
    setLiteratureScoreMode,
    historySortBy,
    setHistorySortBy,
    historySourceClass,
    setHistorySourceClass,
    loadData,
    loadTheoryGraph,
    handleRunScores,
    handleExportCSV,
    handleExportJSON,
  };
}
