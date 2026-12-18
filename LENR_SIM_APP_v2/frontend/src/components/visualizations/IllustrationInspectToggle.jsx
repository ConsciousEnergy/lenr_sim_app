import React from 'react';
import PropTypes from 'prop-types';
import { ToggleButton, ToggleButtonGroup, Tooltip } from '@mui/material';
import {
  VIZ_PRESENTATION_LABELS,
  VIZ_PRESENTATION_MODES,
} from '../../utils/vizPresentationMode';

export default function IllustrationInspectToggle({ mode, onChange, disabled }) {
  return (
    <ToggleButtonGroup
      exclusive
      size="small"
      value={mode}
      onChange={(_event, next) => {
        if (next) onChange(next);
      }}
      aria-label="Visualization presentation mode"
      data-testid="viz-presentation-toggle"
      disabled={disabled}
    >
      <ToggleButton
        value={VIZ_PRESENTATION_MODES.illustration}
        data-testid="viz-presentation-illustration"
      >
        <Tooltip title="Keeps illustrative effects; bubble and lattice scales stay independent.">
          <span>{VIZ_PRESENTATION_LABELS.illustration}</span>
        </Tooltip>
      </ToggleButton>
      <ToggleButton
        value={VIZ_PRESENTATION_MODES.inspect}
        data-testid="viz-presentation-inspect"
      >
        <Tooltip title="Fixed FOV ruler, absolute time, signed speed, and subpixel warning on stored samples.">
          <span>{VIZ_PRESENTATION_LABELS.inspect}</span>
        </Tooltip>
      </ToggleButton>
    </ToggleButtonGroup>
  );
}

IllustrationInspectToggle.propTypes = {
  mode: PropTypes.oneOf(Object.values(VIZ_PRESENTATION_MODES)).isRequired,
  onChange: PropTypes.func.isRequired,
  disabled: PropTypes.bool,
};

IllustrationInspectToggle.defaultProps = {
  disabled: false,
};