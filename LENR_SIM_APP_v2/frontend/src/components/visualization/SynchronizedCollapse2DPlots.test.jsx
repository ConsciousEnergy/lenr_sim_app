import React from 'react';
import { render, screen } from '../../tests/test-utils';
import SynchronizedCollapse2DPlots from './SynchronizedCollapse2DPlots';

const SIM = {
  enhancement_timeline: [
    { normalized_time: 0, radius_um: 10, temperature_k: 300, pressure_bar: 1, enhancement_log10_raw: 0 },
    { normalized_time: 1, radius_um: 8.2, temperature_k: 400, pressure_bar: 2.3, enhancement_log10_raw: 1 },
  ],
};

describe('SynchronizedCollapse2DPlots pressure label', () => {
  test('names the plotted pressure as the reporting proxy', () => {
    render(<SynchronizedCollapse2DPlots simulationData={SIM} cycleFraction={0} />);
    expect(screen.getByText(/Reporting-proxy pressure \(bar\)/i)).toBeInTheDocument();
    expect(screen.getByTestId('viz-webgl-2d-pressure-proxy-note')).toHaveTextContent(
      /not the solver gas-law pressure/i,
    );
    expect(screen.getByTestId('viz-webgl-2d-scrub-readout')).toHaveTextContent(/P_proxy=/);
    expect(screen.queryByText(/^Pressure \(bar\)$/)).not.toBeInTheDocument();
  });
});
