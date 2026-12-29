/**
 * UnifiedTheoryPage.jsx
 * 
 * Main simulation page for the Unified LENR Theory framework.
 * Implements the bubble-lattice interaction visualization showing
 * electrodynamic ionic double-layer collapse onto lattice materials.
 */

import React, { useState, useCallback, useEffect, useRef, Suspense, lazy } from 'react';
import {
  Box,
  Container,
  Paper,
  Typography,
  Button,
  Tabs,
  Tab,
  Tooltip,
  Alert,
  Snackbar,
  CircularProgress,
  Chip,
  Stack,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import PlayArrowIcon from '@mui/icons-material/PlayArrow';
import ScienceIcon from '@mui/icons-material/Science';
import BoltIcon from '@mui/icons-material/Bolt';
import ThermostatIcon from '@mui/icons-material/Thermostat';
import BubbleChartIcon from '@mui/icons-material/BubbleChart';
import MenuBookIcon from '@mui/icons-material/MenuBook';
import SaveIcon from '@mui/icons-material/Save';
import HelpOutlineIcon from '@mui/icons-material/HelpOutline';
import IconButton from '@mui/material/IconButton';
import { Link as RouterLink, useLocation, useSearchParams } from 'react-router-dom';
import { analyticsApi } from '../services/analyticsApi';
import useRuntimeManifest from '../hooks/useRuntimeManifest';
import TheoryDocumentationPanel from '../components/physics/TheoryDocumentationPanel';
import EnhancementTimelinePanel from '../components/unified-theory/EnhancementTimelinePanel';
import ProtonPhasesPanel from '../components/unified-theory/ProtonPhasesPanel';
import ResultsPanel from '../components/unified-theory/ResultsPanel';
import OpenQuestionsLandingPanel from '../components/physics/OpenQuestionsLandingPanel';
import {
  isOpenQuestionsLanding,
  scrollMainToOpenQuestions,
} from '../utils/openQuestionsLanding';
import DetailLevelToggle from '../components/unified-theory/DetailLevelToggle';
import FirstResultCard from '../components/unified-theory/FirstResultCard';
import { requestRpKmComparison } from '../utils/requestRpKmComparison';
import {
  canRequestRpKmComparison,
  hasRpKmComparison,
  withDynamicsComparison,
} from '../utils/rpKmComparison';
import UnifiedCaseDetails from '../components/unified-theory/UnifiedCaseDetails';
import EnhancementIndicator from '../components/unified-theory/EnhancementIndicator';
import { normalizeDetailLevel } from '../utils/review03ProgressiveDisclosure';
import TheoryTestbedPanel from '../components/unified-theory/TheoryTestbedPanel';
import { usePhysics } from '../contexts/PhysicsContext';
import { resolveApiUrl } from '../config/api';
import GovernanceGlossaryDrawer from '../components/physics/GovernanceGlossaryDrawer';
import { deriveSimulationHeadlineState } from '../utils/simulationDerivedState';
import { resolveElectrolyteSpecies } from '../utils/theoryConditions';
import { suppliedNumber } from '../utils/suppliedNumber';
import {
  buildBubbleLatticePayload,
  driveCyclesError,
  framesToStreamPreview,
  withDriveCycles,
} from '../utils/bubbleLatticePayload';
import {
  formatElectrolyteSupportChip,
  formatUncertaintyBandLabel,
  hasComputedUncertainty,
} from '../utils/review03BadgeLabels';
import { useBubbleLatticeStream, STREAM_STATUS } from '../hooks/useBubbleLatticeStream';
import { track } from '../analytics/events';
import { useMaintenanceHideRun } from '../analytics/flags';
import {
  classifyTransportError,
  schematicFallbackMessage,
} from '../utils/apiUserFacingError';
import { attachTestbedScoresToResults } from '../utils/theoryTestbedScores';
import { apiClient } from '../api/client';
import ExportHonestyModal from '../components/ExportHonestyModal';
import { downloadBlob } from '../utils/downloadBlob';
import { buildTimelineCsv } from '../utils/timelineCsvExport';
import { buildTrajectoryCsv } from '../utils/metricReplay';
import { TRAJECTORY_CSV_SUCCESS } from '../utils/pressureReportingLabels';
import {
  BENCHMARK_PACK_DOWNLOAD_PATH,
  BENCHMARK_PACK_ID,
  UNIFIED_EXPORT_ENDPOINT,
  buildUnifiedExportPayload,
  previewUnifiedExport,
} from '../utils/unifiedExportPayload';
import { restoreCommittedRunFromArtifact } from '../utils/runArtifact';
import SavedBubbleRunBar from '../components/unified-theory/SavedBubbleRunBar';
import UnifiedExportPreview from '../components/unified-theory/UnifiedExportPreview';
import {
  probeApiHealthOk,
  shouldPreferEngineBootstrap,
} from '../utils/preferEngineBootstrap';
import UnifiedWayfinding from '../components/research/UnifiedWayfinding';
import { PhysicalClockProvider } from '../contexts/PhysicalClockContext';
import RunIdentityBanner from '../components/unified-theory/RunIdentityBanner';
import {
  analyticsDurationSeconds,
  buildCommittedRunSnapshot,
  buildDraftFingerprint,
  buildSaveThisRunArtifact,
  buildShareableRunUrl,
  createRunId,
  formatLastRunFrequencyKhz,
  inputsChangedSinceCommit,
  restoreDraftFromSearchParams,
} from '../utils/runIdentity';
import PreviewProvenanceBanner from '../components/unified-theory/PreviewProvenanceBanner';
import UnifiedExportMenu from '../components/unified-theory/UnifiedExportMenu';
import { captureActiveVisualizationPng } from '../utils/activeVisualizationCapture';
import {
  canCommitScientificRecord,
  isPreviewRoute,
  routeModeFromSimulation,
  sanitizeFallbackCollapseResults,
  scientificCommittedRun,
} from '../utils/previewBoundaries';
import { formatRouteModeLabel } from '../utils/routeModeDisplay';

const VisualizationPanel = lazy(() => import('../components/unified-theory/VisualizationPanel'));

const BUBBLE_LATTICE_ENDPOINT = '/api/unified/bubble-lattice';
const _UNIFIED_SIMULATE_ENDPOINT = '/api/unified/simulate';

// System presets
const SYSTEM_PRESETS = {
  pd_d: {
    name: 'Palladium-Deuterium',
    description: 'Classic LENR system (Fleischmann-Pons)',
    hostMaterial: 'palladium',
    reactant: 'deuterium',
    temperature: 300,
    loadingRatio: 0.9,
    initialBubbleRadius: 10.0,
    drivingPressure: 1.5,
    frequency: 20,
    defectDensity: 1e16,
    surfaceRoughness: 5e-9,
    grainSize: 50e-9,
    numCycles: 2,
    electrolyteFamily: 'li',
    electrolyteSpecies: 'lioh',
    electrolyteMolarityMolL: 0.3,
  },
  ni_h: {
    name: 'Nickel-Hydrogen',
    description: 'Nickel-Hydrogen LENR system (studied by many researchers including Piantelli, Celani, and others)',
    hostMaterial: 'nickel',
    reactant: 'hydrogen',
    temperature: 500,
    loadingRatio: 0.85,
    initialBubbleRadius: 8.3,
    drivingPressure: 2.0,
    frequency: 25,
    defectDensity: 1e16,
    surfaceRoughness: 5e-9,
    grainSize: 50e-9,
    numCycles: 2,
    electrolyteFamily: 'k',
    electrolyteSpecies: 'koh',
    electrolyteMolarityMolL: 0.35,
  },
  ti_d: {
    name: 'Titanium-Deuterium',
    description: 'Alternative host material',
    hostMaterial: 'titanium',
    reactant: 'deuterium',
    temperature: 350,
    loadingRatio: 0.8,
    initialBubbleRadius: 11.7,
    drivingPressure: 1.2,
    frequency: 15,
    defectDensity: 1e16,
    surfaceRoughness: 5e-9,
    grainSize: 50e-9,
    numCycles: 2,
    electrolyteFamily: 'na',
    electrolyteSpecies: 'naoh',
    electrolyteMolarityMolL: 0.25,
  },
  pd_h: {
    name: 'Palladium-Hydrogen',
    description: 'Piantelli early work, Arata-lighter isotope testing',
    hostMaterial: 'palladium',
    reactant: 'hydrogen',
    temperature: 350,
    loadingRatio: 0.85,
    initialBubbleRadius: 10.0,
    drivingPressure: 1.5,
    frequency: 20,
    defectDensity: 1e16,
    surfaceRoughness: 5e-9,
    grainSize: 50e-9,
    numCycles: 2,
    electrolyteFamily: 'li',
    electrolyteSpecies: 'lioh',
    electrolyteMolarityMolL: 0.3,
  },
  ni_d: {
    name: 'Nickel-Deuterium',
    description: 'Hybrid approach',
    hostMaterial: 'nickel',
    reactant: 'deuterium',
    temperature: 500,
    loadingRatio: 0.9,
    initialBubbleRadius: 8.3,
    drivingPressure: 2.0,
    frequency: 25,
    defectDensity: 1e16,
    surfaceRoughness: 5e-9,
    grainSize: 50e-9,
    numCycles: 2,
    electrolyteFamily: 'k',
    electrolyteSpecies: 'k2co3',
    electrolyteMolarityMolL: 0.3,
  },
  li_h: {
    name: 'Lithium-Hydrogen',
    description: 'Li-H systems (Holmlid H(0)/D(0) is a separate theory module; not Kim BEC)',
    hostMaterial: 'lithium',
    reactant: 'hydrogen',
    temperature: 600,
    loadingRatio: 0.8,
    initialBubbleRadius: 8.3,
    drivingPressure: 2.0,
    frequency: 25,
    defectDensity: 1e16,
    surfaceRoughness: 5e-9,
    grainSize: 50e-9,
    numCycles: 2,
    electrolyteFamily: 'li',
    electrolyteSpecies: 'li2co3',
    electrolyteMolarityMolL: 0.4,
  },
  graphite_h: {
    name: 'Graphite-Hydrogen',
    description: 'Carbon-host analog for high-T desorption / radiant calorimetry. Cross-regime model output only — not EMP LENR. Sobol UQ is enabled so rate bands can be inspected.',
    hostMaterial: 'graphite',
    reactant: 'hydrogen',
    temperature: 1100,
    loadingRatio: 0.4,
    initialBubbleRadius: 10.0,
    drivingPressure: 1.5,
    frequency: 20,
    defectDensity: 1e16,
    surfaceRoughness: 5e-9,
    grainSize: 50e-9,
    numCycles: 2,
    electrolyteFamily: 'other',
    electrolyteSpecies: 'other',
    electrolyteMolarityMolL: 0.3,
    radiantCalorimetry: true,
    h2AbsorbPressurePa: 250,
  },
  sic_h: {
    name: 'Silicon Carbide-Hydrogen',
    description: 'Silicate-class wide-gap host analog. Cross-regime screening prior; model output only. Sobol UQ is enabled so rate bands can be inspected.',
    hostMaterial: 'silicon_carbide',
    reactant: 'hydrogen',
    temperature: 500,
    loadingRatio: 0.3,
    initialBubbleRadius: 10.0,
    drivingPressure: 1.5,
    frequency: 20,
    defectDensity: 1e16,
    surfaceRoughness: 5e-9,
    grainSize: 50e-9,
    numCycles: 2,
    electrolyteFamily: 'other',
    electrolyteSpecies: 'other',
    electrolyteMolarityMolL: 0.3,
  },
  zr_d: {
    name: 'Zirconium-Deuterium (ion track)',
    description: 'Czerski accelerator ZrD2 host analog. Beam-gated thermal-spike theory; not an electrolytic LENR proof. Sobol UQ is enabled so rate bands can be inspected.',
    hostMaterial: 'zirconium',
    reactant: 'deuterium',
    temperature: 300,
    loadingRatio: 0.9,
    initialBubbleRadius: 8.3,
    drivingPressure: 1.5,
    frequency: 20,
    defectDensity: 1e16,
    surfaceRoughness: 5e-9,
    grainSize: 50e-9,
    numCycles: 2,
    electrolyteFamily: 'other',
    electrolyteSpecies: 'other',
    electrolyteMolarityMolL: 0.3,
    beamEnergyKev: 2.0,
    molecularBeamSpecies: 'D1',
  },
  zro2_pd: {
    name: 'ZrO2-Pd',
    description: 'Swartz nanostructured palladium in ZrO2 matrix',
    hostMaterial: 'palladium',
    reactant: 'deuterium',
    temperature: 300,
    loadingRatio: 0.9,
    initialBubbleRadius: 6.7,
    drivingPressure: 1.8,
    frequency: 30,
    defectDensity: 1e17,
    surfaceRoughness: 8e-9,
    grainSize: 20e-9,
    numCycles: 2,
    electrolyteFamily: 'li',
    electrolyteSpecies: 'lioh',
    electrolyteMolarityMolL: 0.3,
  },
  custom: {
    name: 'Custom Configuration',
    description: 'User-defined host/reactant-unlocks all parameter sliders for free-form experimentation',
    hostMaterial: 'palladium',
    reactant: 'deuterium',
    temperature: 400,
    loadingRatio: 0.9,
    initialBubbleRadius: 10.0,
    drivingPressure: 1.5,
    frequency: 20,
    defectDensity: 1e16,
    surfaceRoughness: 5e-9,
    grainSize: 50e-9,
    numCycles: 2,
    electrolyteFamily: 'li',
    electrolyteSpecies: 'lioh',
    electrolyteMolarityMolL: 0.3,
  }
};

/** Carbon / silicate / ion-track analogs auto-enable Sobol UQ at campaign sample count. */
const ANALOG_UQ_SYSTEMS = ['graphite_h', 'sic_h', 'zr_d'];
const ANALOG_UQ_SAMPLES = 64;

function applyAnalogHostUncertainty(systemKey, setIncludeUncertainty, setUncertaintySamples) {
  if (ANALOG_UQ_SYSTEMS.includes(systemKey)) {
    setIncludeUncertainty(true);
    setUncertaintySamples(ANALOG_UQ_SAMPLES);
  }
}

// Tab param to index mapping (tab order: 0=3D Viz, 1=Timeline, 2=Proton Phases, 3=Results, 4=Theory Testbed, 5=Theory)
const TAB_PARAM_MAP = {
  tunneling: 4,
  screening: 4,
  casimir: 4,
  fusion: 4,
  reactions: 4,
  'bubble-dynamics': 0,
  visualization: 0,
  visual: 0,
  timeline: 1,
  phases: 2,
  results: 3,
  'open-questions': 3,
  'open-q': 3,
  testbed: 4,
  models: 4,
  theory: 5,
};

// Reporting ceiling for single-bubble collapse temperature, mirroring
// backend app/physics/bubble_collapse.REGIME_MAX_TEMPERATURE["single_bubble"]
// (2e6 K, peak ion temperature from Moss et al., doi:10.1121/1.416948).
// Used only by the offline fallback below; a real response carries its own
// ceiling under collapse_results.limits, which resolveTemperatureLimit prefers.
const REGIME_MAX_TEMPERATURE_K = 2.0e6;

const CONTRADICTION_REASON_LABELS = {
  threshold_boundary: 'Threshold boundary mismatch between enhancement cap and proton phase assignment.',
  missing_phase_data: 'Phase model did not provide a NUCLEAR share for this run.',
  inconsistent_mode: 'Input consistency or mode assumptions are incompatible with this prediction.',
  none: 'No contradiction detected.',
};

function UnifiedTheoryPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const location = useLocation();
  const openQuestionsLanding = isOpenQuestionsLanding(
    searchParams.get('tab') || searchParams.get('focus'),
  );
  const { setSimulationResult, theoryResult, setTheoryResult } = usePhysics();
  const { backendGitSha } = useRuntimeManifest();
  // State management
  const [selectedSystem, setSelectedSystem] = useState('pd_d');
  const [parameters, setParameters] = useState(SYSTEM_PRESETS.pd_d);
  const [simulationData, setSimulationData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [activeTab, setActiveTab] = useState(0);
  const [detailLevel, setDetailLevel] = useState(() => normalizeDetailLevel(searchParams.get('detail')));
  // Reaction-rate engine / UQ controls (v0.3.6-beta). Defaults mirror the
  // backend: conservative two_body mode, no UQ. uncertaintySamples is capped to
  // keep the additive request within deployment timeout budgets.
  const [rateMode, setRateMode] = useState('two_body');
  const [eventBasis, setEventBasis] = useState({
    volumeM3: '',
    dutyFraction: '',
    duration: '',
  });
  const [includeUncertainty, setIncludeUncertainty] = useState(false);
  const [uncertaintySamples, setUncertaintySamples] = useState(256);
  const [randomSeed, setRandomSeed] = useState('');
  const [glossaryOpen, setGlossaryOpen] = useState(false);
  const physicalClockSelectionRef = useRef({
    anchor: 'fitted_minimum',
    sampleIndex: 0,
  });
  const [committedRun, setCommittedRun] = useState(null);
  const [caseDetailsOpen, setCaseDetailsOpen] = useState(false);
  const [isComparingDynamics, setIsComparingDynamics] = useState(false);
  const [dynamicsComparisonError, setDynamicsComparisonError] = useState('');

  const currentDraftFingerprint = React.useMemo(
    () => buildDraftFingerprint({
      uiParameters: parameters,
      selectedSystem,
      rateMode,
      includeUncertainty,
      uncertaintySamples,
      randomSeed,
      eventBasis,
    }),
    [
      parameters,
      selectedSystem,
      rateMode,
      includeUncertainty,
      uncertaintySamples,
      randomSeed,
      eventBasis,
    ],
  );

  const inputsChanged = inputsChangedSinceCommit(currentDraftFingerprint, committedRun);
  const resultsParameters = committedRun?.ui_parameters ?? parameters;
  const exportCommittedRun = scientificCommittedRun(committedRun);
  const displayRouteMode = routeModeFromSimulation(simulationData);
  const showScientificRecordNote = isPreviewRoute(displayRouteMode) && exportCommittedRun != null;

  const commitIntegratedRun = useCallback(({
    simulationData: response,
    requestPayload,
    routeMode,
  }) => {
    if (!canCommitScientificRecord(routeMode)) {
      return null;
    }
    const runId = createRunId();
    const snapshot = buildCommittedRunSnapshot({
      runId,
      committedAt: new Date().toISOString(),
      requestPayload,
      uiParameters: { ...parameters },
      selectedSystem,
      rateMode,
      includeUncertainty,
      uncertaintySamples,
      randomSeed,
      eventBasis: { ...eventBasis },
      simulationData: response,
      physicalClockSelection: { ...physicalClockSelectionRef.current },
      routeMode,
      backendGitSha,
    });
    setCommittedRun(snapshot);
    return snapshot;
  }, [
    parameters,
    selectedSystem,
    rateMode,
    includeUncertainty,
    uncertaintySamples,
    randomSeed,
    eventBasis,
    backendGitSha,
  ]);

  // Sync active tab and supported URL parameters on mount / share reopen.
  useEffect(() => {
    const tabParam = searchParams.get('tab') || searchParams.get('focus');
    if (tabParam) {
      const idx = TAB_PARAM_MAP[tabParam.toLowerCase()];
      if (typeof idx === 'number' && idx >= 0 && idx <= 5) {
        setActiveTab(idx);
      }
    }
    const systemParam = searchParams.get('system');
    const shareKeys = ['temp', 'loading', 'pressure', 'freq', 'radius', 'cycles', 'rate'];
    const hasShareOverrides = shareKeys.some((key) => searchParams.has(key));
    const basePreset = systemParam && SYSTEM_PRESETS[systemParam]
      ? SYSTEM_PRESETS[systemParam]
      : parameters;
    const restored = restoreDraftFromSearchParams(searchParams, basePreset);

    if (restored.selectedSystem && SYSTEM_PRESETS[restored.selectedSystem]) {
      setSelectedSystem(restored.selectedSystem);
      applyAnalogHostUncertainty(
        restored.selectedSystem,
        setIncludeUncertainty,
        setUncertaintySamples,
      );
      if (restored.selectedSystem === 'custom') setCaseDetailsOpen(true);
    } else if (systemParam && SYSTEM_PRESETS[systemParam]) {
      setSelectedSystem(systemParam);
      applyAnalogHostUncertainty(systemParam, setIncludeUncertainty, setUncertaintySamples);
      if (systemParam === 'custom') setCaseDetailsOpen(true);
    }

    if (hasShareOverrides) {
      setParameters(restored.parameters);
      if (restored.rateMode) {
        setRateMode(restored.rateMode);
      }
    } else if (
      systemParam
      && SYSTEM_PRESETS[systemParam]
      && !searchParams.get('tab')
      && !searchParams.get('focus')
      && !searchParams.get('detail')
    ) {
      setParameters(SYSTEM_PRESETS[systemParam]);
    }

    const detailParam = searchParams.get('detail');
    if (detailParam) {
      setDetailLevel(normalizeDetailLevel(detailParam));
    }
    // Depend on location.search: React Router's searchParams object can keep the
    // same identity across same-route query changes (sidebar Open Questions).
  }, [searchParams, location.search]);

  // After layout route-change scroll reset, land on the expanded OPEN rows.
  useEffect(() => {
    if (!openQuestionsLanding || activeTab !== 3) return undefined;
    let cancelled = false;
    const tryScroll = () => {
      if (cancelled) return;
      scrollMainToOpenQuestions();
    };
    const frame = window.requestAnimationFrame(() => {
      tryScroll();
      window.setTimeout(tryScroll, 50);
      window.setTimeout(tryScroll, 250);
      window.setTimeout(tryScroll, 800);
    });
    return () => {
      cancelled = true;
      window.cancelAnimationFrame(frame);
    };
  }, [openQuestionsLanding, activeTab, simulationData]);

  const handleDetailLevelChange = useCallback((next) => {
    const level = normalizeDetailLevel(next);
    setDetailLevel(level);
    setSearchParams((current) => {
      const updated = new URLSearchParams(current);
      updated.set('detail', level);
      return updated;
    }, { replace: true });
  }, [setSearchParams]);
  const [alertOpen, setAlertOpen] = useState(false);
  const [alertMessage, setAlertMessage] = useState('');
  const [alertSeverity, setAlertSeverity] = useState('info');
  const [currentPhase, setCurrentPhase] = useState('EXPANSION');
  const [isSaving, setIsSaving] = useState(false);
  const [honestyOpen, setHonestyOpen] = useState(false);
  const [honestyKind, setHonestyKind] = useState(null); // 'export-json' | 'benchmark-pack'
  const [honestyBusy, setHonestyBusy] = useState(false);
  const maintenanceHideRun = useMaintenanceHideRun();
  const derivedState = deriveSimulationHeadlineState({ simulationData, theoryResult });
  const streamPayload = React.useMemo(
    () => buildBubbleLatticePayload(
      withDriveCycles(parameters, eventBasis.duration),
      {
        activeVolumeM3: eventBasis.volumeM3,
        dutyFraction: eventBasis.dutyFraction,
      },
    ),
    [parameters, eventBasis],
  );
  const {
    status: streamStatus,
    frames: streamFrames,
    latest: streamLatest,
    error: streamError,
    start: startStream,
    stop: stopStream,
  } = useBubbleLatticeStream({ parameters: streamPayload });

  // When the live stream finishes, fold frames into the same timeline shape the
  // charts already consume so the unused WS endpoint has a real UI path.
  useEffect(() => {
    if (streamStatus !== STREAM_STATUS.complete || streamFrames.length === 0) return;
    const preview = framesToStreamPreview(streamFrames);
    if (!preview) return;
    setSimulationData(preview);
    setSimulationResult(preview);
    setAlertMessage(
      `Live stream complete (${streamFrames.length} frames) — analytic envelope preview only. `
      + 'Scientific exports stay on the last integrated run; run Physics Simulation to refresh them.',
    );
    setAlertSeverity('info');
    setAlertOpen(true);
  }, [streamStatus, streamFrames, setSimulationResult]);

  useEffect(() => {
    if (streamStatus === STREAM_STATUS.error && streamError) {
      // Hook already applies streamFailureMessage — do not wrap twice.
      setAlertMessage(streamError);
      setAlertSeverity('error');
      setAlertOpen(true);
      track.clientError({
        error_kind: 'websocket',
        surface: 'unified_theory_stream',
      });
    }
  }, [streamStatus, streamError]);

  
  // Save simulation results to analytics database (v0.2.3-beta)
  const saveToAnalytics = useCallback(async () => {
    if (!exportCommittedRun) {
      setAlertMessage(
        'Scientific save requires a completed integrated run. Stream and schematic previews cannot be saved to Analytics.',
      );
      setAlertSeverity('warning');
      setAlertOpen(true);
      return;
    }
    const frozen = exportCommittedRun;
    const frozenResponse = frozen.response;
    const frozenParams = frozen.ui_parameters;
    
    setIsSaving(true);
    try {
      const durationSeconds = analyticsDurationSeconds(frozenResponse, frozenParams);
      const experimentData = {
        name: `${frozenParams.name || 'Unified'} Simulation`,
        experiment_type: 'unified_theory',
        status: 'completed',
        material: frozenParams.hostMaterial,
        temperature_k: frozenParams.temperature,
        pressure_bar: frozenParams.drivingPressure,
        loading_ratio: frozenParams.loadingRatio,
        driving_frequency_khz: frozenParams.frequency,
        parameters: {
          host_material: frozenParams.hostMaterial,
          reactant: frozenParams.reactant,
          radiant_calorimetry: Boolean(frozenParams.radiantCalorimetry),
          initial_bubble_radius: frozenParams.initialBubbleRadius,
          selected_system: frozen.selected_system,
          run_id: frozen.run_id,
          electrolyte_family: frozenParams.electrolyteFamily || 'li',
          electrolyte_species: resolveElectrolyteSpecies(
            frozenParams.electrolyteFamily || 'li',
            frozenParams.electrolyteSpecies,
          ),
          electrolyte_molarity_mol_l: suppliedNumber(frozenParams.electrolyteMolarityMolL, 0.3),
        },
        enhancement_factor: frozenResponse.peak_conditions?.enhancement_factor
          || frozenResponse.enhancement?.total
          || 1,
        fusion_rate: frozenResponse.quantity_results?.quantities?.reaction_rate?.value
          ?? frozenResponse.observables?.reaction_rate
          ?? null,
        energy_output_kev: null,
        excess_heat_watts: (() => {
          const heat = frozenResponse.quantity_results?.quantities?.nuclear_heat;
          if (heat && (heat.status === 'finite' || heat.status === 'exact_zero')) {
            return heat.value;
          }
          return null;
        })(),
        duration_seconds: durationSeconds,
        results: attachTestbedScoresToResults(
          {
            peak_conditions: frozenResponse.peak_conditions,
            enhancement_breakdown:
              frozenResponse.peak_conditions?.enhancement_breakdown ||
              frozenResponse.enhancement_breakdown ||
              frozenResponse.enhancement?.breakdown ||
              {},
            lawson_progress: frozenResponse.lawson_criterion_progress,
            run_id: frozen.run_id,
            quantity_results: frozenResponse.quantity_results || null,
            excess_heat_source: frozenResponse.quantity_results?.quantities?.nuclear_heat
              ? 'quantity_results.nuclear_heat'
              : 'unavailable',
            excess_heat_kind: frozenResponse.quantity_results?.quantities?.nuclear_heat
              ? 'canonical_nuclear'
              : 'unavailable',
            pipeline_watts_are_scenario: true,
          },
          theoryResult,
        ),
      };
      
      const saved = await analyticsApi.saveExperiment(experimentData);
      if (saved?.local_only) {
        setAlertMessage(
          'Shared Analytics unreachable — this run was kept in browser storage only (not shared History).',
        );
        setAlertSeverity('warning');
      } else {
        const id = saved?.id || saved?.data?.id || '';
        setAlertMessage(
          id
            ? `Simulation saved to analytics! ID: ${String(id).substring(0, 8)}...`
            : 'Simulation saved to analytics.',
        );
        setAlertSeverity('success');
      }
      setAlertOpen(true);
    } catch (error) {
      console.error('Failed to save to analytics:', error);
      const status = error.statusCode ?? error.status;
      if (status === 403 || status === 401) {
        setAlertMessage(
          'Shared Analytics writes are operator-gated on the public API (HTTP 403). This run was not saved to shared History.',
        );
        setAlertSeverity('warning');
      } else {
        setAlertMessage('Failed to save to analytics. Data saved locally.');
        setAlertSeverity('warning');
      }
      setAlertOpen(true);
    } finally {
      setIsSaving(false);
    }
  }, [exportCommittedRun, theoryResult]);
  const [collapseCount, setCollapseCount] = useState(0);

  // Handle system preset change
  const handleSystemChange = useCallback((systemKey) => {
    setSelectedSystem(systemKey);
    setParameters(SYSTEM_PRESETS[systemKey]);
    setSimulationData(null);
    setCommittedRun(null);
    setTheoryResult(null);
    setDynamicsComparisonError('');
    setEventBasis({ volumeM3: '', dutyFraction: '', duration: '' });
    applyAnalogHostUncertainty(systemKey, setIncludeUncertainty, setUncertaintySamples);
    setCaseDetailsOpen(systemKey === 'custom');
  }, [setTheoryResult]);

  const restoreCommittedInputs = useCallback(() => {
    if (!committedRun) return;
    setParameters(committedRun.ui_parameters);
    setSelectedSystem(committedRun.selected_system);
    setRateMode(committedRun.rate_mode);
    setIncludeUncertainty(committedRun.include_uncertainty);
    setUncertaintySamples(committedRun.uncertainty_samples);
    setRandomSeed(committedRun.random_seed ?? '');
    setEventBasis(committedRun.event_basis || { volumeM3: '', dutyFraction: '', duration: '' });
  }, [committedRun]);

  // Handle parameter changes
  const handleParameterChange = useCallback((param, value) => {
    if (param === 'electrolyteFamily') {
      setParameters(prev => ({
        ...prev,
        electrolyteFamily: value,
        electrolyteSpecies: resolveElectrolyteSpecies(value, null),
      }));
      return;
    }
    setParameters(prev => ({ ...prev, [param]: value }));
  }, []);

  // Run simulation via API
  const runSimulation = useCallback(async (opts = {}) => {
    const isPreferEngineBootstrap = Boolean(opts.preferEngineBootstrap);
    if (maintenanceHideRun) {
      if (isPreferEngineBootstrap) return;
      setAlertMessage('Runs are temporarily unavailable (maintenance). This is not a physics result.');
      setAlertSeverity('warning');
      setAlertOpen(true);
      return;
    }
    const cyclesError = driveCyclesError(parameters, eventBasis.duration);
    if (cyclesError) {
      if (isPreferEngineBootstrap) return;
      setAlertMessage(cyclesError);
      setAlertSeverity('error');
      setAlertOpen(true);
      return;
    }
    setIsLoading(true);
    setAlertOpen(false);
    setDynamicsComparisonError('');
    const simStartedAt = Date.now();
    track.simulationStarted({
      sim_type: 'bubble_lattice',
      host_material: parameters.hostMaterial,
      reactant: parameters.reactant,
      rate_mode: rateMode,
      prefer_engine_bootstrap: isPreferEngineBootstrap || undefined,
    });

    let boundEngineSamples = false;
    let requestPayload = null;
    try {
      // Validate parameters before sending
      if (parameters.loadingRatio < 0 || parameters.loadingRatio > 1) {
        throw new Error('Loading ratio must be between 0 and 1');
      }
      if (parameters.temperature < 0 || parameters.temperature > 2000) {
        throw new Error('Temperature must be between 0 and 2000 K');
      }
      if (parameters.drivingPressure < 0 || parameters.drivingPressure > 10) {
        throw new Error('Driving pressure must be between 0 and 10 bar');
      }
      if (parameters.frequency < 1 || parameters.frequency > 100) {
        throw new Error('Frequency must be between 1 and 100 kHz');
      }
      
      // Try real physics API via canonical endpoint (dev proxy / explicit prod base)
      const apiUrl = resolveApiUrl(BUBBLE_LATTICE_ENDPOINT);
      requestPayload = buildBubbleLatticePayload(
        withDriveCycles(parameters, eventBasis.duration),
        {
          rateMode,
          includeUncertainty,
          uncertaintySamples,
          randomSeed,
          theoryResult,
          activeVolumeM3: eventBasis.volumeM3,
          dutyFraction: eventBasis.dutyFraction,
        },
      );

      const response = await fetch(apiUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(requestPayload)
      });

      if (response.ok) {
        const data = await response.json();
        setSimulationData(data);
        setSimulationResult(data);
        commitIntegratedRun({
          simulationData: data,
          requestPayload,
          routeMode: data.validation?.route_mode || 'api',
        });
        boundEngineSamples = true;
        track.simulationCompleted({
          sim_type: 'bubble_lattice',
          success: true,
          route_mode: data.validation?.route_mode || 'api',
          duration_ms: Date.now() - simStartedAt,
          prefer_engine_bootstrap: isPreferEngineBootstrap || undefined,
        });
        setAlertMessage(
          isPreferEngineBootstrap
            ? 'Prefer-engine: HUD bound to engine samples (model output, not a laboratory measurement).'
            : 'Simulation completed with backend physics calculations (model output, not a laboratory measurement).',
        );
        setAlertSeverity(isPreferEngineBootstrap ? 'info' : 'success');
      } else {
        // Handle specific HTTP status codes with clear user messaging
        let errorMessage;
        let errorType = 'api_error';
        
        if (response.status === 405) {
          const allowHeader = response.headers.get('Allow');
          errorMessage = `Method Not Allowed (405). Endpoint: ${apiUrl}. Allow: ${allowHeader || 'unknown'}.`;
          errorType = 'method_not_allowed';
        } else if (response.status === 404) {
          errorMessage = 'API endpoint not found (404). The backend may need to be updated.';
          errorType = 'endpoint_not_found';
        } else if (response.status === 500) {
          errorMessage = 'Backend physics calculation error (500). Check server logs for details.';
          errorType = 'server_error';
        } else if (response.status === 422) {
          errorMessage = 'Invalid simulation parameters (422). Please check your inputs.';
          errorType = 'validation_error';
        } else if (response.status === 503) {
          errorMessage = 'Backend service temporarily unavailable (503). Please try again.';
          errorType = 'service_unavailable';
        } else {
          try {
            const errorData = await response.json();
            errorMessage = errorData.detail || errorData.message || `API error: ${response.status}`;
          } catch {
            errorMessage = `API error: ${response.status} ${response.statusText}`;
          }
          errorMessage = `${errorMessage} (endpoint: ${apiUrl})`;
        }
        throw new Error(`[${errorType}] ${errorMessage}`);
      }
    } catch (error) {
      // Prefer-engine bootstrap: stay on Local Calc RAF — do not invent schematic "success".
      if (isPreferEngineBootstrap) {
        console.warn('prefer-engine bootstrap skipped:', error.message || error);
        return;
      }

      // Handle network errors and API failures gracefully — never overclaim science.
      const errorMessage = error.message || 'Unknown error occurred';
      const transport = classifyTransportError(error);

      // Log unexpected errors
      if (!errorMessage.includes('endpoint_not_found')) {
        console.warn('Simulation API issue:', errorMessage);
      }

      track.clientError({
        error_kind: transport.kind === 'other' ? 'api_or_client' : transport.kind,
        surface: 'unified_theory_run',
        route_mode: 'local_fallback',
      });

      // Fallback to local mock calculations
      try {
        const mockData = generateLocalResults(parameters);
        setSimulationData(mockData);
        setSimulationResult(mockData);
        track.simulationCompleted({
          sim_type: 'bubble_lattice',
          success: true,
          route_mode: 'local_fallback',
          duration_ms: Date.now() - simStartedAt,
        });

        // Provide specific user-friendly messages based on error type
        if (transport.isTransport) {
          setAlertMessage(schematicFallbackMessage(error));
          setAlertSeverity('warning');
        } else if (errorMessage.includes('endpoint_not_found')) {
          setAlertMessage(
            'Backend API endpoint not found. Using schematic local calculations — not validated physics.',
          );
          setAlertSeverity('info');
        } else if (errorMessage.includes('server_error')) {
          setAlertMessage(
            'Backend calculation error. Using schematic local fallback — not a scientific confirmation.',
          );
          setAlertSeverity('warning');
        } else if (errorMessage.includes('method_not_allowed')) {
          setAlertMessage(`Backend route mismatch (405). Check backend restart and route mount. ${errorMessage.replace(/\[.*?\]\s*/, '')}`);
          setAlertSeverity('warning');
        } else if (errorMessage.includes('validation_error')) {
          setAlertMessage('Parameter validation failed. Please check your inputs.');
          setAlertSeverity('error');
          return; // Don't use fallback for validation errors
        } else {
          setAlertMessage(
            `Using schematic local calculations (not a lab measurement). API issue: ${errorMessage.replace(/\[.*?\]\s*/, '')}`,
          );
          setAlertSeverity('warning');
        }
      } catch (fallbackError) {
        console.error('Fallback calculation failed:', fallbackError);
        setAlertMessage(`Simulation failed: ${fallbackError.message || 'Unknown error'}`);
        setAlertSeverity('error');
        track.clientError({
          error_kind: 'fallback_failed',
          surface: 'unified_theory_run',
        });
        analyticsApi.saveFailedRun({
          name: `FAILED ${parameters.name} Simulation`,
          experiment_type: 'unified_theory',
          material: parameters.hostMaterial,
          temperature_k: parameters.temperature,
          error: fallbackError.message,
        }).catch(() => {});
      }
    } finally {
      setIsLoading(false);
      if (!isPreferEngineBootstrap || boundEngineSamples) {
        setAlertOpen(true);
      }
    }
  }, [parameters, setSimulationResult, rateMode, includeUncertainty, uncertaintySamples, randomSeed, theoryResult, maintenanceHideRun, eventBasis, commitIntegratedRun]);

  const requestDynamicsComparison = useCallback(async () => {
    if (isLoading || isComparingDynamics) return;
    if (!simulationData || !canRequestRpKmComparison(simulationData)) {
      setDynamicsComparisonError('RP–KM comparison needs an integrated engine run.');
      return;
    }
    if (hasRpKmComparison(simulationData)) return;
    const committedPayload = committedRun?.request_payload;
    if (!committedPayload) {
      setDynamicsComparisonError('RP–KM comparison needs the last committed named-case run.');
      return;
    }
    setIsComparingDynamics(true);
    setDynamicsComparisonError('');
    try {
      const comparison = await requestRpKmComparison(committedPayload);
      if (!comparison?.schema) {
        setDynamicsComparisonError('RP–KM comparison did not return a diagnostic block.');
        return;
      }
      const next = withDynamicsComparison(simulationData, comparison);
      setSimulationData(next);
      setSimulationResult(next);
      setCommittedRun((current) => (
        current ? { ...current, response: withDynamicsComparison(current.response, comparison) } : current
      ));
    } catch (error) {
      setDynamicsComparisonError(
        error?.message || 'RP–KM comparison failed. Production results stay as shown.',
      );
    } finally {
      setIsComparingDynamics(false);
    }
  }, [
    committedRun,
    isComparingDynamics,
    isLoading,
    setSimulationResult,
    simulationData,
  ]);

  // Quiet prefer-engine: if /api/health OK, one auto Run so HUD defaults to Engine samples.
  const preferEngineBootstrappedRef = useRef(false);
  const simulationDataRef = useRef(simulationData);
  simulationDataRef.current = simulationData;
  useEffect(() => {
    if (preferEngineBootstrappedRef.current) return undefined;
    preferEngineBootstrappedRef.current = true;
    let cancelled = false;
    (async () => {
      const healthOk = await probeApiHealthOk(resolveApiUrl);
      if (cancelled) return;
      if (!shouldPreferEngineBootstrap({
        healthOk,
        hasSimulationData: Boolean(simulationDataRef.current),
        maintenanceHideRun,
      })) {
        return;
      }
      await runSimulation({ preferEngineBootstrap: true });
    })();
    return () => {
      cancelled = true;
    };
  }, [maintenanceHideRun, runSimulation]);

  // Generate local fallback results
  const generateLocalResults = (params) => {
    const baseEnhancement = params.loadingRatio > 0.9 ? 1e5 : 1e3;
    const tempFactor = Math.exp(-Math.abs(params.temperature - 400) / 500);
    const compressionRatio = 1 + params.drivingPressure * 5;
    const electrolyteFamily = params.electrolyteFamily || 'li';
    const electrolyteSpecies = resolveElectrolyteSpecies(electrolyteFamily, params.electrolyteSpecies);
    const electrolyteMolarity = suppliedNumber(params.electrolyteMolarityMolL, 0.3);
    const electrolyteSolventType = params.electrolyteSolventType || 'd2o';
    const electrolytePhProxy = typeof params.electrolytePhProxy === 'number'
      ? Math.max(0, Math.min(14, params.electrolytePhProxy))
      : null;
    const electrolyteIonicStrengthProxy = typeof params.electrolyteIonicStrengthProxy === 'number'
      ? Math.max(0, params.electrolyteIonicStrengthProxy)
      : null;
    
    // Generate timeline data
    const timeline = [];
    for (let i = 0; i < 50; i++) {
      const t = i / 49;
      let phase, enhancement, radiusFactor;
      
      if (t < 0.45) {
        phase = 'EXPANSION';
        radiusFactor = 1 + 0.3 * Math.sin(t / 0.45 * Math.PI / 2);
        enhancement = baseEnhancement * 0.1;
      } else if (t < 0.7) {
        phase = 'COLLAPSE';
        radiusFactor = 1.3 - 1.15 * ((t - 0.45) / 0.25) ** 2;
        enhancement = baseEnhancement * (1 + 5 * ((t - 0.45) / 0.25));
      } else if (t < 0.8) {
        phase = 'MINIMUM';
        radiusFactor = 0.15;
        enhancement = baseEnhancement * tempFactor;
      } else {
        phase = 'REBOUND';
        radiusFactor = 0.15 + 0.5 * ((t - 0.8) / 0.2);
        enhancement = baseEnhancement * 0.5;
      }
      
      timeline.push({
        normalized_time: t,
        phase,
        enhancement,
        electrolyte_multiplier: 1.0,
        radius_factor: radiusFactor,
        temperature: params.temperature * (1 + (1 / radiusFactor - 1) * 0.3),
        proton_distribution: {
          FREE: phase === 'EXPANSION' ? 0.7 : 0.2,
          SCREENED: phase === 'COLLAPSE' ? 0.4 : 0.2,
          CAPTURE_READY: phase === 'MINIMUM' ? 0.5 : 0.1,
          NUCLEAR: phase === 'MINIMUM' ? 0.1 : 0
        }
      });
    }
    
    const rawTempK = params.temperature * compressionRatio ** 1.2;
    const cappedTempK = Math.min(rawTempK, REGIME_MAX_TEMPERATURE_K);
    const rawCollapse = {
      min_radius_um: params.initialBubbleRadius * 0.15,
      max_temperature_k: cappedTempK,
      max_pressure_bar: 101.325 * compressionRatio ** 4,
      compression_ratio: compressionRatio,
      peak_enhancement: baseEnhancement * tempFactor,
    };
    return {
      success: true,
      collapse_results: sanitizeFallbackCollapseResults(rawCollapse),
      proton_phases: {
        FREE: 0.3,
        SCREENED: 0.35,
        CAPTURE_READY: 0.25,
        NUCLEAR: 0.1
      },
      enhancement_timeline: timeline,
      electrolyte_diagnostics: {
        electrolyte_family: electrolyteFamily,
        electrolyte_species: electrolyteSpecies,
        electrolyte_molarity_mol_l: electrolyteMolarity,
        solvent_type: electrolyteSolventType,
        ph_proxy: electrolytePhProxy,
        ionic_strength_proxy: electrolyteIonicStrengthProxy,
        activity_multiplier: 1.0,
        support_level: electrolyteMolarity > 1.0 ? 'soft_extrapolation' : 'validated',
        species_family_consistent: true,
      },
      peak_conditions: {
        temperature_k: cappedTempK,
        pressure_gpa: 0.1 * compressionRatio ** 4,
        enhancement_factor: baseEnhancement * tempFactor,
        electrolyte_multiplier: 1.0,
        electrolyte_family: electrolyteFamily,
        electrolyte_species: electrolyteSpecies,
        electrolyte_molarity_mol_l: electrolyteMolarity,
      },
      regime_validity_flags: {
        electrolyte_molarity_validated_window: electrolyteMolarity <= 1.0,
        electrolyte_molarity_soft_window: electrolyteMolarity > 1.0 && electrolyteMolarity <= 2.0,
        electrolyte_species_family_consistent: true,
      },
      unsupported_extrapolation_flags: {
        electrolyte_molarity_outside_supported_range: electrolyteMolarity > 2.0,
        inconsistent_electrolyte_species_family: false,
      },
      validation: {
        route_mode: 'local_fallback',
        contradiction: false,
        contradiction_reason_code: 'none',
      },
      observables_bridge: {
        electrolyte_family: electrolyteFamily,
        electrolyte_species: electrolyteSpecies,
        electrolyte_molarity_mol_l: electrolyteMolarity,
        electrolyte_solvent_type: electrolyteSolventType,
        electrolyte_ph_proxy: electrolytePhProxy,
        electrolyte_ionic_strength_proxy: electrolyteIonicStrengthProxy,
      },
      // Local fallback has no governed reaction-rate engine; the panel renders a
      // clear "no output" state rather than fabricating numbers (dev/offline only).
      reaction_rate_engine: {},
      open_questions: {
        schema: 'lenr-open-questions-v1',
        route_mode: 'local_fallback',
        determination: {
          status: 'INCONCLUSIVE',
          oracle_b: { note: 'UNAVAILABLE on local_fallback' },
          oracle_emp: { evaluated: false },
        },
        emp_chips: [],
        lenr_proved: false,
        q_mev_gap: { id: 'EQ-OPEN-MEV-01', status: 'OPEN' },
        q_radiation: { id: 'EQ-OPEN-RAD-01', status: 'OPEN' },
        q_statistical: { id: 'EQ-OPEN-RATE-01', status: 'OPEN' },
        q_electron_capture: { id: 'EQ-OPEN-EC-01', status: 'OPEN', dimmed: true },
        q_integrated_yield: { id: 'EQ-OPEN-YIELD-01', status: 'OPEN', dimmed: true },
      },
    };
  };

  const handlePhaseChange = useCallback((phase) => {
    setCurrentPhase(phase);
  }, []);

  const handleCollapseEvent = useCallback(() => {
    setCollapseCount(prev => prev + 1);
  }, []);

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
  };

  const handleWayfindingTab = useCallback((tabQuery) => {
    const idx = TAB_PARAM_MAP[String(tabQuery || '').toLowerCase()];
    if (typeof idx === 'number') {
      setActiveTab(idx);
      setSearchParams((prev) => {
        const next = new URLSearchParams(prev);
        next.set('tab', tabQuery);
        return next;
      }, { replace: true });
    }
  }, [setSearchParams]);

  const openExportHonesty = useCallback((kind) => {
    if (kind === 'export-json' && !exportCommittedRun) {
      setAlertMessage('No committed run to export. Run Physics Simulation first.');
      setAlertSeverity('warning');
      setAlertOpen(true);
      return;
    }
    setHonestyKind(kind);
    setHonestyOpen(true);
  }, [exportCommittedRun]);

  // Server-backed lenr-run-export-v1 (POST /api/unified/export) — not client-only labeling.
  const exportAsJSON = useCallback(async () => {
    setHonestyBusy(true);
    try {
      const exportParams = exportCommittedRun?.ui_parameters ?? parameters;
      const exportRate = exportCommittedRun?.rate_mode ?? rateMode;
      const exportUq = exportCommittedRun?.include_uncertainty ?? includeUncertainty;
      const exportSamples = exportCommittedRun?.uncertainty_samples ?? uncertaintySamples;
      const exportSeed = exportCommittedRun?.random_seed ?? randomSeed;
      const exportBasis = exportCommittedRun?.event_basis || eventBasis;
      const payload = buildUnifiedExportPayload(exportParams, {
        rateMode: exportRate,
        includeUncertainty: exportUq,
        uncertaintySamples: exportSamples,
        randomSeed: exportSeed,
        activeVolumeM3: exportBasis?.volumeM3,
        dutyFraction: exportBasis?.dutyFraction,
        parentExecutionId:
          exportCommittedRun?.response?.quantity_results?.execution_id || null,
      });
      const res = await apiClient.post(UNIFIED_EXPORT_ENDPOINT, payload, {
        timeout: 120000,
      });
      const exportData = res?.data;
      if (!exportData || exportData.schema_version !== 'lenr-run-export-v1') {
        throw new Error('Server export missing schema_version lenr-run-export-v1');
      }
      if (exportData.lenr_proved === true) {
        throw new Error('Refusing export with lenr_proved true');
      }
      downloadBlob(
        JSON.stringify(exportData, null, 2),
        `lenr_simulation_${selectedSystem}_${Date.now()}.json`,
        'application/json',
      );
      track.exportDownloaded({
        schema_version: 'lenr-run-export-v1',
        format: 'json',
        route_mode: 'server_export',
        success: true,
      });
      setAlertMessage(
        'Separate unified-model JSON downloaded. This file is a new calculation, not a frozen bubble-run archive. Model output is not a laboratory measurement.',
      );
      setAlertSeverity('success');
      setAlertOpen(true);
      setHonestyOpen(false);
      setHonestyKind(null);
    } catch (err) {
      track.exportDownloaded({
        schema_version: 'lenr-run-export-v1',
        format: 'json',
        route_mode: 'server_export',
        success: false,
      });
      setAlertMessage(
        `Server export failed: ${err?.message || 'unknown error'}. CSV timeline export remains available locally.`,
      );
      setAlertSeverity('error');
      setAlertOpen(true);
      setHonestyOpen(false);
    } finally {
      setHonestyBusy(false);
    }
  }, [
    parameters,
    selectedSystem,
    rateMode,
    includeUncertainty,
    uncertaintySamples,
    randomSeed,
    exportCommittedRun,
    eventBasis,
  ]);

  const downloadBenchmarkPack = useCallback(async () => {
    setHonestyBusy(true);
    try {
      const res = await apiClient.get(BENCHMARK_PACK_DOWNLOAD_PATH, {
        responseType: 'blob',
        timeout: 60000,
      });
      downloadBlob(res.data, `${BENCHMARK_PACK_ID}.zip`, 'application/zip');
      track.exportDownloaded({
        schema_version: 'umlenr-benchmark-pack-v1',
        format: 'zip',
        pack_id: BENCHMARK_PACK_ID,
        success: true,
      });
      setAlertMessage(
        'UMLENR P1–P6 benchmark pack downloaded. Simulation ≠ lab; EQ-OPEN stay OPEN.',
      );
      setAlertSeverity('success');
      setAlertOpen(true);
      setHonestyOpen(false);
      setHonestyKind(null);
    } catch (err) {
      track.exportDownloaded({
        schema_version: 'umlenr-benchmark-pack-v1',
        format: 'zip',
        success: false,
      });
      setAlertMessage(`Benchmark pack download failed: ${err?.message || 'unknown error'}`);
      setAlertSeverity('error');
      setAlertOpen(true);
      setHonestyOpen(false);
    } finally {
      setHonestyBusy(false);
    }
  }, []);

  const confirmHonestyDownload = useCallback(() => {
    if (honestyKind === 'export-json') return exportAsJSON();
    if (honestyKind === 'benchmark-pack') return downloadBenchmarkPack();
    return undefined;
  }, [honestyKind, exportAsJSON, downloadBenchmarkPack]);

  // Export simulation results as CSV
  const exportAsCSV = useCallback(() => {
    if (!exportCommittedRun) {
      setAlertMessage('No committed run to export. Run Physics Simulation first.');
      setAlertSeverity('warning');
      setAlertOpen(true);
      return;
    }
    
    const csvContent = buildTimelineCsv({
      simulationData: exportCommittedRun.response,
      parameters: exportCommittedRun.ui_parameters,
      systemName: SYSTEM_PRESETS[exportCommittedRun.selected_system]?.name
        || exportCommittedRun.selected_system,
      generatedAt: new Date().toISOString(),
      runId: exportCommittedRun.run_id,
    });
    if (!csvContent) {
      setAlertMessage('No timeline data available for CSV export.');
      setAlertSeverity('warning');
      setAlertOpen(true);
      return;
    }

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `lenr_summary_${exportCommittedRun.selected_system}_${exportCommittedRun.run_id.slice(0, 8)}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    setAlertMessage(
      '50-row timeline summary exported as CSV. pressure_bar is the reporting proxy; the fitted minimum can sit between those rows.',
    );
    setAlertSeverity('success');
    setAlertOpen(true);
  }, [exportCommittedRun]);

  const exportTrajectoryCsv = useCallback(() => {
    if (!exportCommittedRun) {
      setAlertMessage('No committed run to export. Run Physics Simulation first.');
      setAlertSeverity('warning');
      setAlertOpen(true);
      return;
    }

    const csvContent = buildTrajectoryCsv({
      simulationData: exportCommittedRun.response,
      parameters: exportCommittedRun.ui_parameters,
      systemName: SYSTEM_PRESETS[exportCommittedRun.selected_system]?.name
        || exportCommittedRun.selected_system,
      generatedAt: new Date().toISOString(),
      physicalClockSelection: exportCommittedRun.physical_clock_selection,
      runId: exportCommittedRun.run_id,
    });
    if (!csvContent) {
      setAlertMessage(
        'Trajectory CSV refused: the retained collapse grid is missing or misaligned with the pressure trace.',
      );
      setAlertSeverity('warning');
      setAlertOpen(true);
      return;
    }

    downloadBlob(
      csvContent,
      `lenr_retained_trajectory_${exportCommittedRun.selected_system}_${exportCommittedRun.run_id.slice(0, 8)}.csv`,
      'text/csv',
    );
    setAlertMessage(TRAJECTORY_CSV_SUCCESS);
    setAlertSeverity('success');
    setAlertOpen(true);
  }, [exportCommittedRun]);

  const saveThisRun = useCallback(() => {
    if (!exportCommittedRun) {
      setAlertMessage('No committed run to save. Run Physics Simulation first.');
      setAlertSeverity('warning');
      setAlertOpen(true);
      return;
    }
    const artifact = buildSaveThisRunArtifact(exportCommittedRun);
    downloadBlob(
      JSON.stringify(artifact, null, 2),
      `lenr_run_${exportCommittedRun.run_id}.json`,
      'application/json',
    );
    setAlertMessage('Saved this bubble run: frozen request, response, sample, run ID, and model revision.');
    setAlertSeverity('success');
    setAlertOpen(true);
  }, [exportCommittedRun]);

  const reopenSavedBubbleRun = useCallback(async (file) => {
    try {
      const text = await file.text();
      const restored = restoreCommittedRunFromArtifact(text);
      if (!restored.ok) {
        setAlertMessage(restored.reason);
        setAlertSeverity('warning');
        setAlertOpen(true);
        return;
      }
      const snapshot = restored.snapshot;
      setCommittedRun(snapshot);
      setSimulationData(snapshot.response);
      setSimulationResult(snapshot.response);
      setParameters(snapshot.ui_parameters);
      if (snapshot.selected_system) setSelectedSystem(snapshot.selected_system);
      if (snapshot.rate_mode) setRateMode(snapshot.rate_mode);
      setIncludeUncertainty(Boolean(snapshot.include_uncertainty));
      if (snapshot.uncertainty_samples != null) setUncertaintySamples(snapshot.uncertainty_samples);
      setRandomSeed(snapshot.random_seed ?? '');
      if (snapshot.event_basis) setEventBasis(snapshot.event_basis);
      if (snapshot.physical_clock_selection) {
        physicalClockSelectionRef.current = { ...snapshot.physical_clock_selection };
      }
      setAlertMessage('Reopened the saved bubble run offline. The screen matches that archive.');
      setAlertSeverity('success');
      setAlertOpen(true);
    } catch (err) {
      setAlertMessage(`Could not reopen saved run: ${err?.message || 'unknown error'}`);
      setAlertSeverity('error');
      setAlertOpen(true);
    }
  }, [setSimulationResult]);

  // Generate shareable URL from the committed snapshot (not draft controls).
  const generateShareableURL = useCallback(() => {
    if (!exportCommittedRun) {
      setAlertMessage('No committed run to share. Run Physics Simulation first.');
      setAlertSeverity('warning');
      setAlertOpen(true);
      return;
    }
    const shareUrl = buildShareableRunUrl(exportCommittedRun);
    
    navigator.clipboard.writeText(shareUrl).then(() => {
      setAlertMessage('Shareable link copied to clipboard!');
      setAlertSeverity('success');
      setAlertOpen(true);
    }).catch(() => {
      setAlertMessage('Failed to copy link. URL: ' + shareUrl);
      setAlertSeverity('info');
      setAlertOpen(true);
    });
  }, [exportCommittedRun]);

  const captureScreenshot = useCallback(async () => {
    const clockTime = exportCommittedRun?.physical_clock_selection?.time_s;
    const timeLabel = typeof clockTime === 'number'
      ? `${(clockTime * 1e6).toFixed(1)}us`
      : currentPhase;
    try {
      const { dataUrl, filename, rendererId } = await captureActiveVisualizationPng({
        meta: {
          runId: exportCommittedRun?.run_id,
          scale: typeof window !== 'undefined' ? `dpr${window.devicePixelRatio || 1}` : 'dpr1',
          timeLabel,
          mode:
            streamStatus === STREAM_STATUS.streaming || streamStatus === STREAM_STATUS.connecting
              ? 'preview-stream'
              : 'integrated',
          system: exportCommittedRun?.selected_system || selectedSystem,
        },
      });
      const a = document.createElement('a');
      a.href = dataUrl;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setAlertMessage(
        `Screenshot saved from ${rendererId} (run ${
          exportCommittedRun?.run_id?.slice(0, 8) || 'n/a'
        }, ${timeLabel}).`,
      );
      setAlertSeverity('success');
      setAlertOpen(true);
    } catch (error) {
      setAlertMessage(error?.message || 'Failed to capture screenshot');
      setAlertSeverity('error');
      setAlertOpen(true);
    }
  }, [
    currentPhase,
    exportCommittedRun,
    selectedSystem,
    streamStatus,
  ]);

  return (
    <Container maxWidth="xl" sx={{ py: 3 }}>
      <PhysicalClockProvider
        simulationData={simulationData}
        parameters={resultsParameters}
        registerSelectionRef={physicalClockSelectionRef}
      >
      {/* Compact header: first viewport leads with named case, Run, and result */}
      <Box sx={{ mb: { xs: 1, sm: 2 } }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: { xs: 1, sm: 2 } }}>
          <Box>
            <Typography
              variant="h4"
              component="h1"
              gutterBottom
              sx={{
                display: 'flex',
                alignItems: 'center',
                gap: 1,
                fontSize: { xs: '1.25rem', sm: undefined },
                mb: { xs: 0.5, sm: 1 },
              }}
            >
              <BubbleChartIcon color="primary" fontSize="large" />
              Unified Bubble-Lattice LENR Simulation
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ display: { xs: 'none', sm: 'block' } }}>
              Electrodynamic ionic double-layer bubble collapse onto lattice-loaded materials with proton phase transitions
            </Typography>
          </Box>
          <Stack direction="row" spacing={1} alignItems="center">
            <Tooltip title="Governance glossary: claim tiers & evidence classes">
              <IconButton
                onClick={() => setGlossaryOpen(true)}
                aria-label="Open governance glossary"
                color="primary"
              >
                <HelpOutlineIcon />
              </IconButton>
            </Tooltip>
            <Button
              component={RouterLink}
              to="/theory-paper"
              variant="outlined"
              startIcon={<MenuBookIcon />}
              sx={{ whiteSpace: 'nowrap' }}
            >
              View Theory Paper
            </Button>
          </Stack>
        </Box>
      </Box>

      {/* Named case + single Run */}
      <Paper sx={{ p: { xs: 1.5, sm: 2 }, mb: 2 }} data-testid="unified-named-case">
        <Typography variant="h6" gutterBottom>Named case</Typography>
        <Stack
          direction="row"
          spacing={1}
          useFlexGap
          sx={{
            flexWrap: { xs: 'nowrap', sm: 'wrap' },
            overflowX: { xs: 'auto', sm: 'visible' },
            pb: { xs: 0.5, sm: 0 },
          }}
        >
          {Object.entries(SYSTEM_PRESETS).map(([key, preset]) => (
            <Chip
              key={key}
              label={preset.name}
              onClick={() => handleSystemChange(key)}
              color={selectedSystem === key ? 'primary' : 'default'}
              variant={selectedSystem === key ? 'filled' : 'outlined'}
              icon={<ScienceIcon />}
              size="small"
              sx={{ flexShrink: 0 }}
            />
          ))}
        </Stack>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
          {SYSTEM_PRESETS[selectedSystem].description}
        </Typography>
        {selectedSystem === 'custom' && (
          <Stack direction="row" spacing={2} sx={{ mt: 2 }} flexWrap="wrap" useFlexGap>
            <FormControl size="small" sx={{ minWidth: 140 }}>
              <InputLabel>Host Material</InputLabel>
              <Select
                value={parameters.hostMaterial}
                label="Host Material"
                onChange={(e) => handleParameterChange('hostMaterial', e.target.value)}
                disabled={isLoading}
              >
                <MenuItem value="palladium">Palladium</MenuItem>
                <MenuItem value="nickel">Nickel</MenuItem>
                <MenuItem value="titanium">Titanium</MenuItem>
                <MenuItem value="lithium">Lithium</MenuItem>
              </Select>
            </FormControl>
            <FormControl size="small" sx={{ minWidth: 140 }}>
              <InputLabel>Reactant</InputLabel>
              <Select
                value={parameters.reactant}
                label="Reactant"
                onChange={(e) => handleParameterChange('reactant', e.target.value)}
                disabled={isLoading}
              >
                <MenuItem value="deuterium">Deuterium</MenuItem>
                <MenuItem value="hydrogen">Hydrogen</MenuItem>
              </Select>
            </FormControl>
          </Stack>
        )}
        <Button
          variant="contained"
          color="primary"
          startIcon={isLoading ? <CircularProgress size={20} /> : <PlayArrowIcon />}
          onClick={() => runSimulation()}
          disabled={isLoading || maintenanceHideRun}
          data-testid="run-physics-simulation"
          sx={{ mt: 2 }}
        >
          {isLoading
            ? 'Calculating...'
            : maintenanceHideRun
              ? 'Runs paused (maintenance)'
              : 'Run Physics Simulation'}
        </Button>
      </Paper>

      {simulationData ? (
        <Box sx={{ mb: 2 }} data-testid="unified-first-result-block">
          <FirstResultCard
            simulationData={simulationData}
            parameters={resultsParameters}
            eventBasis={eventBasis}
            theoryResult={theoryResult}
            onRequestDynamicsComparison={requestDynamicsComparison}
            isComparingDynamics={isComparingDynamics}
            dynamicsComparisonError={dynamicsComparisonError}
          />
          <DetailLevelToggle value={detailLevel} onChange={handleDetailLevelChange} />
          <RunIdentityBanner
            inputsChanged={inputsChanged}
            lastRunLabel={formatLastRunFrequencyKhz(exportCommittedRun || committedRun)}
            runId={exportCommittedRun?.run_id || committedRun?.run_id}
            onRunAgain={() => runSimulation()}
            onRestoreInputs={restoreCommittedInputs}
            isLoading={isLoading}
          />
          <PreviewProvenanceBanner simulationData={simulationData} sx={{ mb: 2 }} />
          {showScientificRecordNote && (
            <Alert severity="info" sx={{ mb: 2 }} data-testid="scientific-record-separate-note">
              On-screen results are a preview record ({formatRouteModeLabel(displayRouteMode)}). CSV, Analytics,
              Share, and Save this bubble run still use integrated run{' '}
              <strong>{exportCommittedRun.run_id.slice(0, 8)}</strong> until a new integrated
              simulation completes.
            </Alert>
          )}
        </Box>
      ) : (
        <Paper
          variant="outlined"
          sx={{ p: 2, mb: 2 }}
          data-testid="first-result-empty"
        >
          <Typography variant="h6">Scientific conclusion</Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
            Pick a named case and Run. The modelled scenario estimate appears here.
            This is not a laboratory measurement.
          </Typography>
        </Paper>
      )}

      <UnifiedCaseDetails
        expanded={caseDetailsOpen}
        onExpandedChange={setCaseDetailsOpen}
        selectedSystem={selectedSystem}
        parameters={parameters}
        isLoading={isLoading}
        onParameterChange={handleParameterChange}
        rateMode={rateMode}
        onRateModeChange={setRateMode}
        includeUncertainty={includeUncertainty}
        onIncludeUncertaintyChange={setIncludeUncertainty}
        uncertaintySamples={uncertaintySamples}
        onUncertaintySamplesChange={setUncertaintySamples}
        randomSeed={randomSeed}
        onRandomSeedChange={setRandomSeed}
      />

      <Paper sx={{ p: 2, mb: 3 }} data-testid="unified-run-adjuncts">
        <Button
          variant="outlined"
          color="secondary"
          startIcon={
            streamStatus === STREAM_STATUS.streaming || streamStatus === STREAM_STATUS.connecting
              ? <CircularProgress size={18} />
              : <BoltIcon />
          }
          onClick={() => {
            if (streamStatus === STREAM_STATUS.streaming || streamStatus === STREAM_STATUS.connecting) {
              stopStream();
              return;
            }
            if (maintenanceHideRun) {
              setAlertMessage('Live stream is paused during maintenance. Not a physics result.');
              setAlertSeverity('warning');
              setAlertOpen(true);
              return;
            }
            const cyclesError = driveCyclesError(parameters, eventBasis.duration);
            if (cyclesError) {
              setAlertMessage(cyclesError);
              setAlertSeverity('error');
              setAlertOpen(true);
              return;
            }
            setActiveTab(0);
            startStream();
          }}
          disabled={isLoading || maintenanceHideRun}
          data-testid="live-stream-collapse"
          aria-label="Preview collapse with simulated frames"
        >
          {streamStatus === STREAM_STATUS.streaming || streamStatus === STREAM_STATUS.connecting
            ? 'Stop preview collapse'
            : maintenanceHideRun
              ? 'Preview collapse paused'
              : 'Preview collapse · simulated frames'}
        </Button>
        {exportCommittedRun && (
          <Button
            variant="outlined"
            color="secondary"
            startIcon={isSaving ? <CircularProgress size={20} /> : <SaveIcon />}
            onClick={saveToAnalytics}
            disabled={isSaving || isLoading}
            sx={{ ml: { xs: 0, sm: 1 }, mt: { xs: 1, sm: 0 } }}
            data-testid="save-to-analytics"
          >
            {isSaving ? 'Saving...' : 'Save to Analytics'}
          </Button>
        )}
        <SavedBubbleRunBar
          committedRun={exportCommittedRun}
          disabled={isLoading}
          onSaveThisRun={saveThisRun}
          onReopenSavedRun={reopenSavedBubbleRun}
        />
        <Box sx={{ mt: 2 }}>
          <UnifiedExportMenu
            disabled={isLoading}
            hasCommittedRun={Boolean(exportCommittedRun)}
            honestyBusy={honestyBusy}
            onExportSummaryCsv={exportAsCSV}
            onExportTrajectoryCsv={exportTrajectoryCsv}
            onExportUnifiedJson={() => openExportHonesty('export-json')}
            onSaveThisRun={saveThisRun}
            onShareLink={generateShareableURL}
            onScreenshot={captureScreenshot}
            onBenchmarkPack={() => openExportHonesty('benchmark-pack')}
          />
        </Box>
        <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.5 }}>
          Save this bubble run freezes the committed request, response, and sample.
          Unified model JSON launches a separate calculation and is not an archive
          of that bubble run. Model output is not a laboratory measurement.
        </Typography>
        <Paper sx={{ p: 1.5, mt: 2, bgcolor: 'action.hover' }}>
          <Typography variant="caption" color="text.secondary">Live Status</Typography>
          <Box sx={{ mt: 1 }}>
            <Chip label={`Phase: ${currentPhase}`} size="small" sx={{ mr: 1 }} />
            <Chip label={`Cycles: ${collapseCount}`} size="small" color="info" />
          </Box>
        </Paper>
      </Paper>

      <UnifiedWayfinding onSelectTab={handleWayfindingTab} />

      {simulationData && (
        <EnhancementIndicator
          simulationData={simulationData}
          parameters={resultsParameters}
        />
      )}
      {derivedState.contradiction && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          {CONTRADICTION_REASON_LABELS[derivedState.contradictionReasonCode] || 'This run is flagged for contradiction review.'}
        </Alert>
      )}

      <Paper sx={{ p: 2 }}>
        {/* Results Summary */}
        {simulationData && (
          <Box sx={{ mb: 2 }}>
            <Stack direction="row" spacing={2} flexWrap="wrap" useFlexGap>
              <Chip
                icon={<BoltIcon />}
                label={`Peak Enhancement (production): ${simulationData.peak_conditions?.enhancement_factor?.toExponential(2) || 'N/A'}`}
                color="primary"
              />
              <Chip
                icon={<ThermostatIcon />}
                label={`Peak Temp (production): ${simulationData.collapse_results?.max_temperature_k?.toFixed(0) || 'N/A'} K`}
                color="warning"
              />
              <Chip
                label={`Compression (initial radius / minimum): ${simulationData.collapse_results?.compression_ratio?.toFixed(1) || 'N/A'}x`}
                color="success"
              />
              <Chip
                label={`Electrolyte: ${(simulationData.electrolyte_diagnostics?.electrolyte_family || resultsParameters.electrolyteFamily || 'li').toUpperCase()} / ${(simulationData.electrolyte_diagnostics?.electrolyte_species || resolveElectrolyteSpecies(resultsParameters.electrolyteFamily || 'li', resultsParameters.electrolyteSpecies)).toUpperCase()}`}
                color="info"
              />
              <Chip
                data-testid="electrolyte-range-chip"
                label={`${formatElectrolyteSupportChip(
                  simulationData.electrolyte_diagnostics?.support_level || 'validated',
                  simulationData.regime_validity_flags?.electrolyte_molarity_validated_window,
                )} · ${(
                  simulationData.electrolyte_diagnostics?.molarity_mol_l
                  ?? resultsParameters.electrolyteMolarityMolL
                  ?? 0.3
                ).toFixed(2)} mol/L`}
                color={
                  simulationData.regime_validity_flags?.electrolyte_molarity_validated_window
                    ? 'success'
                    : simulationData.electrolyte_diagnostics?.support_level === 'soft_extrapolation'
                      ? 'warning'
                      : 'error'
                }
              />
              <Chip
                label={`Mode: ${formatRouteModeLabel(simulationData.validation?.route_mode)}`}
                color="default"
              />
            </Stack>
            <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }} data-testid="peak-conditions-follow-production-chip-note">
              Peak temperature, pressure, field, and enhancement follow the production output-grid extremum.
            </Typography>
            <Stack direction="row" spacing={1} sx={{ mt: 1 }} flexWrap="wrap" useFlexGap>
              <Chip
                size="small"
                color={hasComputedUncertainty(simulationData) ? 'info' : 'default'}
                label={formatUncertaintyBandLabel(simulationData)}
                data-testid="uncertainty-band-chip"
              />
            </Stack>
            {simulationData.unsupported_extrapolation_flags?.electrolyte_molarity_outside_supported_range && (
              <Alert severity="warning" sx={{ mt: 1 }}>
                Electrolyte molarity is outside supported range. Confidence penalties apply.
              </Alert>
            )}
            {simulationData.unsupported_extrapolation_flags?.inconsistent_electrolyte_species_family && (
              <Alert severity="warning" sx={{ mt: 1 }}>
                Electrolyte species does not match selected family; diagnostics downgraded to inconsistent pairing.
              </Alert>
            )}
          </Box>
        )}

        <Tabs
          value={activeTab}
          onChange={handleTabChange}
          variant="scrollable"
          scrollButtons="auto"
          allowScrollButtonsMobile
          aria-label="Unified theory simulation views"
          sx={{ borderBottom: 1, borderColor: 'divider' }}
        >
          <Tab label="3D Visualization" />
          <Tab label="Enhancement Timeline" />
          <Tab label="Proton Phases" />
          <Tab label="Results" />
          <Tab label="Theory Testbed" icon={<ScienceIcon fontSize="small" />} iconPosition="end" />
          <Tab label="Theory" icon={<MenuBookIcon fontSize="small" />} iconPosition="end" />
        </Tabs>

        <Box sx={{ mt: 2, minHeight: 500 }}>
          {activeTab === 0 && (
            <Suspense
              fallback={
                <Box
                  sx={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    minHeight: 500,
                  }}
                >
                  <CircularProgress aria-label="Loading 3D visualization panel" />
                </Box>
              }
            >
              <VisualizationPanel
                parameters={parameters}
                simulationData={simulationData}
                streamLatest={streamLatest}
                streamStatus={streamStatus}
                onPhaseChange={handlePhaseChange}
                onCollapseEvent={handleCollapseEvent}
              />
            </Suspense>
          )}

          {activeTab === 1 && simulationData && (
            <EnhancementTimelinePanel
              simulationData={simulationData}
              parameters={resultsParameters}
            />
          )}

          {activeTab === 2 && simulationData && (
            <ProtonPhasesPanel simulationData={simulationData} />
          )}

          {activeTab === 3 && simulationData && (
            <ResultsPanel
              simulationData={simulationData}
              parameters={resultsParameters}
              theoryResult={theoryResult}
              detailLevel={detailLevel}
              showFirstResultCard={false}
              expandOpenQuestions={openQuestionsLanding}
              onOpenGlossary={() => setGlossaryOpen(true)}
              eventBasis={{
                ...eventBasis,
                duration: eventBasis.duration !== ''
                  ? eventBasis.duration
                  : String(parameters.numCycles || ''),
              }}
              onEventBasisChange={setEventBasis}
              onRecomputeEvents={() => runSimulation()}
            />
          )}

          {activeTab === 3 && !simulationData && openQuestionsLanding && (
            <OpenQuestionsLandingPanel />
          )}

          {activeTab === 4 && (
            <TheoryTestbedPanel
              parameters={parameters}
              theoryResult={theoryResult}
            />
          )}

          {activeTab === 5 && (
            <TheoryDocumentationPanel />
          )}

          {!simulationData && activeTab !== 0 && activeTab !== 4 && activeTab !== 5
            && !(activeTab === 3 && openQuestionsLanding) && (
            <Box sx={{ height: 400, display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 2 }}>
              <ScienceIcon sx={{ fontSize: 64, color: 'text.disabled' }} />
              <Typography color="text.secondary">Run a simulation to see detailed results</Typography>
            </Box>
          )}
        </Box>
      </Paper>

      <GovernanceGlossaryDrawer
        open={glossaryOpen}
        onClose={() => setGlossaryOpen(false)}
        initialAnchor="claim"
      />

      <ExportHonestyModal
        open={honestyOpen}
        onClose={() => {
          if (!honestyBusy) {
            setHonestyOpen(false);
            setHonestyKind(null);
          }
        }}
        onConfirm={confirmHonestyDownload}
        confirming={honestyBusy}
        title={
          honestyKind === 'benchmark-pack'
            ? 'Download UMLENR P1–P6 benchmark pack'
            : 'Run separate unified model'
        }
        confirmLabel={honestyKind === 'benchmark-pack' ? 'Download zip' : 'Download JSON'}
        testIdPrefix="unified-export-honesty"
        preview={
          honestyKind === 'export-json'
            ? (
              <UnifiedExportPreview
                preview={previewUnifiedExport(exportCommittedRun?.ui_parameters ?? parameters)}
              />
            )
            : null
        }
      />

      <Snackbar open={alertOpen} autoHideDuration={4000} onClose={() => setAlertOpen(false)}>
        <Alert onClose={() => setAlertOpen(false)} severity={alertSeverity} sx={{ width: '100%' }}>
          {alertMessage}
        </Alert>
      </Snackbar>
      </PhysicalClockProvider>
    </Container>
  );
}

export default UnifiedTheoryPage;