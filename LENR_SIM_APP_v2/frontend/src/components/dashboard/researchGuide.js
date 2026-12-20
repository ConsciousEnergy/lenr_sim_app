/**
 * Dashboard research-guide helpers.
 *
 * Saved curves are frozen model examples, not a live calculation and not a
 * laboratory measurement. Heat arithmetic is a required rate for a hypothetical
 * 1 W budget; it is not a predicted yield and it is not the Miles 0.52 W peak.
 */

import runs from './pressureExamples.json';

export const PRESSURE_EXAMPLES = runs;
export const REFERENCE_PRESSURE = '0.8';
export const COMPARISON_PRESSURES = ['0.6', '0.9', '1.0'];
export const DEFAULT_COMPARISON_PRESSURE = '0.9';

/** Hypothetical planning watt. Distinct from Miles literature peak 0.52 W. */
export const HEAT_BUDGET_WATTS = 1;
export const MILES_LITERATURE_PEAK_W = 0.52;

/** Model assumption matching calculator channel dd_he4_23p85_mev_account. */
export const HYPOTHETICAL_EVENT_MEV = 23.85;
export const JOULES_PER_MEV = 1.602176634e-13;
export const DEPOSITED_FRACTIONS = [0.1, 0.5, 1];

export const PLAN_TOPICS = [
  {
    id: 'bubble-motion',
    topic: 'Bubble motion',
    question: 'Does the smallest radius occur at the predicted time?',
    record:
      'Record calibrated radius versus time and the drive trigger. Include the camera scale, frame exposure, and their uncertainties.',
    control:
      'Use an independent calibration and repeat at the reference drive. Keep the same trigger definition across conditions.',
    compare:
      'Compare radius and timing errors on held-out runs. Report missed minima and unresolved frames.',
  },
  {
    id: 'heat-balance',
    topic: 'Heat balance',
    question: 'Does the heat residual exceed the uncertainty of the energy balance?',
    record:
      'Record synchronized voltage, current, calorimeter output, ambient conditions, and gas losses over a fixed interval.',
    control:
      'Include calibration runs, matched blanks, and a check for drift. Account for stored energy, recombination, and evaporation.',
    compare:
      'Compare the integrated energy residual with the combined uncertainty and the blanks. A residual alone cannot identify a nuclear cause.',
  },
  {
    id: 'particle-counts',
    topic: 'Particle counts',
    question: 'Are counts above the matched background?',
    record:
      'Specify the detector, energy window, efficiency, geometry, live time, and background interval before comparing counts.',
    control:
      'Use matched background and blank runs. Keep the analysis blind to condition and document dead time.',
    compare:
      'Compare counts with a preselected statistical test. Include background uncertainty and report upper limits for null results.',
  },
];

export function exampleAt(pressureKey) {
  return PRESSURE_EXAMPLES[pressureKey] || null;
}

export function exampleMinimum(pressureKey) {
  const run = exampleAt(pressureKey);
  if (!run) return null;
  const [timeUs, radiusUm] = run.samples[run.min];
  return { timeUs, radiusUm, minIndex: run.min };
}

/**
 * Required event rate to explain the hypothetical heat budget.
 * Returns null until a deposited fraction is chosen.
 */
export function requiredEventRatePerSecond(depositedFraction) {
  if (!(depositedFraction > 0 && depositedFraction <= 1)) return null;
  return HEAT_BUDGET_WATTS / (
    depositedFraction * HYPOTHETICAL_EVENT_MEV * 1e6 * 1.602176634e-19
  );
}

export function formatRequiredRateBillions(ratePerSecond) {
  if (ratePerSecond == null) return null;
  return (ratePerSecond / 1e9).toFixed(1);
}

export function unifiedSharePath(pressureKey) {
  const params = new URLSearchParams({
    system: 'pd_d',
    temp: '300',
    loading: '0.9',
    pressure: String(pressureKey),
    freq: '20',
    radius: '10',
    cycles: '2',
    rate: 'two_body',
  });
  return `/unified-theory?${params.toString()}`;
}

export function buildCurveCsv(pressureKey) {
  const header = 'drive_bar,time_us,radius_um,is_minimum,source,note';
  const rows = [REFERENCE_PRESSURE, pressureKey].flatMap((key) => {
    const run = exampleAt(key);
    if (!run) return [];
    return run.samples.map(([timeUs, radiusUm], index) =>
      [
        key,
        timeUs,
        radiusUm,
        index === run.min,
        'model_example',
        'saved_model_example_not_a_laboratory_measurement',
      ].join(','),
    );
  });
  return [header, ...rows].join('\r\n');
}

export function buildPlanText(planIndex) {
  const plan = PLAN_TOPICS[planIndex] || PLAN_TOPICS[0];
  return [
    `LENR-SIM  /  ${plan.topic}`,
    plan.question,
    `Record — ${plan.record}`,
    `Control — ${plan.control}`,
    `Compare — ${plan.compare}`,
    'Primary outcome and units ______',
    'Threshold and uncertainty ______',
    'Run IDs and exclusions ______',
    'These are planning prompts. No data have been assessed. This file contains no laboratory results and submits nothing.',
    'Model outputs in the simulator are not laboratory measurements. EQ-OPEN stay OPEN. lenr_proved stays false.',
  ].join('\n\n');
}

export function downloadTextFile(filename, text, mime) {
  const blob = new Blob([text], { type: mime });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
}
