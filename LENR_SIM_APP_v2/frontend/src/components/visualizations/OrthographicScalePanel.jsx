/**
 * Orthographic bubble panel for the physical inspector only.
 *
 * Review 06 item 5. Extent uses s = 2.6 R_max / min(W, H). The ruler and
 * projected diameter share that scale. Warn below one CSS pixel while keeping
 * the numeric radius visible. Glow and flashes stay off this panel.
 */
import React, { useEffect, useMemo, useRef, useState } from 'react';
import PropTypes from 'prop-types';
import { Alert, Box, Typography } from '@mui/material';
import { formatRadiusUm } from '../../utils/metricReplayInspect';
import {
  maxStoredRadiusUm,
  orthographicPanelMetrics,
  subpixelWarningText,
} from '../../utils/metricReplayScale';

const DEFAULT_SIZE = { width: 240, height: 240 };

function OrthographicScalePanel({ samples, radiusUm }) {
  const frameRef = useRef(null);
  const [size, setSize] = useState(DEFAULT_SIZE);

  useEffect(() => {
    const node = frameRef.current;
    if (!node || typeof ResizeObserver === 'undefined') return undefined;
    const observer = new ResizeObserver((entries) => {
      const entry = entries[0];
      if (!entry) return;
      const width = entry.contentRect.width;
      const height = entry.contentRect.height;
      if (width <= 0 || height <= 0) return;
      setSize({ width, height });
    });
    observer.observe(node);
    return () => observer.disconnect();
  }, []);

  const rMaxUm = useMemo(() => maxStoredRadiusUm(samples), [samples]);
  const metrics = useMemo(
    () => orthographicPanelMetrics({
      radiusUm,
      rMaxUm,
      widthPx: size.width,
      heightPx: size.height,
    }),
    [radiusUm, rMaxUm, size.height, size.width],
  );

  const warning = metrics.ok ? subpixelWarningText(metrics) : null;
  const cx = size.width / 2;
  const cy = size.height / 2;
  const radiusPx = metrics.ok && metrics.radiusPx != null ? Math.max(metrics.radiusPx, 0) : 0;
  const showCircle = metrics.ok && radiusPx > 0 && !metrics.isSubpixel;
  const showSubpixelMark = metrics.ok && metrics.isSubpixel;
  const rulerPx = metrics.ok && metrics.rulerLengthPx != null ? metrics.rulerLengthPx : 0;
  const rulerY = size.height - 18;
  const rulerX0 = 12;
  const rulerX1 = rulerX0 + Math.max(rulerPx, 0);

  return (
    <Box
      sx={{ mt: 1 }}
      data-testid="physical-inspector-ortho"
      aria-label="Orthographic physical-scale panel"
    >
      <Typography variant="subtitle2">
        Orthographic physical scale
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 0.5 }}>
        Constant extent from the maximum stored radius:
        {' '}
        s = 2.6 R_max / min(W, H). The ruler and projected diameter use the same s.
        Glow and flashes stay off this quantitative panel. A flash, if shown later,
        needs its own source label and timing uncertainty. This is not the animated
        research-preview scene.
      </Typography>

      <Box
        ref={frameRef}
        data-testid="physical-inspector-ortho-frame"
        sx={{
          width: '100%',
          maxWidth: 320,
          aspectRatio: '1 / 1',
          border: '1px solid',
          borderColor: 'divider',
          bgcolor: 'background.default',
          position: 'relative',
          overflow: 'hidden',
        }}
      >
        <svg
          width="100%"
          height="100%"
          viewBox={`0 0 ${size.width} ${size.height}`}
          preserveAspectRatio="none"
          data-testid="physical-inspector-ortho-svg"
          role="img"
          aria-label="Orthographic bubble silhouette at physical scale"
        >
          <rect
            x="0"
            y="0"
            width={size.width}
            height={size.height}
            fill="transparent"
          />
          {showCircle && (
            <circle
              cx={cx}
              cy={cy}
              r={radiusPx}
              fill="none"
              stroke="currentColor"
              strokeWidth={1.25}
              data-testid="physical-inspector-ortho-circle"
            />
          )}
          {showSubpixelMark && (
            <circle
              cx={cx}
              cy={cy}
              r={1.5}
              fill="currentColor"
              data-testid="physical-inspector-ortho-subpixel-mark"
            />
          )}
          {metrics.ok && rulerPx > 0 && (
            <g data-testid="physical-inspector-ortho-ruler">
              <line
                x1={rulerX0}
                y1={rulerY}
                x2={rulerX1}
                y2={rulerY}
                stroke="currentColor"
                strokeWidth={1.5}
              />
              <line
                x1={rulerX0}
                y1={rulerY - 4}
                x2={rulerX0}
                y2={rulerY + 4}
                stroke="currentColor"
                strokeWidth={1.5}
              />
              <line
                x1={rulerX1}
                y1={rulerY - 4}
                x2={rulerX1}
                y2={rulerY + 4}
                stroke="currentColor"
                strokeWidth={1.5}
              />
              <text
                x={rulerX0}
                y={rulerY - 8}
                fill="currentColor"
                fontSize="10"
              >
                {metrics.rulerLengthUm} µm
              </text>
            </g>
          )}
        </svg>
      </Box>

      <Typography
        variant="body2"
        data-testid="physical-inspector-ortho-radius"
        sx={{ mt: 0.5 }}
      >
        Stored radius (numeric): <strong>{formatRadiusUm(radiusUm)}</strong>
      </Typography>
      {metrics.ok && (
        <>
          <Typography variant="caption" color="text.secondary" display="block" data-testid="physical-inspector-ortho-scale">
            s = {metrics.scaleUmPerPx.toFixed(6)} µm/CSS-px
            {' · '}
            R_max = {formatRadiusUm(metrics.rMaxUm)}
            {' · '}
            projected diameter = {metrics.diameterPx == null ? 'n/a' : `${metrics.diameterPx.toFixed(3)} CSS px`}
          </Typography>
          {metrics.rulerLengthUm != null && (
            <Typography variant="caption" color="text.secondary" display="block" data-testid="physical-inspector-ortho-ruler-label">
              Shared ruler: {metrics.rulerLengthUm} µm
              {' = '}
              {metrics.rulerLengthPx == null ? 'n/a' : `${metrics.rulerLengthPx.toFixed(2)} CSS px`}
              {' at the same s'}
            </Typography>
          )}
        </>
      )}
      {!metrics.ok && (
        <Typography variant="caption" color="text.secondary" data-testid="physical-inspector-ortho-unavailable">
          {metrics.reason}
        </Typography>
      )}
      {warning && (
        <Alert severity="warning" sx={{ mt: 1 }} data-testid="physical-inspector-subpixel-warning">
          {warning}
        </Alert>
      )}
    </Box>
  );
}

OrthographicScalePanel.propTypes = {
  samples: PropTypes.arrayOf(PropTypes.shape({
    radius_um: PropTypes.number,
  })),
  radiusUm: PropTypes.number,
};

OrthographicScalePanel.defaultProps = {
  samples: [],
  radiusUm: null,
};

export default OrthographicScalePanel;
