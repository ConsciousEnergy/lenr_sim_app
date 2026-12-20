import React from 'react';
import { ToggleButton, ToggleButtonGroup } from '@mui/material';

export default function ResearchGuideChoices({ label, value, onChange, options }) {
  return (
    <ToggleButtonGroup
      exclusive
      size="small"
      value={value}
      onChange={(_, next) => {
        if (next != null) onChange(next);
      }}
      aria-label={label}
      sx={{ flexWrap: 'wrap', mb: 1.5 }}
    >
      {options.map((option) => (
        <ToggleButton key={String(option.value)} value={option.value}>
          {option.label}
        </ToggleButton>
      ))}
    </ToggleButtonGroup>
  );
}
