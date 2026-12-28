/**
 * Enhancement-timeline CSV export for the Unified Theory page.
 *
 * Pure: returns the CSV text (or null when the run has no timeline) so the
 * reaction identity round trip can be tested without a DOM download.
 */
import { reactionIdentityFromRun } from './reactionIdentity';
import {
  REPORTING_PROXY_EXPLANATION,
  TIMELINE_SUMMARY_NOTE,
} from './pressureReportingLabels';
import {
  appendPreviewProvenanceHeaderLines,
  routeModeFromSimulation,
  showQuantitativeReportingProxy,
} from './previewBoundaries';
import { formatCsvCell } from './csvFormat';
import { simulatedDurationS } from './physicalClockSelector';
import {
  appliedScreeningFactor,
  formatRateInputHonestyLabel,
  isScreeningPhysicalOmitted,
  screeningOmissionReason,
  screeningProvenanceFromRun,
  screeningSaturationCell,
} from './appliedScreeningDisplay';

export const TIMELINE_SAMPLE_SOURCE = 'enhancement_timeline_summary';

export const TIMELINE_CSV_HEADERS = [
  'time_s',
  'normalized_time',
  'sample_index',
  'event_id',
  'sample_source',
  'phase',
  'radius_um',
  'temperature_k',
  'pressure_bar',
  'total_enhancement',
  'screening_enhancement',
  'screening_applied',
  'screening_status',
  'phonon_enhancement',
  'qed_enhancement',
  'casimir_enhancement',
  'rydberg_enhancement',
  'compression_enhancement',
  'loading_enhancement',
  'free_fraction',
  'screened_fraction',
  'capture_ready_fraction',
  'nuclear_fraction',
  'reaction_id',
];

function unroundedNumber(value) {
  if (value == null || value === '') return '';
  const numeric = Number(value);
  return Number.isFinite(numeric) ? String(numeric) : '';
}

function timelineTimeS(entry, durationS) {
  if (entry?.time_s != null && Number.isFinite(Number(entry.time_s))) {
    return Number(entry.time_s);
  }
  const normalized = Number(entry?.normalized_time);
  if (durationS != null && Number.isFinite(normalized)) {
    return normalized * durationS;
  }
  return null;
}

/**
 * Applied screening factor and status for one timeline row, read from that
 * row's saturation cell. Blank when the row carries no screening record.
 */
function rowScreening(entry) {
  const cell = entry?.enhancement_breakdown?.saturation?.mechanisms?.screening;
  if (!cell) return { applied: '', status: '' };
  const status = cell.physical_status
    || (cell.entered_product === false ? 'omitted' : 'applied');
  const applied = Number.isFinite(Number(cell.applied_value))
    ? Number(cell.applied_value).toExponential(4)
    : '';
  return { applied, status };
}

function timelineRow(entry, initialBubbleRadius, fallbackReactionId, index, durationS, sampleSource) {
  const breakdown = entry.enhancement_breakdown || {};
  const screening = rowScreening(entry);
  const protons = entry.proton_distribution || {};
  const freeFraction = protons.FREE ?? protons.free;
  const screenedFraction = protons.SCREENED ?? protons.screened;
  const captureReadyFraction = protons.CAPTURE_READY ?? protons.capture_ready;
  const nuclearFraction = protons.NUCLEAR ?? protons.nuclear;
  const timeS = timelineTimeS(entry, durationS);
  return [
    unroundedNumber(timeS),
    unroundedNumber(entry.normalized_time),
    String(index),
    formatCsvCell(entry.event_id || `timeline-${index}`),
    formatCsvCell(entry.sample_source || sampleSource),
    formatCsvCell(entry.phase || ''),
    // radius_factor is dimensionless R/R0; convert to um with the true
    // initial radius (previously multiplied by a bare 3.33 "scale").
    entry.radius_um?.toFixed(4)
      || (entry.radius_factor
        ? (entry.radius_factor * initialBubbleRadius).toFixed(4)
        : ''),
    entry.temperature_k?.toFixed(1) || entry.temperature?.toFixed(1) || '',
    entry.pressure_bar?.toFixed(1) || '',
    entry.enhancement?.toExponential(4) || '',
    breakdown.screening?.toExponential(4) || '',
    screening.applied,
    formatCsvCell(screening.status),
    breakdown.phonon?.toExponential(4) || '',
    breakdown.qed?.toExponential(4) || '',
    breakdown.casimir?.toExponential(4) || '',
    breakdown.rydberg?.toExponential(4) || '',
    breakdown.compression?.toExponential(4) || '',
    breakdown.loading?.toExponential(4) || '',
    freeFraction?.toFixed(4) || '',
    screenedFraction?.toFixed(4) || '',
    captureReadyFraction?.toFixed(4) || '',
    nuclearFraction?.toFixed(4) || '',
    formatCsvCell(entry.reaction_id || fallbackReactionId),
  ].join(',');
}

