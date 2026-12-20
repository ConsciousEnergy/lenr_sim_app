import React from 'react';
import { fireEvent, render, screen } from '../../tests/test-utils';
import MetricReplay from './MetricReplay';
import { PhysicalClockProvider } from '../../contexts/PhysicalClockContext';
import { VIZ_PRESENTATION_MODES } from '../../utils/vizPresentationMode';

function renderInspector(ui, { simulationData = RUN, parameters = { frequency: 20 } } = {}) {
  return render(
    <PhysicalClockProvider simulationData={simulationData} parameters={parameters}>
      {ui}
    </PhysicalClockProvider>,
  );
}

const RUN = {
  collapse_trajectory: {
    time_s: [0, 1.2064007e-5, 2.5e-5],
    radius_um: [10, 8.205203, 11.2],
    wall_velocity_m_s: [-1.2, 0, 4.1],
    min_radius_sample_index: 1,
    sample_count: 3,
  },
  pressure_trace: {
    schema: 'lenr-pressure-trace-v1',
    sample_count: 3,
    min_radius_sample_index: 1,
    time_s: [0, 1.2064007e-5, 2.5e-5],
    radius_um: [10, 8.205203, 11.2],
    gas_law_pa: [115885, 265824.05, 140000],
    reporting_proxy_raw_pa: [101325, 232425.44, 90000],
    reporting_proxy_pa: [101325, 232425.44, 90000],
    far_field_pa: [101325, 251325, 80000],
    surface_pa: [14560, 17744, 13000],
    viscous_pa: [0, 0, -12.3],
    electric_pa: [44270.94, 97780, 30000],
    net_drive_pa: [44270.94, 94649.34, 20000],
    gas_over_proxy_raw: [1.1437, 1.1437, 1.2],
  },
  schedule_provenance: {
    frequency_hz: 20000,
    phase_names_are_motion_labels: false,
  },
};

