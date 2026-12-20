import React, { useMemo, useState } from 'react';
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Alert,
  Box,
  Chip,
  Stack,
  Typography,
  useMediaQuery,
  useTheme,
} from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import ErrorBoundary from '../ErrorBoundary';
import {
  isCompactVisualViewport,
  MOBILE_VISUAL_MAX_WIDTH_PX,
} from '../controls/TouchControls';

import IllustrationInspectToggle from '../visualizations/IllustrationInspectToggle';
import MetricReplay from '../visualizations/MetricReplay';
import StaticFccReference from '../visualizations/StaticFccReference';
import {
  INSPECT_PHYSICAL_READOUTS_NOTE,
  INSPECT_SAMPLES_NOTE,
  VIZ_PRESENTATION_MODES,
} from '../../utils/vizPresentationMode';
import PreviewProvenanceBanner from './PreviewProvenanceBanner';
import SimulationSourceBadges from '../visualizations/SimulationSourceBadges';
import { detectWebGL } from '../physics/TscClusterSceneFallback';
import VisualizationSceneCanvas from './VisualizationSceneCanvas';

const DESKTOP_CANVAS_HEIGHT = 550;

function resolveCanvasHeight(isCompact) {
  if (typeof window === 'undefined') {
    return isCompact ? 360 : DESKTOP_CANVAS_HEIGHT;
  }
  if (!isCompact) return DESKTOP_CANVAS_HEIGHT;
  const vhBudget = Math.round(window.innerHeight * 0.5);
  return Math.max(280, Math.min(vhBudget, 420));
}

/**
 * 3D visualization tab. Optionally overlays the latest live-stream frame so
 * the unused bubble-lattice WebSocket finally has a consumer.
 *
 * The bubble-lattice Three.js module is lazy-loaded so the Unified Theory
 * shell (presets, Run, tabs) can paint before the `three` chunk arrives.
 */
