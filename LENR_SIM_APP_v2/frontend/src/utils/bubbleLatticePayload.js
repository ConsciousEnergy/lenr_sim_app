/**
 * Build the POST / WebSocket payload for /api/unified/bubble-lattice*.
 *
 * Kept in one place so the HTTP run and the live stream cannot drift apart
 * (the stream previously had no consumer, and ad-hoc payloads would have
 * sent the UI parameter bag instead of the nested bubble/material/lattice
 * contract the server expects).
 */

import { resolveElectrolyteSpecies } from './theoryConditions';
import { suppliedNumber } from './suppliedNumber';
import { buildSpacetimeSampleBuffer } from './spacetimeSampleBuffer';
import {
  extremaWithTime,
  frameExtremum,
} from './previewBoundaries';

export const NUM_CYCLES_MIN = 1;
export const NUM_CYCLES_MAX = 10;
export const DEFAULT_NUM_CYCLES = 2;

/**
 * Drive cycles as the backend accepts them (int, 1–10), or null when the
 * entry is blank, fractional, or out of range.
 */
export function parseNumCycles(value) {
  if (value == null || !/^\s*\d+\s*$/.test(String(value))) return null;
  const n = Number(value);
  return n >= NUM_CYCLES_MIN && n <= NUM_CYCLES_MAX ? n : null;
}

/** True when a drive-cycles entry is filled in but not a valid backend value. */
export function isInvalidNumCyclesEntry(value) {
  return value != null && String(value).trim() !== '' && parseNumCycles(value) == null;
}

/**
 * User-facing error when the drive cycles that would be sent are invalid:
 * a filled-in entry the backend would reject, or a bad numCycles (e.g. from
 * a share link). Null when the request is fine.
 */
export function driveCyclesError(parameters, duration) {
  const sent = isInvalidNumCyclesEntry(duration) ? duration : withDriveCycles(parameters, duration).numCycles;
  if (sent == null || parseNumCycles(sent) != null) return null;
  return `Drive cycles must be a whole number from ${NUM_CYCLES_MIN} to ${NUM_CYCLES_MAX}.`;
}

/** Apply a valid drive-cycles entry to the parameter bag; otherwise leave it unchanged. */
export function withDriveCycles(parameters, duration) {
  const cycles = parseNumCycles(duration);
  return cycles == null ? parameters : { ...parameters, numCycles: cycles };
}

/**
 * @param {object} parameters UI parameter bag from UnifiedTheoryPage presets.
 * @param {object} [options]
 * @param {string} [options.rateMode]
 * @param {boolean} [options.includeUncertainty]
 * @param {number} [options.uncertaintySamples]
 * @param {string|number|null} [options.randomSeed]
 * @param {string} [options.enhancementPressureChoice] reporting_proxy (default) or gas_law
 * @param {boolean} [options.includeDynamicsComparison] Opt-in RP/KM diagnostic. Default omitted.
 * @returns {object} Nested request body matching BubbleLatticeRequest.
 */
