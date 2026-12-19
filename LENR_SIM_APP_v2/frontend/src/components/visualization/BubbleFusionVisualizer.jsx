import React, { useRef, useEffect, useState, useCallback } from 'react';
import PropTypes from 'prop-types';
import { Box, Typography, CircularProgress, Paper } from '@mui/material';
import {
  formatBubbleFusionPeakPressureDisplay,
} from '../../utils/bubbleFusionDisplay';
import { useAdaptiveCanvasSize } from '../../hooks/useAdaptiveCanvasSize';
import { registerActiveVisualization } from '../../utils/activeVisualizationCapture';

// Bubble fusion visualization component with real physics calculations
const BubbleFusionVisualizer = ({
  initialRadius = 10.0,
  drivingPressureAmplitude = 1.2,
  frequency = 20,
  showPressureField = false,
  showTemperatureField = true,
  showCollapse = true,
  width = 800,
  height = 600,
  adaptiveSize = true,
  onRenderComplete = () => {},
  fluidType: _fluidType = 'water',
  gasType: _gasType = 'deuterium',
  gasFraction: _gasFraction = 0.8,
  /** Page-owned engine/schematic payload — visualizer must not POST. */
  enginePayload = null,
  provenance = null,
}) => {
  const canvasRef = useRef(null);
  const canvasHostRef = useRef(null);
  const adaptive = useAdaptiveCanvasSize(canvasHostRef, {
    minHeight: 220,
    maxHeight: 520,
    aspectRatio: 8 / 5,
  });
  const layoutWidth = adaptiveSize ? adaptive.cssWidth : width;
  const layoutHeight = adaptiveSize ? adaptive.cssHeight : height;
  const pixelWidth = adaptiveSize ? adaptive.pixelWidth : width;
  const pixelHeight = adaptiveSize ? adaptive.pixelHeight : height;
  const [isLoading, setIsLoading] = useState(true);
  const [_animationTime, setAnimationTime] = useState(0);
  const [physicsData, setPhysicsData] = useState(null);
  const [isLocalFallback, setIsLocalFallback] = useState(false);
  const [error, setError] = useState(null);
  const animationRef = useRef(null);
  
  // Calculated values based on parameters
  const collapseTime = useRef(null);
  const maxTemperature = useRef(null);
  const minRadius = useRef(null);
  
  // Animation settings
  const _fps = 30;
  const _animationDuration = 2000; // ms
  const animationPeriod = 1 / frequency * 1000; // ms
  
  // Fetch physics calculation from backend
  // Consume page-owned payload only — no duplicate POST /api/physics/bubble-fusion (BUG-BF-DUAL-FETCH).
  useEffect(() => {
    setAnimationTime(0);
    if (animationRef.current) {
      cancelAnimationFrame(animationRef.current);
    }

    if (!enginePayload) {
      setIsLoading(false);
      setPhysicsData(null);
      setIsLocalFallback(false);
      setError(null);
      collapseTime.current = null;
      maxTemperature.current = null;
      minRadius.current = null;
      return () => {
        if (animationRef.current) cancelAnimationFrame(animationRef.current);
      };
    }

    const isSchematic =
      provenance === 'schematic_fallback' || enginePayload.provenance === 'schematic_fallback';
    setIsLocalFallback(isSchematic);
    setPhysicsData(enginePayload);
    setError(isSchematic ? 'Schematic fallback — not engine output' : null);
    setIsLoading(false);

    const collapse = enginePayload.collapse_results || {};
    if (typeof collapse.collapse_time_ns === 'number') {
      collapseTime.current = collapse.collapse_time_ns / 1e9;
    } else if (typeof collapse.collapse_time_s === 'number') {
      collapseTime.current = collapse.collapse_time_s;
    }
    maxTemperature.current = collapse.max_temperature_k ?? null;
    minRadius.current = collapse.min_radius_um ?? null;

    return () => {
      if (animationRef.current) cancelAnimationFrame(animationRef.current);
    };
  }, [enginePayload, provenance]);
  
  // Function to render a frame
  const renderFrame = useCallback((time) => {
    if (!canvasRef.current) return;
    
    const ctx = canvasRef.current.getContext('2d');
    const { width, height } = canvasRef.current;
    
    // Clear canvas
    ctx.clearRect(0, 0, width, height);
    
    // Center coordinates
    const centerX = width / 2;
    const centerY = height / 2;
    
    // Calculate normalized time within the period (0-1)
    const normalizedTime = (time % animationPeriod) / animationPeriod;
    
    // Background gradient for pressure field
    if (showPressureField) {
      const pressureGradient = ctx.createRadialGradient(
        centerX, centerY, 0, 
        centerX, centerY, height / 2
      );
      
      // Pressure wave visualization
      const pressureWaveOffset = Math.sin(normalizedTime * 2 * Math.PI);
      const pressureWaveIntensity = 0.5 + 0.5 * pressureWaveOffset;
      
      // Keep rings behind HUD text: low opacity, thin strokes.
      pressureGradient.addColorStop(0, `rgba(100, 149, 237, ${pressureWaveIntensity * 0.04})`);
      pressureGradient.addColorStop(0.7, `rgba(100, 149, 237, ${pressureWaveIntensity * 0.02})`);
      pressureGradient.addColorStop(1, 'rgba(100, 149, 237, 0)');
      
      ctx.fillStyle = pressureGradient;
      ctx.fillRect(0, 0, width, height);
      
      // Draw pressure waves
      ctx.strokeStyle = `rgba(70, 130, 230, ${pressureWaveIntensity * 0.12})`;
      ctx.lineWidth = 1;
      
      for (let i = 0; i < 3; i++) {
        const radius = (i / 3 + normalizedTime) * height / 2;
        ctx.beginPath();
        ctx.arc(centerX, centerY, radius, 0, 2 * Math.PI);
        ctx.stroke();
      }
    }
    
    // Calculate current bubble radius
    // Use a modified sine wave to simulate Rayleigh-Plesset dynamics
    let radiusFactor;
    
    if (normalizedTime < 0.4) {
      // Expansion phase
      radiusFactor = 1 + drivingPressureAmplitude * 0.5 * Math.sin(normalizedTime / 0.4 * Math.PI / 2);
    } else if (normalizedTime < 0.42) {
      // Collapse phase (rapid)
      const collapseProgress = (normalizedTime - 0.4) / 0.02;
      radiusFactor = 1 + drivingPressureAmplitude * 0.5 - 
                    (drivingPressureAmplitude * 0.5 + 0.8) * collapseProgress;
    } else if (normalizedTime < 0.45) {
      // Minimum size and rebound
      const reboundProgress = (normalizedTime - 0.42) / 0.03;
      radiusFactor = 0.2 + 0.6 * reboundProgress;
    } else {
      // Return to equilibrium
      const recoveryProgress = (normalizedTime - 0.45) / 0.55;
      radiusFactor = 0.8 + 0.2 * recoveryProgress;
    }
    
    const currentRadius = initialRadius * radiusFactor;
    const radiusPixels = Math.max(2, currentRadius * 5); // Scale for visibility
    
    // Temperature visualization
    if (showTemperatureField && normalizedTime >= 0.4 && normalizedTime <= 0.44) {
      // Heat during collapse
      const temperatureFactor = 1 - (radiusFactor - 0.2) / 0.8;
      
      if (temperatureFactor > 0) {
        const tempGradient = ctx.createRadialGradient(
          centerX, centerY, 0, 
          centerX, centerY, radiusPixels * 2
        );
        
        tempGradient.addColorStop(0, `rgba(255, 100, 50, ${temperatureFactor * 0.8})`);
        tempGradient.addColorStop(0.5, `rgba(255, 200, 50, ${temperatureFactor * 0.4})`);
        tempGradient.addColorStop(1, 'rgba(255, 255, 100, 0)');
        
        ctx.fillStyle = tempGradient;
        ctx.beginPath();
        ctx.arc(centerX, centerY, radiusPixels * 2, 0, 2 * Math.PI);
        ctx.fill();
      }
    }
    
    // Draw bubble
    const bubbleGradient = ctx.createRadialGradient(
      centerX - radiusPixels * 0.3, centerY - radiusPixels * 0.3, 0,
      centerX, centerY, radiusPixels
    );
    
    bubbleGradient.addColorStop(0, 'rgba(255, 255, 255, 0.8)');
    bubbleGradient.addColorStop(0.8, 'rgba(200, 200, 255, 0.4)');
    bubbleGradient.addColorStop(1, 'rgba(150, 150, 200, 0.1)');
    
    ctx.fillStyle = bubbleGradient;
    ctx.beginPath();
    ctx.arc(centerX, centerY, radiusPixels, 0, 2 * Math.PI);
    ctx.fill();
    
    // Bubble outline
    ctx.strokeStyle = 'rgba(100, 100, 150, 0.5)';
    ctx.lineWidth = 1;
    ctx.stroke();
    
    // Draw collapse flash
    if (showCollapse && normalizedTime >= 0.41 && normalizedTime <= 0.43) {
      const flashIntensity = 1 - Math.abs((normalizedTime - 0.42) / 0.01);
      ctx.fillStyle = `rgba(255, 255, 200, ${flashIntensity * 0.7})`;
      ctx.beginPath();
      ctx.arc(centerX, centerY, radiusPixels * 3, 0, 2 * Math.PI);
      ctx.fill();
      
      // Add some "particle" effects during flash
      if (flashIntensity > 0.7) {
        ctx.fillStyle = 'rgba(255, 255, 255, 0.8)';
        for (let i = 0; i < 20; i++) {
          const angle = Math.random() * 2 * Math.PI;
          const distance = radiusPixels * (2 + Math.random() * 2);
          const particleSize = 1 + Math.random() * 2;
          ctx.beginPath();
          ctx.arc(
            centerX + Math.cos(angle) * distance,
            centerY + Math.sin(angle) * distance,
            particleSize,
            0, 2 * Math.PI
          );
          ctx.fill();
        }
      }
    }
    
    // Fixed HUD (do not track the animating radius — that makes labels bounce
    // and get covered during Expansion). Matches private-beta readability.
    let phaseText = '';
    if (normalizedTime < 0.4) phaseText = 'Expansion';
    else if (normalizedTime < 0.42) phaseText = 'Collapse';
    else if (normalizedTime < 0.45) phaseText = 'Rebound';
    else phaseText = 'Recovery';

    const hudLines = [
      `Radius: ${currentRadius.toFixed(1)} μm`,
      phaseText,
    ];
    const hudPadX = 12;
    const hudPadY = 8;
    const hudLineH = 18;
    const hudW = Math.min(168, Math.max(120, width - 24));
    const hudH = hudPadY * 2 + hudLineH * hudLines.length;
    const hudX = width < 220 ? 8 : Math.max(8, Math.min(centerX - hudW / 2, width - hudW - 8));
    const hudY = 8;

    ctx.fillStyle = 'rgba(255, 255, 255, 0.92)';
    ctx.strokeStyle = 'rgba(30, 40, 80, 0.4)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    if (typeof ctx.roundRect === 'function') {
      ctx.roundRect(hudX, hudY, hudW, hudH, 6);
    } else {
      ctx.rect(hudX, hudY, hudW, hudH);
    }
    ctx.fill();
    ctx.stroke();

    ctx.font = '600 13px system-ui, sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.lineWidth = 3;
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.95)';
    ctx.fillStyle = 'rgba(25, 35, 70, 0.95)';
    hudLines.forEach((line, i) => {
      const ty = hudY + hudPadY + hudLineH * (i + 0.5);
      const tx = hudX + hudPadX;
      ctx.strokeText(line, tx, ty);
      ctx.fillText(line, tx, ty);
    });
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialRadius, drivingPressureAmplitude, frequency, animationPeriod, showPressureField, showTemperatureField, showCollapse]);
  
  // Animation loop
  useEffect(() => {
    if (isLoading || !canvasRef.current) return;
    
    let startTime = null;
    
    // Animation function
    const animate = (timestamp) => {
      if (!startTime) startTime = timestamp;
      const elapsed = timestamp - startTime;
      
      // Update time
      setAnimationTime(elapsed);
      
      // Render frame
      renderFrame(elapsed);
      
      // Continue animation
      animationRef.current = requestAnimationFrame(animate);
    };
    
    // Start animation
    animationRef.current = requestAnimationFrame(animate);
    
    // Cleanup
    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [isLoading, renderFrame]);
  
  useEffect(() => {
    if (canvasRef.current) {
      canvasRef.current.width = pixelWidth;
      canvasRef.current.height = pixelHeight;
    }
  }, [pixelWidth, pixelHeight]);

  useEffect(() => {
    return registerActiveVisualization({
      id: 'bubble-fusion-2d',
      mode: isLocalFallback ? 'schematic-2d' : 'physics-2d',
      getCanvas: () => canvasRef.current,
    });
  }, [isLocalFallback]);
  
  // Trigger completion callback after rendering is done
  useEffect(() => {
    if (!isLoading && onRenderComplete && physicsData) {
      const raw = physicsData.collapse_results?.fusion_probability;
      const fusionProbability = typeof raw === 'number' && Number.isFinite(raw) ? raw : null;
      onRenderComplete(fusionProbability);
    }
  }, [isLoading, physicsData, onRenderComplete]);
  
  return (
    <Box
      sx={{
        position: 'relative',
        width: '100%',
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center'
      }}
    >
      <Typography variant="h6" gutterBottom align="center">
        Bubble Fusion Visualization
      </Typography>
      
      <Box
        ref={canvasHostRef}
        data-testid="bubble-fusion-canvas-host"
        sx={{
          position: 'relative',
          width: '100%',
          maxWidth: adaptiveSize ? '100%' : width,
          height: layoutHeight,
          minHeight: layoutHeight,
          backgroundColor: 'background.paper',
          borderRadius: 1,
          overflow: 'hidden',
        }}
      >
        {isLoading ? (
          <Box
            sx={{
              position: 'absolute',
              top: 0,
              left: 0,
              right: 0,
              bottom: 0,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexDirection: 'column',
              gap: 2
            }}
          >
            <CircularProgress />
            <Typography variant="body2" color="textSecondary">
              Waiting for page-owned simulation results...
            </Typography>
          </Box>
        ) : !physicsData ? (
          <Box
            sx={{
              position: 'absolute',
              top: 0,
              left: 0,
              right: 0,
              bottom: 0,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              px: 2,
            }}
            data-testid="bubble-fusion-visualizer-idle"
          >
            <Typography variant="body2" color="textSecondary" align="center">
              Run Simulation to load a single page-owned engine response.
              This visualizer does not call the API on its own.
            </Typography>
          </Box>
        ) : null}
        
        {error && !isLoading ? (
          <Typography 
            variant="caption" 
            color="warning.main" 
            sx={{ 
              position: 'absolute', 
              top: 8, 
              left: 8, 
              backgroundColor: 'rgba(255,255,255,0.8)', 
              px: 1, 
              borderRadius: 1 
            }}
          >
            Schematic fallback — not engine output
          </Typography>
        ) : null}
        
        <canvas
          ref={canvasRef}
          data-testid="bubble-fusion-canvas"
          data-visualization-canvas="bubble-fusion-2d"
          style={{
            display: isLoading ? 'none' : 'block',
            width: '100%',
            height: '100%',
          }}
        />
      </Box>
      
      {/* Physics Results Display */}
      {physicsData && physicsData.collapse_results && (
        <Paper elevation={2} sx={{ mt: 2, p: 2, width: '100%', maxWidth: 600 }}>
          <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 'bold' }}>
            {isLocalFallback
              ? 'Collapse Results (Local Schematic Fallback)'
              : 'Collapse Results (Physics Engine)'}
          </Typography>
          {isLocalFallback && (
            <Typography variant="caption" color="warning.main" display="block" sx={{ mb: 1 }}>
              Backend unreachable — values are approximate and must not be cited as engine output.
            </Typography>
          )}
          <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 1 }}>
            <Typography variant="body2">
              <strong>Max Temperature:</strong> {physicsData.collapse_results.max_temperature_k?.toFixed(0) ?? 'N/A'} K
            </Typography>
            <Typography variant="body2">
              <strong>Max reporting-proxy pressure:</strong>{' '}
              {formatBubbleFusionPeakPressureDisplay(physicsData.collapse_results) ?? 'N/A'}
            </Typography>
            <Typography variant="body2">
              <strong>Min Radius:</strong> {physicsData.collapse_results.min_radius_um?.toFixed(3) ?? 'N/A'} μm
            </Typography>
            <Typography variant="body2">
              <strong>Compression:</strong>{' '}
              {physicsData.collapse_results.compression_ratio != null
                ? `${Number(physicsData.collapse_results.compression_ratio).toFixed(1)}×`
                : 'N/A'}
            </Typography>
            <Typography variant="body2" data-testid="bubble-fusion-collapse-time">
              <strong>Collapse time</strong> (instant of minimum radius in the ODE run):{' '}
              {physicsData.collapse_results.collapse_time_ns != null
                ? `${Number(physicsData.collapse_results.collapse_time_ns).toFixed(1)} ns (${(Number(physicsData.collapse_results.collapse_time_ns) / 1000).toFixed(2)} μs)`
                : 'N/A'}
            </Typography>
            <Typography variant="body2">
              <strong>Peak Velocity:</strong>{' '}
              {physicsData.collapse_results.peak_velocity_km_s != null
                ? `${Number(physicsData.collapse_results.peak_velocity_km_s).toFixed(2)} km/s`
                : 'N/A'}
            </Typography>
          </Box>
          {physicsData.collapse_results.conditions_met && (
            <Box sx={{ mt: 1, pt: 1, borderTop: 1, borderColor: 'divider' }}>
              <Typography variant="caption" color={physicsData.collapse_results.conditions_met.temperature_threshold ? 'success.main' : 'error.main'}>
                Temperature Threshold: {physicsData.collapse_results.conditions_met.temperature_threshold ? '✓' : '✗'}
              </Typography>
              {' | '}
              <Typography variant="caption" color={physicsData.collapse_results.conditions_met.pressure_threshold ? 'success.main' : 'error.main'}>
                Pressure Threshold: {physicsData.collapse_results.conditions_met.pressure_threshold ? '✓' : '✗'}
              </Typography>
            </Box>
          )}
        </Paper>
      )}
      
      <Box
        sx={{
          mt: 1.5,
          px: 1,
          width: '100%',
          maxWidth: layoutWidth,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'stretch',
        }}
      >
        <Typography variant="caption" color="textSecondary">
          Frequency: {frequency} kHz | Pressure: {drivingPressureAmplitude.toFixed(1)} bar | Initial Radius: {initialRadius.toFixed(1)} μm
        </Typography>
        
        <Typography
          variant="caption"
          color={isLocalFallback ? 'warning.main' : 'textSecondary'}
          sx={{ mt: 0.5 }}
          data-testid="bubble-fusion-visualizer-provenance"
        >
          {!physicsData
            ? 'Idle — run Simulation on the page to load engine/schematic results (no independent fetch).'
            : isLocalFallback
              ? 'Provenance: schematic_fallback — not physics-engine output; do not cite.'
              : 'Provenance: physics_engine — Approximate Rayleigh–Plesset / adiabatic calculator (not lab data).'}
        </Typography>
      </Box>
    </Box>
  );
};

BubbleFusionVisualizer.propTypes = {
  initialRadius: PropTypes.number,
  drivingPressureAmplitude: PropTypes.number,
  frequency: PropTypes.number,
  showPressureField: PropTypes.bool,
  showTemperatureField: PropTypes.bool,
  showCollapse: PropTypes.bool,
  width: PropTypes.number,
  height: PropTypes.number,
  adaptiveSize: PropTypes.bool,
  onRenderComplete: PropTypes.func,
  fluidType: PropTypes.string,
  gasType: PropTypes.string,
  gasFraction: PropTypes.number,
  enginePayload: PropTypes.object,
  provenance: PropTypes.oneOf(['physics_engine', 'schematic_fallback', null]),
};


export default BubbleFusionVisualizer; 