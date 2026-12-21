import React, { useState } from 'react';
import { Link as RouterLink } from 'react-router-dom';
import { Alert, Box, Button, Stack, Typography } from '@mui/material';
import ClaimTierChip from '../analytics/ClaimTierChip';
import ResearchGuideChoices from './ResearchGuideChoices';
import {
  COMPARISON_PRESSURES,
  DEFAULT_COMPARISON_PRESSURE,
  REFERENCE_PRESSURE,
  buildCurveCsv,
  downloadTextFile,
  exampleAt,
  exampleMinimum,
  unifiedSharePath,
} from './researchGuide';

function RadiusTrace({ pressure }) {
  const reference = exampleAt(REFERENCE_PRESSURE);
  const comparison = exampleAt(pressure);
  const x = (t) => 38 + 4.42 * t;
  const y = (r) => 188 - 6.75 * r;

  return (
    <Box
      component="figure"
      sx={{ m: 0, p: 2, borderRadius: 2, bgcolor: 'grey.900', color: 'grey.100' }}
    >
      <Typography component="figcaption" variant="subtitle2" sx={{ mb: 1 }}>
        Saved model radius (µm) — not a laboratory measurement
      </Typography>
      <Box
        component="svg"
        viewBox="0 0 500 224"
        role="img"
        aria-label={`Radius over 100 microseconds. Dashed reference at 0.8 bar and solid comparison at ${pressure} bar. Dots mark minima.`}
        sx={{ width: '100%', display: 'block' }}
      >
        {[0, 8, 16, 24].map((value) => (
          <g key={value}>
            <line x1="38" x2="480" y1={y(value)} y2={y(value)} stroke="#345264" />
            <text x="30" y={y(value) + 5} textAnchor="end" fill="#cee2ee" fontSize="14">
              {value}
            </text>
          </g>
        ))}
        {[0, 25, 50, 75, 100].map((time) => (
          <text key={time} x={x(time)} y="212" textAnchor="middle" fill="#cee2ee" fontSize="14">
            {time}
          </text>
        ))}
        {[reference, comparison].map((run, index) => (
          <g key={index === 0 ? 'ref' : pressure}>
            <polyline
              fill="none"
              stroke={index ? '#58ead6' : '#ffd18c'}
              strokeWidth="2.5"
              strokeDasharray={index ? undefined : '6 4'}
              points={run.samples.map(([t, r]) => `${x(t).toFixed(3)},${y(r).toFixed(3)}`).join(' ')}
            />
            <circle
              cx={x(run.samples[run.min][0])}
              cy={y(run.samples[run.min][1])}
              r="5.2"
              fill={index ? '#58ead6' : '#ffd18c'}
              stroke="#082031"
              strokeWidth="1.5"
            />
          </g>
        ))}
      </Box>
      <Typography variant="caption" display="block" textAlign="center" sx={{ mt: 0.5 }}>
        Elapsed time (µs)
      </Typography>
      <Stack direction="row" spacing={2} justifyContent="center" sx={{ mt: 1 }}>
        <Typography variant="caption">0.8 bar reference</Typography>
        <Typography variant="caption">{pressure} bar</Typography>
      </Stack>
    </Box>
  );
}

export default function ResearchGuideBubble() {
  const [pressure, setPressure] = useState(DEFAULT_COMPARISON_PRESSURE);
  const testMin = exampleMinimum(pressure);
  const refMin = exampleMinimum(REFERENCE_PRESSURE);
  const deltaPct = Math.abs(100 * (testMin.radiusUm / refMin.radiusUm - 1)).toFixed(1);
  const relation = testMin.radiusUm < refMin.radiusUm ? 'smaller' : 'larger';

  return (
    <Box data-testid="research-guide-bubble">
      <Typography variant="overline" color="primary">Saved model examples</Typography>
      <Typography variant="h6" component="h3" sx={{ fontWeight: 700 }}>
        How does pressure change a bubble’s collapse?
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>
        Testable question: does the smallest radius occur at the predicted time?
        These saved curves are model output, not laboratory measurements.
      </Typography>
      <ResearchGuideChoices
        label="Acoustic drive amplitude"
        value={pressure}
        onChange={setPressure}
        options={COMPARISON_PRESSURES.map((key) => ({ value: key, label: `${key} bar` }))}
      />
      <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
        <ClaimTierChip tier="speculative_exploratory" testId="research-guide-bubble-claim-tier" />
      </Stack>
      <Box role="status" aria-live="polite" data-testid="research-guide-bubble-status" sx={{ mb: 2 }}>
        <Typography variant="subtitle1" sx={{ fontWeight: 700 }}>
          {testMin.radiusUm.toFixed(2)} µm at {testMin.timeUs.toFixed(2)} µs
        </Typography>
        <Typography variant="body2" color="text.secondary">
          The smallest radius is {deltaPct}% {relation} than the 0.8 bar reference
          ({refMin.radiusUm.toFixed(2)} µm at {refMin.timeUs.toFixed(2)} µs).
          Model output, not a laboratory measurement.
        </Typography>
      </Box>
      <RadiusTrace pressure={pressure} />
      <Alert severity="info" sx={{ mt: 2 }}>
        Compare radius and timing with calibrated images. The dots mark the minimum
        across two cycles, which can fall in different cycles. At 0.9 bar the selected
        minimum is in the second period, so the gap from the 0.8 bar reference is not
        a phase shift of the same collapse event. Bubble motion alone cannot establish fusion.
      </Alert>
      <Typography variant="body2" color="text.secondary" sx={{ mt: 1.5 }}>
        These mild-drive examples (0.6–1.0 bar) are saved model runs. The full simulator
        still opens Palladium-Deuterium at the 1.5 bar default. The 1.0 bar example is
        marginal for liquid compressibility.
      </Typography>
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1.5} sx={{ mt: 2 }}>
        <Button component={RouterLink} to={unifiedSharePath(pressure)} variant="contained">
          Open {pressure} bar in simulator
        </Button>
        <Button
          variant="outlined"
          onClick={() => downloadTextFile(
            `bubble-0.8-vs-${pressure}-bar.csv`,
            buildCurveCsv(pressure),
            'text/csv;charset=utf-8',
          )}
        >
          Download both curves (CSV)
        </Button>
      </Stack>
    </Box>
  );
}
