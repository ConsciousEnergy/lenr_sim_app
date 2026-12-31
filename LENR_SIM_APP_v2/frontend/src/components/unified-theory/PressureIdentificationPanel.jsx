import React from 'react';
import PropTypes from 'prop-types';
import { Box, Typography } from '@mui/material';
import {
  ENHANCEMENT_PRESSURE_CHOICE_LABEL,
  ENHANCEMENT_PRESSURE_CHOICE_NOTE,
  GAS_LAW_AT_MINIMUM_LABEL,
  GAS_LAW_EXPLANATION,
  GAS_LAW_PEAK_LABEL,
  PRESSURE_FIELDS_NOTE,
  PROXY_AT_MINIMUM_LABEL,
  REPORTING_PROXY_EXPLANATION,
  REPORTING_PROXY_SERIES_NAME,
  formatPa,
  formatProxyMinimumPairLabel,
  peakFinite,
  sampleAtIndex,
} from '../../utils/pressureReportingLabels';
import { formatEnhancementPressureChoiceLabel } from '../../utils/routeModeDisplay';

function FieldLine({ label, value, testId }) {
  return (
    <Typography variant="body2" data-testid={testId}>
      {label}: <strong>{value}</strong>
    </Typography>
  );
}

FieldLine.propTypes = {
  label: PropTypes.string.isRequired,
  value: PropTypes.string.isRequired,
  testId: PropTypes.string,
};

/**
 * Names the pressure already shown, and surfaces pressure_fields / pressure_trace
 * when the run carries them. Does not feed any new series into enhancement.
 */
export default function PressureIdentificationPanel({ simulationData }) {
  const fields = simulationData?.pressure_fields;
  const hasFields = fields && typeof fields === 'object' && Object.keys(fields).length > 0;
  const trace = simulationData?.pressure_trace;
  const minIndex = trace?.min_radius_sample_index;
  const gasPeak = peakFinite(trace?.gas_law_pa);
  const proxyPeakPa = peakFinite(trace?.reporting_proxy_pa);
  const gasAtMin = sampleAtIndex(trace?.gas_law_pa, minIndex);
  const proxyAtMin = sampleAtIndex(trace?.reporting_proxy_pa, minIndex);
  const choiceBlock = simulationData?.enhancement_pressure_choice;
  const activeChoice = choiceBlock?.active
    || simulationData?.peak_conditions?.enhancement_pressure_choice
    || 'reporting_proxy';

  return (
    <Box sx={{ mt: 1.5 }} data-testid="pressure-identification-panel">
      <Typography variant="caption" color="text.secondary" display="block" data-testid="reporting-proxy-explanation">
        {REPORTING_PROXY_EXPLANATION}
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.5 }} data-testid="gas-law-explanation">
        {GAS_LAW_EXPLANATION}
      </Typography>
      <Typography
        variant="caption"
        color="text.secondary"
        display="block"
        sx={{ mt: 0.5 }}
        data-testid="enhancement-pressure-choice-note"
      >
        {ENHANCEMENT_PRESSURE_CHOICE_NOTE}
      </Typography>
      <Typography
        variant="body2"
        sx={{ mt: 0.5 }}
        data-testid="enhancement-pressure-choice-active"
      >
        {ENHANCEMENT_PRESSURE_CHOICE_LABEL}: <strong>{formatEnhancementPressureChoiceLabel(activeChoice)}</strong>
      </Typography>

      {gasPeak != null && (
        <Box sx={{ mt: 1, display: 'grid', gap: 0.5 }}>
          <FieldLine
            label={GAS_LAW_PEAK_LABEL}
            value={formatPa(gasPeak)}
            testId="gas-law-peak"
          />
          <FieldLine
            label={`${REPORTING_PROXY_SERIES_NAME} peak on the retained grid`}
            value={formatPa(proxyPeakPa)}
            testId="reporting-proxy-peak"
          />
          <FieldLine
            label="Proxy / gas at fitted minimum"
            value={formatProxyMinimumPairLabel(proxyAtMin, gasAtMin)}
            testId="reporting-proxy-at-minimum"
          />
          <FieldLine
            label={GAS_LAW_AT_MINIMUM_LABEL}
            value={formatPa(gasAtMin)}
            testId="gas-law-at-minimum"
          />
          <FieldLine
            label={PROXY_AT_MINIMUM_LABEL}
            value={formatPa(proxyAtMin)}
            testId="proxy-at-minimum-pa"
          />
        </Box>
      )}

      {hasFields && (
        <Box sx={{ mt: 1.5 }} data-testid="pressure-fields-block">
          <Typography variant="subtitle2">Run-level pressures</Typography>
          <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 0.5 }}>
            {PRESSURE_FIELDS_NOTE}
          </Typography>
          <Box sx={{ display: 'grid', gap: 0.5 }}>
            <FieldLine
              label="Static absolute pressure"
              value={formatPa(fields.static_absolute?.solver_pa)}
              testId="pressure-fields-static"
            />
            <FieldLine
              label="Acoustic amplitude"
              value={formatPa(fields.acoustic_amplitude?.pa)}
              testId="pressure-fields-acoustic"
            />
            <FieldLine
              label="Initial internal gas pressure"
              value={formatPa(fields.internal_gas?.initial_pa)}
              testId="pressure-fields-gas"
            />
            <FieldLine
              label="Vapor pressure"
              value={
                fields.vapor?.value_pa == null
                  ? `not modelled (${fields.vapor?.status || 'unspecified'})`
                  : formatPa(fields.vapor.value_pa)
              }
              testId="pressure-fields-vapor"
            />
            <FieldLine
              label="ODE fluid density"
              value={
                fields.fluid_properties_used?.fluid_density_kg_m3 == null
                  ? 'unspecified'
                  : `${fields.fluid_properties_used.fluid_density_kg_m3} kg/m³`
              }
              testId="pressure-fields-fluid-density"
            />
            <FieldLine
              label="ODE dynamic viscosity"
              value={
                fields.fluid_properties_used?.dynamic_viscosity_pa_s == null
                  ? 'unspecified'
                  : `${fields.fluid_properties_used.dynamic_viscosity_pa_s} Pa·s`
              }
              testId="pressure-fields-fluid-viscosity"
            />
            <FieldLine
              label="ODE surface tension"
              value={
                fields.fluid_properties_used?.surface_tension_n_m == null
                  ? 'unspecified'
                  : `${fields.fluid_properties_used.surface_tension_n_m} N/m`
              }
              testId="pressure-fields-fluid-tension"
            />
            <FieldLine
              label="ODE gas fill"
              value={fields.fluid_properties_used?.gas_type || 'unspecified'}
              testId="pressure-fields-gas-fill"
            />
            <FieldLine
              label="Vapor-pressure reference"
              value={fields.vapor?.reference_source || 'unspecified'}
              testId="pressure-fields-fluid-table"
            />
            <FieldLine
              label="Fluid-property temperature"
              value={
                fields.vapor?.temperature_k == null
                  ? 'unspecified'
                  : `${fields.vapor.temperature_k} K`
              }
              testId="pressure-fields-fluid-temperature"
            />
            <Typography variant="caption" color="text.secondary" display="block" data-testid="solvent-tag-not-isotope">
              A solvent tag alone is not an isotope comparison. The table actually used is named above.
            </Typography>
            <FieldLine
              label="Phase"
              value={fields.phase?.classification || 'unknown'}
              testId="pressure-fields-phase"
            />
          </Box>
        </Box>
      )}
    </Box>
  );
}

PressureIdentificationPanel.propTypes = {
  simulationData: PropTypes.object,
};
