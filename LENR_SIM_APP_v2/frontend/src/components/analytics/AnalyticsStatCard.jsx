import React from 'react';
import {
  Box,
  Card,
  CardContent,
  Chip,
  Typography,
  useTheme,
  alpha,
} from '@mui/material';
import { TrendingUp as TrendingUpIcon } from '@mui/icons-material';
import ClaimTierChip from './ClaimTierChip';

/**
 * Overview metric card. Optional claimTier sits beside quantitative values
 * (model aggregates ≠ lab posteriors).
 */
export default function AnalyticsStatCard({
  title,
  value,
  unit,
  icon: Icon,
  color,
  trend,
  claimTier,
  claimTierTestId,
}) {
  const theme = useTheme();

  return (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
          <Box>
            <Typography variant="body2" color="text.secondary" gutterBottom>
              {title}
            </Typography>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75, flexWrap: 'wrap' }}>
              <Typography variant="h4" component="div" sx={{ fontWeight: 600 }}>
                {value}
                {unit && (
                  <Typography component="span" variant="body1" color="text.secondary">
                    {' '}
                    {unit}
                  </Typography>
                )}
              </Typography>
              {claimTier ? (
                <ClaimTierChip tier={claimTier} testId={claimTierTestId} />
              ) : null}
            </Box>
            {trend && (
              <Chip
                size="small"
                icon={<TrendingUpIcon />}
                label={trend}
                color="success"
                sx={{ mt: 1 }}
              />
            )}
          </Box>
          <Box
            sx={{
              p: 1.5,
              borderRadius: 2,
              bgcolor: alpha(color || theme.palette.primary.main, 0.1),
            }}
          >
            <Icon sx={{ color: color || theme.palette.primary.main, fontSize: 28 }} />
          </Box>
        </Box>
      </CardContent>
    </Card>
  );
}
