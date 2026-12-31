import React from 'react';
import { render, screen } from '../../tests/test-utils';
import PressureIdentificationPanel from './PressureIdentificationPanel';

const TRACE = {
  min_radius_sample_index: 1,
  gas_law_pa: [115885, 265824.05],
  reporting_proxy_pa: [101325, 232425.44],
};

const FIELDS = {
  static_absolute: { solver_pa: 101325 },
  acoustic_amplitude: { pa: 150000 },
  internal_gas: { initial_pa: 115885 },
  vapor: {
    value_pa: null,
    status: 'solvent_isotope_not_modelled:d2o',
    temperature_k: 300,
    reference_source: 'IAPWS-IF97 region 4 (pure H2O); NIST steam tables agree',
  },
  phase: { classification: 'unknown' },
  fluid_properties_used: {
    fluid_density_kg_m3: 998,
    dynamic_viscosity_pa_s: 0.001,
    surface_tension_n_m: 0.072,
    gas_type: 'deuterium',
  },
};

describe('PressureIdentificationPanel', () => {
  test('names the reporting proxy and the solver gas law', () => {
    render(<PressureIdentificationPanel simulationData={{}} />);
    expect(screen.getByTestId('reporting-proxy-explanation')).toHaveTextContent(
      /not the solver gas-law pressure/i,
    );
    expect(screen.getByTestId('gas-law-explanation')).toHaveTextContent(
      /not the enhancement input/i,
    );
    expect(screen.getByTestId('enhancement-pressure-choice-note')).toHaveTextContent(
      /lenr-enhancement-pressure-choice-v1/i,
    );
    expect(screen.getByTestId('enhancement-pressure-choice-active')).toHaveTextContent(
      /Reporting-proxy pressure/i,
    );
    expect(screen.queryByTestId('pressure-fields-block')).not.toBeInTheDocument();
  });

  test('surfaces an opt-in gas_law enhancement pressure choice', () => {
    render(
      <PressureIdentificationPanel
        simulationData={{
          enhancement_pressure_choice: {
            schema: 'lenr-enhancement-pressure-choice-v1',
            active: 'gas_law',
            default: 'reporting_proxy',
          },
        }}
      />,
    );
    expect(screen.getByTestId('enhancement-pressure-choice-active')).toHaveTextContent(
      /Solver gas-law pressure/i,
    );
  });

  test('shows gas-law and reporting-proxy samples from the retained grid', () => {
    render(
      <PressureIdentificationPanel
        simulationData={{ pressure_trace: TRACE }}
      />,
    );
    expect(screen.getByTestId('gas-law-peak')).toHaveTextContent('265,824.05 Pa');
    expect(screen.getByTestId('reporting-proxy-peak')).toHaveTextContent('232,425.44 Pa');
    expect(screen.getByTestId('gas-law-at-minimum')).toHaveTextContent('265,824.05 Pa');
    expect(screen.getByTestId('reporting-proxy-at-minimum')).toHaveTextContent(
      '2.324 bar · gas 2.658 bar',
    );
    expect(screen.getByTestId('proxy-at-minimum-pa')).toHaveTextContent('232,425.44 Pa');
  });

  test('surfaces pressure_fields without summing them', () => {
    render(
      <PressureIdentificationPanel
        simulationData={{ pressure_fields: FIELDS }}
      />,
    );
    expect(screen.getByTestId('pressure-fields-block')).toHaveTextContent(/not summed/i);
    expect(screen.getByTestId('pressure-fields-static')).toHaveTextContent('101,325 Pa');
    expect(screen.getByTestId('pressure-fields-acoustic')).toHaveTextContent('150,000 Pa');
    expect(screen.getByTestId('pressure-fields-gas')).toHaveTextContent('115,885 Pa');
    expect(screen.getByTestId('pressure-fields-vapor')).toHaveTextContent(
      /not modelled \(solvent_isotope_not_modelled:d2o\)/i,
    );
    expect(screen.getByTestId('pressure-fields-phase')).toHaveTextContent('unknown');
    expect(screen.getByTestId('pressure-fields-fluid-density')).toHaveTextContent('998 kg/m³');
    expect(screen.getByTestId('pressure-fields-fluid-viscosity')).toHaveTextContent('0.001 Pa·s');
    expect(screen.getByTestId('pressure-fields-fluid-tension')).toHaveTextContent('0.072 N/m');
    expect(screen.getByTestId('pressure-fields-gas-fill')).toHaveTextContent('deuterium');
    expect(screen.getByTestId('pressure-fields-fluid-table')).toHaveTextContent(/Vapor-pressure reference/);
    expect(screen.getByTestId('pressure-fields-fluid-table')).toHaveTextContent(/IAPWS-IF97/);
    expect(screen.getByTestId('pressure-fields-fluid-temperature')).toHaveTextContent('300 K');
    expect(screen.getByTestId('solvent-tag-not-isotope')).toHaveTextContent(
      /solvent tag alone is not an isotope comparison/i,
    );
  });
});
