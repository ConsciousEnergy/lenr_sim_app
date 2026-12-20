import React, { useMemo, useState } from 'react';
import { Link as RouterLink } from 'react-router-dom';
import { Box, Button, Link, Paper, Stack, Typography } from '@mui/material';
import ResearchGuideChoices from './ResearchGuideChoices';
import { PLAN_TOPICS, buildPlanText, downloadTextFile } from './researchGuide';

export default function ResearchGuidePlan() {
  const [planIndex, setPlanIndex] = useState(0);
  const plan = PLAN_TOPICS[planIndex];
  const steps = useMemo(
    () => [
      { label: 'Record', text: plan.record },
      { label: 'Control', text: plan.control },
      { label: 'Compare', text: plan.compare },
    ],
    [plan],
  );

  return (
    <Box data-testid="research-guide-plan">
      <Typography variant="overline" color="primary">Study design</Typography>
      <Typography variant="h6" component="h3" sx={{ fontWeight: 700 }}>
        What would test the model?
      </Typography>
      <ResearchGuideChoices
        label="Measurement"
        value={planIndex}
        onChange={setPlanIndex}
        options={PLAN_TOPICS.map((item, index) => ({ value: index, label: item.topic }))}
      />
      <Typography
        variant="subtitle1"
        sx={{ fontWeight: 700, mb: 1.5 }}
        data-testid="research-guide-plan-question"
      >
        {plan.question}
      </Typography>
      <Stack spacing={1.5} sx={{ mb: 2 }}>
        {steps.map((step, index) => (
          <Paper key={step.label} variant="outlined" sx={{ p: 1.5 }}>
            <Typography variant="subtitle2">{index + 1} · {step.label}</Typography>
            <Typography variant="body2" color="text.secondary">{step.text}</Typography>
          </Paper>
        ))}
      </Stack>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>
        The download is a planning file. It contains no laboratory results and submits nothing.
      </Typography>
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1.5}>
        <Button
          variant="contained"
          onClick={() => downloadTextFile(
            `research-plan-${plan.id}.txt`,
            buildPlanText(planIndex),
            'text/plain;charset=utf-8',
          )}
        >
          Download plan
        </Button>
        <Button component={RouterLink} to="/lab-experiments" variant="outlined">
          Review experimental criteria
        </Button>
        <Link component={RouterLink} to="/unified-theory?tab=open-questions" sx={{ alignSelf: 'center' }}>
          Open Questions
        </Link>
      </Stack>
    </Box>
  );
}