describe('MetricReplay physical inspector', () => {
  test('asks for a run when no retained grid is present', () => {
    renderInspector(<MetricReplay simulationData={null} parameters={{ frequency: 20 }} />, {
      simulationData: null,
    });
    expect(screen.getByTestId('physical-inspector-empty')).toBeInTheDocument();
  });

  test('points Inspect at the resolved readout already on Results', () => {
    const withResolved = {
      ...RUN,
      collapse_results: {
        collapse_extrema_readout: {
          production: { min_radius_m: { value: 8.205203e-6, value_um: 8.205203 } },
          resolved: { min_radius_m: { value: 7.653e-8, value_um: 0.07653 } },
        },
      },
    };
    renderInspector(
      <MetricReplay simulationData={withResolved} parameters={{ frequency: 20 }} />,
      { simulationData: withResolved },
    );
    expect(screen.getByTestId('inspect-resolved-readout-pointer')).toHaveTextContent(
      /resolved-integrator readout is on Results/,
    );
    expect(screen.getByTestId('inspect-resolved-readout-pointer')).toHaveTextContent('0.077 μm');
    expect(screen.getByTestId('physical-inspector-radius')).toHaveTextContent('8.205203 µm');
  });

  test('loads the fitted minimum by default and flags disagreements on other samples', () => {
    renderInspector(<MetricReplay simulationData={RUN} parameters={{ frequency: 20 }} />);
    expect(screen.getByTestId('physical-inspector-index')).toHaveTextContent('1 of 2');
    expect(screen.getByTestId('physical-inspector-radius')).toHaveTextContent('8.205203 µm');
    expect(screen.getByTestId('physical-inspector-time')).toHaveTextContent('12.064007 µs');
    expect(screen.getByTestId('physical-inspector-phase')).toHaveTextContent('MINIMUM');
    expect(screen.getByTestId('physical-inspector-fitted-min')).toBeInTheDocument();
    fireEvent.click(screen.getByTestId('physical-inspector-prev'));
    expect(screen.getByTestId('physical-inspector-velocity')).toHaveTextContent('-1.200000 m/s (inward)');
    expect(screen.getByTestId('physical-inspector-phase')).toHaveTextContent('EXPANSION');
    expect(screen.getByTestId('physical-inspector-disagreement')).toHaveTextContent(/inward/i);
    expect(screen.getByTestId('physical-inspector-gas_law_pa')).toHaveTextContent('115,885 Pa');
    expect(screen.getByTestId('physical-inspector-reporting_proxy_pa')).toHaveTextContent('101,325 Pa');
  });

  test('returns to the fitted minimum from another sample', () => {
    renderInspector(<MetricReplay simulationData={RUN} parameters={{ frequency: 20 }} />);
    fireEvent.click(screen.getByTestId('physical-inspector-next'));
    expect(screen.getByTestId('physical-inspector-index')).toHaveTextContent('2 of 2');
    fireEvent.click(screen.getByTestId('physical-inspector-min'));
    expect(screen.getByTestId('physical-inspector-radius')).toHaveTextContent('8.205203 µm');
    expect(screen.getByTestId('physical-inspector-gas_law_pa')).toHaveTextContent('265,824.05 Pa');
    expect(screen.getByTestId('physical-inspector-reporting_proxy_pa')).toHaveTextContent('232,425.44 Pa');
  });

  test('labels time-uniform interpolation between stored samples', () => {
    renderInspector(<MetricReplay simulationData={RUN} parameters={{ frequency: 20 }} />);
    const slider = screen.getByTestId('physical-inspector-time-slider').querySelector('input');
    fireEvent.change(slider, { target: { value: '0.2' } });
    expect(screen.getByTestId('physical-inspector-interpolation')).toHaveTextContent(
      /Time-uniform interpolation between stored samples/,
    );
    expect(screen.getByTestId('physical-inspector-index')).toHaveTextContent('interpolated');
  });

  test('hides orthographic panel in illustration mode', () => {
    renderInspector(
      <MetricReplay
        simulationData={RUN}
        parameters={{ frequency: 20 }}
        presentationMode={VIZ_PRESENTATION_MODES.illustration}
      />,
    );
    expect(screen.queryByTestId('physical-inspector-ortho')).not.toBeInTheDocument();
    expect(screen.queryByTestId('physical-clock-inspect-readout')).not.toBeInTheDocument();
  });

  test('shows an orthographic scale panel with shared ruler and numeric radius', () => {
    renderInspector(<MetricReplay simulationData={RUN} parameters={{ frequency: 20 }} />);
    expect(screen.getByTestId('physical-inspector-quantitative-lead')).toBeInTheDocument();
    expect(screen.getByTestId('physical-inspector-ortho')).toBeInTheDocument();
    expect(screen.getByTestId('physical-inspector-ortho-radius')).toHaveTextContent('8.205203 µm');
    expect(screen.getByTestId('physical-inspector-ortho-scale')).toHaveTextContent(/µm\/CSS-px/);
    expect(screen.getByTestId('physical-inspector-ortho-ruler-label')).toHaveTextContent(/Shared ruler/);
    expect(screen.queryByTestId('physical-inspector-subpixel-warning')).not.toBeInTheDocument();
  });

  test('warns when projected diameter falls below one CSS pixel and keeps radius visible', () => {
    const tiny = {
      ...RUN,
      collapse_trajectory: {
        ...RUN.collapse_trajectory,
        radius_um: [150, 0.1, 120],
        time_s: [0, 1e-5, 2e-5],
        wall_velocity_m_s: [0, 0, 1],
        min_radius_sample_index: 1,
      },
      pressure_trace: {
        ...RUN.pressure_trace,
        radius_um: [150, 0.1, 120],
        time_s: [0, 1e-5, 2e-5],
      },
    };
    // Force a known CSS size so ResizeObserver is not required for the worked example.
    const originalRO = global.ResizeObserver;
    global.ResizeObserver = class {
      constructor(callback) {
        this.callback = callback;
      }
      observe(node) {
        Object.defineProperty(node, 'clientWidth', { configurable: true, value: 240 });
        Object.defineProperty(node, 'clientHeight', { configurable: true, value: 240 });
        this.callback([{ contentRect: { width: 240, height: 240 } }]);
      }
      disconnect() {}
      unobserve() {}
    };

    renderInspector(<MetricReplay simulationData={tiny} parameters={{ frequency: 20 }} />, {
      simulationData: tiny,
    });
    fireEvent.click(screen.getByTestId('physical-inspector-min'));
    expect(screen.getByTestId('physical-inspector-radius')).toHaveTextContent('0.100000 µm');
    expect(screen.getByTestId('physical-inspector-ortho-radius')).toHaveTextContent('0.100000 µm');
    expect(screen.getByTestId('physical-inspector-subpixel-warning')).toHaveTextContent(
      /below one CSS pixel/i,
    );
    expect(screen.getByTestId('physical-inspector-ortho-scale')).toHaveTextContent(/0\.123/);

    global.ResizeObserver = originalRO;
  });
});