export default function VisualizationPanel({
  parameters,
  simulationData,
  streamLatest = null,
  streamStatus = 'idle',
  onPhaseChange,
  onCollapseEvent,
}) {
  const theme = useTheme();
  const isCompact =
    useMediaQuery(`(max-width:${MOBILE_VISUAL_MAX_WIDTH_PX}px)`) || isCompactVisualViewport();
  const canvasHeight = useMemo(() => resolveCanvasHeight(isCompact), [isCompact]);
  const [webglAvailable] = useState(() => detectWebGL());
  const [cycleProgress, setCycleProgress] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [animationSpeed, setAnimationSpeed] = useState(1);
  const [presentationMode, setPresentationMode] = useState(VIZ_PRESENTATION_MODES.illustration);
  const frequencyKhz = parameters?.frequency ?? 20;
  const inspectMode = presentationMode === VIZ_PRESENTATION_MODES.inspect;

  const liveChips =
    streamStatus === 'streaming' && streamLatest ? (
      <>
        <Chip size="small" color="secondary" label="Preview collapse · simulated frames" />
        <Chip size="small" label={`Phase: ${streamLatest.phase || '—'}`} />
        <Chip
          size="small"
          label={`Enhancement: ${
            typeof streamLatest.enhancement === 'number'
              ? streamLatest.enhancement.toExponential(2)
              : '—'
          }`}
        />
        <Chip
          size="small"
          label={`R: ${
            typeof streamLatest.radius_um === 'number'
              ? `${streamLatest.radius_um.toFixed(2)} μm`
              : '—'
          }`}
        />
      </>
    ) : null;

  const electrolyteChips = simulationData?.electrolyte_diagnostics ? (
    <>
      <Chip
        size="small"
        color="info"
        label={`Electrolyte multiplier: ${(simulationData.electrolyte_diagnostics.activity_multiplier || 1).toFixed(3)}x`}
      />
      <Chip
        size="small"
        color="default"
        label={`Species-family consistent: ${simulationData.electrolyte_diagnostics.species_family_consistent ? 'yes' : 'no'}`}
      />
    </>
  ) : null;

  const diagnosticChips = (liveChips || electrolyteChips) && (
    <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap>
      {liveChips}
      {electrolyteChips}
    </Stack>
  );

  return (
    <ErrorBoundary
      fallback={
        <Alert severity="error" sx={{ mt: 2 }}>
          <Typography variant="h6">Visualization Error</Typography>
          <Typography variant="body2">
            An error occurred while rendering the 3D visualization.
            Please try refreshing the page or adjusting the parameters.
          </Typography>
        </Alert>
      }
    >
      <Box
        sx={{
          width: '100%',
          overflow: 'hidden',
          minWidth: 0,
        }}
      >
        <PreviewProvenanceBanner simulationData={simulationData} sx={{ mb: 1 }} />
        {diagnosticChips &&
          (isCompact ? (
            <Accordion
              disableGutters
              elevation={0}
              sx={{
                mb: 1,
                '&:before': { display: 'none' },
                bgcolor: theme.palette.action.hover,
              }}
            >
              <AccordionSummary expandIcon={<ExpandMoreIcon />} aria-controls="viz-diagnostics-content">
                <Typography variant="caption" color="text.secondary">
                  Stream & electrolyte diagnostics
                </Typography>
              </AccordionSummary>
              <AccordionDetails sx={{ pt: 0 }}>{diagnosticChips}</AccordionDetails>
            </Accordion>
          ) : (
            <Box sx={{ mb: 1 }}>{diagnosticChips}</Box>
          ))}

        <Stack
          direction={{ xs: 'column', sm: 'row' }}
          spacing={1}
          alignItems={{ xs: 'stretch', sm: 'center' }}
          justifyContent="space-between"
          sx={{ mb: 1 }}
        >
          <IllustrationInspectToggle
            mode={presentationMode}
            onChange={setPresentationMode}
          />
          <Typography variant="caption" color="text.secondary" data-testid="viz-presentation-mode-caption">
            {inspectMode ? INSPECT_SAMPLES_NOTE : 'Illustration keeps independent bubble and lattice scales.'}
          </Typography>
        </Stack>
        {simulationData && (
          <SimulationSourceBadges
            simulationData={simulationData}
            presentationMode={presentationMode}
            surface="scene"
            sx={{ mb: 1 }}
          />
        )}

        <Box
          sx={{
            display: 'flex',
            flexDirection: { xs: 'column', md: inspectMode ? 'column' : 'row' },
            gap: 2,
            alignItems: 'stretch',
            width: '100%',
            minWidth: 0,
          }}
        >
          {inspectMode && (
            <Box
              data-testid="inspect-physical-readouts"
              sx={{ width: '100%', minWidth: 0 }}
            >
              <Typography
                variant="caption"
                color="text.secondary"
                display="block"
                sx={{ mb: 1 }}
                data-testid="inspect-physical-readouts-note"
              >
                {INSPECT_PHYSICAL_READOUTS_NOTE}
              </Typography>
              <Box
                sx={{
                  display: 'flex',
                  flexDirection: { xs: 'column', md: 'row' },
                  gap: 2,
                  alignItems: 'stretch',
                }}
              >
                <Box sx={{ flex: 1, minWidth: 0 }}>
                  <MetricReplay
                    simulationData={simulationData}
                    parameters={parameters}
                    presentationMode={presentationMode}
                    inspectLeadSlot={
                      isCompact ? <StaticFccReference parameters={parameters} /> : null
                    }
                  />
                </Box>
                {!isCompact && (
                  <Box sx={{ width: { xs: '100%', md: 380 }, flexShrink: 0 }}>
                    <StaticFccReference parameters={parameters} />
                  </Box>
                )}
              </Box>
            </Box>
          )}
          <VisualizationSceneCanvas
            inspectMode={inspectMode}
            parameters={parameters}
            simulationData={simulationData}
            streamLatest={streamLatest}
            streamStatus={streamStatus}
            onPhaseChange={onPhaseChange}
            onCollapseEvent={onCollapseEvent}
            canvasHeight={canvasHeight}
            webglAvailable={webglAvailable}
            cycleProgress={cycleProgress}
            setCycleProgress={setCycleProgress}
            isPlaying={isPlaying}
            setIsPlaying={setIsPlaying}
            animationSpeed={animationSpeed}
            setAnimationSpeed={setAnimationSpeed}
            frequencyKhz={frequencyKhz}
          />
          {!inspectMode && (
            <Box sx={{ width: { xs: '100%', md: 380 }, flexShrink: 0 }}>
              <Stack spacing={2}>
                <MetricReplay
                  simulationData={simulationData}
                  parameters={parameters}
                  presentationMode={presentationMode}
                />
                <StaticFccReference parameters={parameters} />
              </Stack>
            </Box>
          )}
        </Box>
      </Box>
    </ErrorBoundary>
  );
}
