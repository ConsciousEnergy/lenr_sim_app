import React, { Suspense, lazy } from 'react';
import PropTypes from 'prop-types';
import { Box, CircularProgress, Typography } from '@mui/material';
import BubbleLatticeTimelineControls from '../visualizations/BubbleLatticeTimelineControls';
import IllustrationIndependentScalesBanner from '../visualizations/IllustrationIndependentScalesBanner';
import InspectNestIllustrationBanner from '../visualizations/InspectNestIllustrationBanner';
import PhysicalClockSceneChip from '../visualizations/PhysicalClockSceneChip';
import {
  detectWebGL,
  SynchronizedCollapse2DPlots,
} from '../physics/TscClusterSceneFallback';

const UnifiedBubbleLatticeVisualization = lazy(() =>
  import('../visualizations/UnifiedBubbleLatticeVisualization')
);

export default function VisualizationSceneCanvas({
  inspectMode,
  parameters,
  simulationData,
  streamLatest,
  streamStatus,
  onPhaseChange,
  onCollapseEvent,
  canvasHeight,
  webglAvailable,
  cycleProgress,
  setCycleProgress,
  isPlaying,
  setIsPlaying,
  animationSpeed,
  setAnimationSpeed,
  frequencyKhz,
}) {
  return (
    <Box
      data-testid={inspectMode ? 'inspect-nest-illustration' : undefined}
      sx={{
        flex: inspectMode ? undefined : 1,
        width: inspectMode ? '100%' : undefined,
        minWidth: 0,
        minHeight: canvasHeight,
        overflowX: 'hidden',
        overflowY: 'visible',
        position: 'relative',
      }}
    >
      {!inspectMode && (
        <IllustrationIndependentScalesBanner parameters={parameters} />
      )}
      {inspectMode && <InspectNestIllustrationBanner />}
      <Typography
        variant="caption"
        color="text.secondary"
        display="block"
        sx={{ mb: 1 }}
        data-testid="animated-scene-presentation-note"
      >
        {inspectMode ? (
          <>
            3-D nest stays illustration. Quantitative radius lives on the
            orthographic bubble panel. Ideal Pd spacing lives on the static
            FCC panel. A micron bubble cannot share one physical frame with
            a nanometre lattice.
          </>
        ) : (
          <>
            Animated scene: research-preview presentation. Phase names, occupancy
            glow, and illustrative emission are explanatory cues. They are not
            motion labels. Read direction from signed wall velocity in the
            physical inspector. Ideal FCC spacing belongs on the static geometric
            FCC reference — not this animated lattice.
          </>
        )}
      </Typography>
      {!webglAvailable ? (
        <>
          <SynchronizedCollapse2DPlots
            simulationData={simulationData}
            parameters={parameters}
            cycleFraction={cycleProgress}
            height={canvasHeight}
            reason="WebGL is not available in this browser; the bubble–lattice 3D scene is replaced by synchronized 2-D plots of radius, temperature, pressure, wall speed, continuum-domain validity, and log₁₀ enhancement (rate proxy)."
          />
          <BubbleLatticeTimelineControls
            isPlaying={isPlaying}
            onPlayPause={() => setIsPlaying((prev) => !prev)}
            onRestart={() => {
              setCycleProgress(0);
              setIsPlaying(false);
            }}
            onStepBackward={() => {
              setCycleProgress((prev) => Math.max(0, prev - 0.02));
              setIsPlaying(false);
            }}
            onStepForward={() => {
              setCycleProgress((prev) => Math.min(1, prev + 0.02));
              setIsPlaying(false);
            }}
            cycleFraction={cycleProgress}
            onScrub={(val) => {
              setCycleProgress(Math.min(1, Math.max(0, Number(val) || 0)));
              setIsPlaying(false);
            }}
            animationSpeed={animationSpeed}
            onSpeedChange={setAnimationSpeed}
            frequencyKhz={frequencyKhz}
            streamLocked={streamStatus === 'streaming'}
            bufferSampleCount={simulationData?.spacetime_sample_buffer?.sample_count || 0}
            physicalClockChip={<PhysicalClockSceneChip />}
          />
        </>
      ) : (
        <Suspense
          fallback={
            <Box
              sx={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                minHeight: canvasHeight,
              }}
            >
              <CircularProgress aria-label="Loading 3D visualization" />
            </Box>
          }
        >
          <UnifiedBubbleLatticeVisualization
            parameters={parameters}
            simulationData={simulationData}
            streamLatest={streamLatest}
            streamStatus={streamStatus}
            onPhaseChange={onPhaseChange}
            onCollapseEvent={onCollapseEvent}
            height={canvasHeight}
          />
        </Suspense>
      )}
    </Box>
  );
}

VisualizationSceneCanvas.propTypes = {
  inspectMode: PropTypes.bool.isRequired,
  parameters: PropTypes.object,
  simulationData: PropTypes.object,
  streamLatest: PropTypes.object,
  streamStatus: PropTypes.string,
  onPhaseChange: PropTypes.func,
  onCollapseEvent: PropTypes.func,
  canvasHeight: PropTypes.number.isRequired,
  webglAvailable: PropTypes.bool.isRequired,
  cycleProgress: PropTypes.number.isRequired,
  setCycleProgress: PropTypes.func.isRequired,
  isPlaying: PropTypes.bool.isRequired,
  setIsPlaying: PropTypes.func.isRequired,
  animationSpeed: PropTypes.number.isRequired,
  setAnimationSpeed: PropTypes.func.isRequired,
  frequencyKhz: PropTypes.number.isRequired,
};
