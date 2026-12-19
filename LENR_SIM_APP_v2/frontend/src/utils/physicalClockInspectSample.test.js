import { resolvePhysicalClock, PHYSICAL_CLOCK_ANCHORS } from './physicalClockSelector';
import { inspectSampleForPhysicalClock } from './physicalClockInspectSample';

const RUN = {
  collapse_trajectory: {
    time_s: [0, 1.2064007e-5],
    radius_um: [10, 8.205203],
    wall_velocity_m_s: [-1.2, 0],
    min_radius_sample_index: 1,
    sample_count: 2,
  },
  pressure_trace: {
    schema: 'lenr-pressure-trace-v1',
    sample_count: 2,
    min_radius_sample_index: 1,
    time_s: [0, 1.2064007e-5],
    radius_um: [10, 8.205203],
    gas_law_pa: [115885, 265824.05],
    reporting_proxy_raw_pa: [101325, 232425.44],
    reporting_proxy_pa: [101325, 232425.44],
    far_field_pa: [101325, 251325],
    surface_pa: [14560, 17744],
    viscous_pa: [0, 0],
    electric_pa: [44270.94, 97780],
    net_drive_pa: [44270.94, 94649.34],
    gas_over_proxy_raw: [1.1437, 1.1437],
  },
  schedule_provenance: { frequency_hz: 20000, phase_names_are_motion_labels: false },
};

describe('inspectSampleForPhysicalClock', () => {
  test('maps fitted minimum to enriched retained sample', () => {
    const resolved = resolvePhysicalClock({
      simulationData: RUN,
      parameters: { frequency: 20 },
      selection: { anchor: PHYSICAL_CLOCK_ANCHORS.fitted_minimum, sampleIndex: 0 },
    });
    const mapped = inspectSampleForPhysicalClock(RUN, { frequency: 20 }, resolved);
    expect(mapped.ok).toBe(true);
    expect(mapped.summaryOnly).toBe(false);
    expect(mapped.sample.radius_um).toBeCloseTo(8.205203, 6);
    expect(mapped.sample.gas_law_pa).toBe(265824.05);
  });
});