export function buildBubbleLatticePayload(parameters, options = {}) {
  const electrolyteFamily = parameters.electrolyteFamily || 'li';
  const electrolyteSpecies = resolveElectrolyteSpecies(
    electrolyteFamily,
    parameters.electrolyteSpecies,
  );
  const electrolyteMolarity = suppliedNumber(parameters.electrolyteMolarityMolL, 0.3);
  const electrolyteSolventType = parameters.electrolyteSolventType || 'd2o';
  const electrolytePhProxy = typeof parameters.electrolytePhProxy === 'number'
    ? Math.max(0, Math.min(14, parameters.electrolytePhProxy))
    : null;
  const electrolyteIonicStrengthProxy = typeof parameters.electrolyteIonicStrengthProxy === 'number'
    ? Math.max(0, parameters.electrolyteIonicStrengthProxy)
    : null;

  const payload = {
    bubble: {
      // The slider value is true micrometres and is sent unmodified. (A
      // previous x3.33 rescale silently turned a "3 um" slider into ~10 um
      // on the backend while the UI and CSV export still claimed 3 um.)
      initial_radius_um: parameters.initialBubbleRadius,
      driving_pressure_bar: parameters.drivingPressure,
      frequency_khz: parameters.frequency,
      ambient_temperature_k: parameters.temperature,
    },
    material: {
      host_material: parameters.hostMaterial,
      reactant: parameters.reactant,
    },
    lattice: {
      loading_ratio: suppliedNumber(parameters.loadingRatio, 0.9),
      defect_density: suppliedNumber(parameters.defectDensity, 1e16),
      surface_roughness: suppliedNumber(parameters.surfaceRoughness, 5e-9),
      grain_size: suppliedNumber(parameters.grainSize, 50e-9),
      electrolyte_family: electrolyteFamily,
      electrolyte_species: electrolyteSpecies,
      electrolyte_molarity_mol_l: electrolyteMolarity,
      solvent_type: electrolyteSolventType,
      ph_proxy: electrolytePhProxy,
      ionic_strength_proxy: electrolyteIonicStrengthProxy,
    },
    electrolyte: {
      family: electrolyteFamily,
      species: electrolyteSpecies,
      molarity_mol_l: electrolyteMolarity,
      solvent_type: electrolyteSolventType,
      ph_proxy: electrolytePhProxy,
      ionic_strength_proxy: electrolyteIonicStrengthProxy,
    },
    num_cycles: parameters.numCycles ?? DEFAULT_NUM_CYCLES,
  };

  if (parameters.beamEnergyKev != null) {
    payload.lattice.beam_energy_kev = parameters.beamEnergyKev;
  }
  if (parameters.molecularBeamSpecies) {
    payload.lattice.molecular_beam_species = parameters.molecularBeamSpecies;
  }
  if (parameters.h2AbsorbPressurePa != null) {
    payload.lattice.h2_absorb_pressure_pa = parameters.h2AbsorbPressurePa;
  }
  if (parameters.radiantCalorimetry) {
    payload.lattice.radiant_calorimetry = true;
  }

  if (options.rateMode !== undefined) {
    payload.rate_mode = options.rateMode;
  }
  if (options.includeUncertainty !== undefined) {
    payload.include_uncertainty = options.includeUncertainty;
  }
  if (options.uncertaintySamples !== undefined) {
    payload.uncertainty_samples = options.uncertaintySamples;
  }
  if (options.randomSeed !== undefined) {
    const seed = options.randomSeed;
    payload.random_seed = seed === '' || seed === null ? null : Number(seed);
  }
  if (options.enhancementPressureChoice) {
    payload.enhancement_pressure_choice = options.enhancementPressureChoice;
  }
  if (options.includeDynamicsComparison === true) {
    payload.include_dynamics_comparison = true;
  }
  if (options.literatureId) {
    payload.literature_id = options.literatureId;
  }
  if (options.theoryResult && typeof options.theoryResult === 'object') {
    payload.theory_result = options.theoryResult;
  }
  if (options.pipelineScores && typeof options.pipelineScores === 'object') {
    payload.pipeline_scores = options.pipelineScores;
  }
  const volume = Number(options.activeVolumeM3);
  if (Number.isFinite(volume) && volume > 0) {
    payload.active_volume_m3 = volume;
  }
  const duty = Number(options.dutyFraction);
  if (options.dutyFraction !== '' && options.dutyFraction != null && Number.isFinite(duty) && duty >= 0 && duty <= 1) {
    payload.duty_fraction = duty;
  }

  return payload;
}

/**
 * Fold streamed physics_update frames into a timeline-shaped object the
 * Enhancement Timeline / Proton Phases charts already understand.
 *
 * @param {object[]} frames
 * @returns {object|null}
 */
