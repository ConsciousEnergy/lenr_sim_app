import { test, expect } from './fixtures.js';
import { buildTimelineCsv, TIMELINE_CSV_HEADERS } from '../../src/utils/timelineCsvExport.js';
import { parseCsvTable } from '../../src/utils/csvFormat.js';

test.describe('Review 07 data contract', () => {
  test('summary CSV quoting survives independent parse (browser download shape)', async () => {
    const csv = buildTimelineCsv({
      simulationData: {
        reaction_spec: {
          loaded_isotope: 'D',
          reaction_id: 'D(d,n)He3',
          rate_status: 'computed',
        },
        enhancement_timeline: [
          {
            normalized_time: 0,
            phase: 'EXPANSION',
            enhancement: 2,
            radius_um: 10,
            reaction_id: 'D(d,n)He3',
          },
        ],
        collapse_results: {
          min_radius_um: 8.2,
          max_temperature_k: 300,
          max_pressure_bar: 2324,
        },
      },
      parameters: {
        hostMaterial: 'palladium',
        reactant: 'deuterium',
        loadingRatio: 0.9,
        temperature: 300,
        drivingPressure: 1.5,
        frequency: 20,
        initialBubbleRadius: 10,
      },
      systemName: 'Pd-D',
      generatedAt: '2026-12-17T00:00:00.000Z',
      runId: 'e2e-r07-03',
    });

    const blob = new Blob([csv], { type: 'text/csv' });
    const roundTripText = await blob.text();
    const { headers, rows } = parseCsvTable(roundTripText);
    expect(headers).toEqual(TIMELINE_CSV_HEADERS);
    expect(rows).toHaveLength(1);
    expect(rows[0]).toHaveLength(TIMELINE_CSV_HEADERS.length);
    expect(rows[0].at(-1)).toBe('D(d,n)He3');
  });
});