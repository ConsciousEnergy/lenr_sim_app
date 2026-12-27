import {
  formatCsvCell,
  parseCsvRow,
  parseCsvTable,
} from './csvFormat';
import { buildTimelineCsv, TIMELINE_CSV_HEADERS } from './timelineCsvExport';

describe('csvFormat', () => {
  test('quotes comma-bearing reaction identifiers', () => {
    expect(formatCsvCell('D(d,n)He3')).toBe('"D(d,n)He3"');
    expect(formatCsvCell('plain')).toBe('plain');
    expect(formatCsvCell('say "hello"')).toBe('"say ""hello"""');
  });

  test('parseCsvRow round-trips quoted fields', () => {
    const row = '0.5000,EXPANSION,1.0000,,,,,,,,,,,,,,"D(d,n)He3"';
    expect(parseCsvRow(row).at(-1)).toBe('D(d,n)He3');
  });

  test('summary CSV round-trips through the independent parser', () => {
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
          {
            normalized_time: 0.5,
            phase: 'COLLAPSE',
            enhancement: 5,
            radius_um: 1,
            reaction_id: 'D(d,n)He3',
          },
        ],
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
      systemName: 'pd_d',
      generatedAt: '2026-12-17T00:00:00.000Z',
      runId: 'run-csv-roundtrip',
    });

    const { headers, rows } = parseCsvTable(csv);
    expect(headers).toEqual(TIMELINE_CSV_HEADERS);
    expect(rows).toHaveLength(2);
    expect(headers).toHaveLength(TIMELINE_CSV_HEADERS.length);
    rows.forEach((row) => expect(row).toHaveLength(TIMELINE_CSV_HEADERS.length));
    expect(headers.slice(0, 5)).toEqual([
      'time_s',
      'normalized_time',
      'sample_index',
      'event_id',
      'sample_source',
    ]);
    expect(rows[0].at(-1)).toBe('D(d,n)He3');
    expect(rows[1].at(-1)).toBe('D(d,n)He3');
  });
});