export function framesToStreamPreview(frames) {
  if (!Array.isArray(frames) || frames.length === 0) return null;
  const latest = frames[frames.length - 1];
  const peakEnhancement = frameExtremum(frames, (frame) => frame.enhancement);
  const peakFrame = peakEnhancement?.frame || latest;
  const minRadius = frameExtremum(frames, (frame) => {
    const radius = Number(frame.radius_um);
    return Number.isFinite(radius) ? -radius : null;
  });
  const minRadiusPositive = minRadius
    ? { ...minRadius, value: -minRadius.value }
    : null;
  const maxTemperature = frameExtremum(frames, (frame) => frame.temperature_k);
  const maxPressure = frameExtremum(frames, (frame) => frame.pressure_bar);

  const timeline = frames.map((frame) => ({
    normalized_time: frame.normalized_time,
    phase: frame.phase,
    enhancement: frame.enhancement,
    // Prefer the backend's uncapped log10 magnitude and saturation flag;
    // log10 of the displayed value is only a last-resort fallback because
    // that value may already be capped at the reporting ceiling.
    enhancement_log10_raw:
      typeof frame.enhancement_log10_raw === 'number'
        ? frame.enhancement_log10_raw
        : (typeof frame.enhancement === 'number' && frame.enhancement > 0
          ? Math.log10(frame.enhancement)
          : 0),
    enhancement_is_saturated: Boolean(frame.enhancement_is_saturated),
    enhancement_breakdown: frame.enhancement_breakdown || {},
    proton_distribution: frame.proton_distribution || {},
    radius_um: frame.radius_um,
    radius_factor: frame.conditions?.radius_factor,
    temperature_k: frame.temperature_k,
    pressure_bar: frame.pressure_bar,
    electric_field_v_m: frame.electric_field_v_m,
    electrolyte_multiplier: frame.enhancement_breakdown?.electrolyte || 1,
    reaction_id: frame.reaction_id || null,
  }));

  const spacetime_sample_buffer = buildSpacetimeSampleBuffer(timeline, {
    source: 'bubble_lattice_stream',
  });

  // Stream frames carry each row's screening saturation cell (applied factor
  // and physical status) but not the peak provenance record. Surface the peak
  // frame's cell so the preview reports omitted vs applied screening.
  const peakScreeningCell = peakFrame.enhancement_breakdown?.saturation?.mechanisms?.screening;

  const lastIndex = frames.length - 1;
  return {
    source: 'bubble_lattice_stream',
    peak_conditions: {
      temperature_k: peakFrame.temperature_k,
      electric_field_v_m: peakFrame.electric_field_v_m,
      enhancement_factor: peakFrame.enhancement,
      enhancement_breakdown: peakFrame.enhancement_breakdown || {},
    },
    proton_phases: peakFrame.proton_distribution || latest.proton_distribution || {},
    enhancement_timeline: timeline,
    spacetime_sample_buffer,
    collapse_results: {
      min_radius_um: minRadiusPositive?.value
        ?? Math.min(...frames.map((f) => Number(f.radius_um) || Infinity)),
      max_temperature_k: maxTemperature?.value
        ?? Math.max(...frames.map((f) => Number(f.temperature_k) || 0)),
      max_pressure_bar: maxPressure?.value
        ?? Math.max(...frames.map((f) => Number(f.pressure_bar) || 0)),
      ...(peakScreeningCell
        ? {
          mechanism_provenance: {
            screening: {
              physical_status: peakScreeningCell.physical_status ?? null,
              physical_enhancement: peakScreeningCell.entered_product
                ? peakScreeningCell.applied_value ?? null
                : null,
              accuracy_licensed: peakScreeningCell.physical_status !== 'omitted_not_licensed',
              approximation_license: peakScreeningCell.physical_status === 'omitted_not_licensed'
                ? 'approximation_not_licensed'
                : 'licensed',
              provenance_source: 'stream_frame_saturation_cell',
            },
          },
        }
        : {}),
    },
    stream_preview: {
      label: 'Analytic envelope · live stream preview',
      frame_count: frames.length,
      timeline_row_count: timeline.length,
      peak_enhancement: extremaWithTime(peakEnhancement),
      last_frame_enhancement: {
        frame_index: lastIndex,
        normalized_time: latest.normalized_time ?? null,
        value: latest.enhancement ?? null,
      },
      min_radius_um: extremaWithTime(minRadiusPositive),
      max_temperature_k: extremaWithTime(maxTemperature),
      max_pressure_bar: extremaWithTime(maxPressure),
    },
    validation: { route_mode: 'bubble_lattice_stream', contradiction: false },
  };
}