export function buildTimelineCsv({
  simulationData,
  parameters,
  systemName,
  generatedAt,
  runId = null,
}) {
  const timeline = simulationData?.enhancement_timeline || [];
  if (timeline.length === 0) return null;

  const identity = reactionIdentityFromRun(simulationData, parameters);
  const routeMode = routeModeFromSimulation(simulationData);
  const quantitativePressure = showQuantitativeReportingProxy(simulationData);
  const pressureHeader = quantitativePressure
    ? `# Max reporting-proxy pressure: ${simulationData.collapse_results?.max_pressure_bar?.toFixed(0) || 'N/A'} bar`
  : '# Max reporting-proxy pressure: withheld on schematic preview (proxy law not applied on this path)';
  const streamMeta = simulationData?.stream_preview;
  const streamLines = streamMeta
    ? [
      `# Stream frames: ${streamMeta.frame_count}`,
      streamMeta.peak_enhancement
        ? `# Peak enhancement: ${streamMeta.peak_enhancement.value?.toExponential?.(4) ?? streamMeta.peak_enhancement.value} @ frame ${streamMeta.peak_enhancement.frame_index} (t_norm ${streamMeta.peak_enhancement.normalized_time ?? 'n/a'})`
        : null,
      streamMeta.last_frame_enhancement
        ? `# Last frame enhancement: ${streamMeta.last_frame_enhancement.value?.toExponential?.(4) ?? streamMeta.last_frame_enhancement.value} @ frame ${streamMeta.last_frame_enhancement.frame_index} (t_norm ${streamMeta.last_frame_enhancement.normalized_time ?? 'n/a'})`
        : null,
    ].filter(Boolean)
    : [];

  const screeningProvenance = screeningProvenanceFromRun(simulationData);
  const screeningCell = screeningSaturationCell(simulationData);
  const hasScreeningRecord = Boolean(screeningProvenance || screeningCell);
  const omissionReason = screeningOmissionReason(simulationData);
  const screeningHeader = hasScreeningRecord
    ? [
      `# Screening applied factor: ${appliedScreeningFactor(simulationData).toExponential(4)}`,
      `# Screening status: ${
        omissionReason
          ? `${screeningCell?.physical_status || screeningProvenance?.physical_status || 'omitted'} (${omissionReason})`
          : (screeningProvenance?.physical_status || 'applied')
      }`,
      screeningProvenance?.ue_over_e != null
        ? `# Screening U_e/E: ${Number(screeningProvenance.ue_over_e).toExponential(4)} (license ceiling ${screeningProvenance.accuracy_max_ue_over_e ?? 0.1})`
        : null,
      isScreeningPhysicalOmitted(simulationData)
        ? '# Screening omission does not show that screening is absent in a real material'
        : null,
    ].filter(Boolean)
    : ['# Screening status: not reported'];
  const rateInputLabel = formatRateInputHonestyLabel(simulationData);

  const header = appendPreviewProvenanceHeaderLines(
    [
      '# LENR Unified Theory Simulation Export',
      runId ? `# Run ID: ${runId}` : '# Run ID: uncommitted',
      `# Generated: ${generatedAt}`,
      `# Route mode: ${routeMode}`,
      `# System: ${systemName}`,
      `# Host Material: ${parameters.hostMaterial}`,
      `# Reactant: ${identity.reactant}`,
      `# Loaded Isotope: ${identity.loadedIsotope || 'unresolved'}`,
      `# Reaction: ${identity.reactionId || 'unresolved'}`,
      `# Rate Status: ${identity.rateStatus || 'unresolved'}`,
      `# Loading Ratio: ${parameters.loadingRatio}`,
      `# Temperature: ${parameters.temperature} K`,
      `# Driving Pressure: ${parameters.drivingPressure} bar`,
      `# Frequency: ${parameters.frequency} kHz`,
      `# Drive cycles: ${parameters.numCycles ?? simulationData.collapse_results?.time_basis?.num_cycles ?? 'unspecified'}`,
      `# Simulated duration: ${simulationData.collapse_results?.time_basis?.simulated_duration_s ?? 'unspecified'} s`,
      '# Time unit: s',
      '# Normalized time: dimensionless fraction of simulated duration',
      `# Sample source: ${simulationData?.source || TIMELINE_SAMPLE_SOURCE}`,
      `# Active expected events: ${simulationData.open_questions?.when?.active_expected_events?.status || 'unspecified'}`,
      `# Initial Bubble Radius: ${parameters.initialBubbleRadius} μm`,
      '#',
      `# Peak Enhancement: ${simulationData.peak_conditions?.enhancement_factor?.toExponential(2) || 'N/A'}`,
      `# Min Radius: ${simulationData.collapse_results?.min_radius_um?.toFixed(2) || 'N/A'} μm`,
      `# Max Temperature: ${simulationData.collapse_results?.max_temperature_k?.toFixed(0) || 'N/A'} K`,
      pressureHeader,
      ...streamLines,
      `# Timeline summary: ${TIMELINE_SUMMARY_NOTE}`,
      quantitativePressure
        ? `# Column pressure_bar: ${REPORTING_PROXY_EXPLANATION}`
        : '# Column pressure_bar: withheld on schematic preview',
      '# Column screening_enhancement: display-capped bookkeeping value; not the applied factor',
      '# Column screening_applied: factor that entered the enhancement product (1.0 when omitted)',
      '# Column screening_status: physical screening status for that row',
      ...screeningHeader,
      rateInputLabel ? `# Two-body rate inputs: ${rateInputLabel}` : null,
      '#',
    ].filter((line) => line != null),
    routeMode,
  ).join('\n');

  const fallbackReactionId = identity.reactionId || '';
  const durationS = simulatedDurationS(simulationData, parameters);
  const sampleSource = simulationData?.source || TIMELINE_SAMPLE_SOURCE;
  const rows = timeline.map((entry, index) => (
    timelineRow(
      entry,
      parameters.initialBubbleRadius,
      fallbackReactionId,
      index,
      durationS,
      sampleSource,
    )
  ));
  return [header, TIMELINE_CSV_HEADERS.join(','), ...rows].join('\n');
}
