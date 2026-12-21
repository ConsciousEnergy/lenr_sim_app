import React, { useState } from 'react';
import { Link as RouterLink } from 'react-router-dom';
import { Box, Button, Stack, Typography } from '@mui/material';
import ClaimTierChip from '../analytics/ClaimTierChip';
import ResearchGuideChoices from './ResearchGuideChoices';
import {
  DEPOSITED_FRACTIONS,
  HEAT_BUDGET_WATTS,
  HYPOTHETICAL_EVENT_MEV,
  MILES_LITERATURE_PEAK_W,
  formatRequiredRateBillions,
  requiredEventRatePerSecond,
} from './researchGuide';

export default function ResearchGuideHeat() {
  const [fraction, setFraction] = useState('');
  const chosen = fraction === '' ? null : Number(fraction);
  const rate = requiredEventRatePerSecond(chosen);
  const billions = formatRequiredRateBillions(rate);

  return (
    <Box data-testid="research-guide-heat">
      <Typography variant="overline" color="primary">Conditional calculation</Typography>
      <Typography variant="h6" component="h3" sx={{ fontWeight: 700 }}>
        What would it take to explain {HEAT_BUDGET_WATTS} watt of heat?
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>
        Testable question: does the heat residual exceed the uncertainty of the energy
        balance? Suppose each hypothetical event releases {HYPOTHETICAL_EVENT_MEV} MeV
        (model assumption). Choose the fraction that would become heat. This {HEAT_BUDGET_WATTS} W
        budget is a planning number. It is not the Miles literature peak {MILES_LITERATURE_PEAK_W} W.
      </Typography>
      <ResearchGuideChoices
        label="Deposited fraction"
        value={fraction}
        onChange={setFraction}
        options={DEPOSITED_FRACTIONS.map((value) => ({
          value: String(value),
          label: `${value * 100}%`,
        }))}
      />
      <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
        <ClaimTierChip tier="speculative_exploratory" testId="research-guide-heat-claim-tier" />
      </Stack>
      <Box role="status" aria-live="polite" data-testid="research-guide-heat-status">
        {billions ? (
          <>
            <Typography variant="subtitle1" sx={{ fontWeight: 700 }}>
              {billions} billion events per second
            </Typography>
            <Typography variant="body2" color="text.secondary">
              That is the required rate if {chosen * 100}% of the hypothetical event
              energy reaches the calorimeter as heat. It is not a predicted rate and
              not a detected rate. Model output, not a laboratory measurement.
            </Typography>
          </>
        ) : (
          <Typography variant="body2">Choose a fraction to see the required event rate.</Typography>
        )}
      </Box>
      <Button
        component={RouterLink}
        to="/consistency-calculator"
        variant="contained"
        sx={{ mt: 2 }}
      >
        Open full calculator
      </Button>
    </Box>
  );
}
