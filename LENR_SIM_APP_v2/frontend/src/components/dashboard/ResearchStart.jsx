/**
 * Optional dashboard research guide.
 *
 * Sits after the named-case Unified path. Saved curves, the hypothetical heat
 * budget, and the plan download are labelled model examples / planning prompts.
 */
import React, { useState } from 'react';
import { Paper, ToggleButton, ToggleButtonGroup, Typography } from '@mui/material';
import ResearchGuideBubble from './ResearchGuideBubble';
import ResearchGuideHeat from './ResearchGuideHeat';
import ResearchGuidePlan from './ResearchGuidePlan';

const GUIDE_TABS = [
  { id: 'bubble-motion', label: 'Bubble motion' },
  { id: 'heat-balance', label: 'Heat balance' },
  { id: 'experiment-plan', label: 'Experiment plan' },
];

export default function ResearchStart() {
  const [tab, setTab] = useState('bubble-motion');

  return (
    <Paper
      component="section"
      aria-label="Research guide"
      data-testid="dashboard-research-guide"
      sx={{ p: { xs: 2, md: 3 }, mb: 4 }}
    >
      <Typography variant="h5" component="h2" sx={{ fontWeight: 600, mb: 1 }}>
        Research guide
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Ask a testable question, then read a labelled model example. To run a named
        case, use Unified Theory above. Model outputs are not laboratory measurements.
        EQ-OPEN stay OPEN.
      </Typography>
      <ToggleButtonGroup
        exclusive
        value={tab}
        onChange={(_, next) => {
          if (next) setTab(next);
        }}
        aria-label="Research question"
        sx={{ flexWrap: 'wrap', mb: 2 }}
      >
        {GUIDE_TABS.map((item) => (
          <ToggleButton key={item.id} value={item.id}>
            {item.label}
          </ToggleButton>
        ))}
      </ToggleButtonGroup>
      {tab === 'bubble-motion' && <ResearchGuideBubble />}
      {tab === 'heat-balance' && <ResearchGuideHeat />}
      {tab === 'experiment-plan' && <ResearchGuidePlan />}
    </Paper>
  );
}
