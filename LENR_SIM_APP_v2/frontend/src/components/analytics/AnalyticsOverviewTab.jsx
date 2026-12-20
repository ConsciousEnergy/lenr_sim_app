/**
 * Overview tab — SQL hydrate averages and session charts. Advanced charts
 * collapsed by default. Holdout verdict and literature comparison lead Evidence.
 */
import React from 'react';
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Alert,
  Grid,
  Paper,
  Stack,
  Typography,
} from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
  Legend,
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import { CHART_COLORS } from './analyticsFormatters';
import SqlChartTooltip from './SqlChartTooltip';
import ClaimTierChip from './ClaimTierChip';
import AnalyticsSqlHydrateStats from './AnalyticsSqlHydrateStats';

export default function AnalyticsOverviewTab({
  stats,
  chartData = [],
  pieData = [],
  sourcePieData = [],
  temperatureData = [],
}) {
  return (
    <>
      <AnalyticsSqlHydrateStats stats={stats} />
      <Alert severity="info" sx={{ mb: 2 }} data-testid="model-output-disclaimer">
        Auto-saved runs are <strong>model outputs</strong>, not laboratory measurements.
        Scores are not lab posteriors. Eligible / AFFIRM bookkeeping does not close
        EQ-OPEN or meet the ≥5σ discovery-grade bar.
      </Alert>
      <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600, mb: 1 }}>
        SQL session charts
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Charts plot shared SQL <code>experiments</code> fields. Quantitative aggregates carry
        claim-tier chips — model association ≠ laboratory confirmation.
      </Typography>
      <Grid container spacing={3}>
        <Grid size={{ xs: 12, md: 8 }}>
          <Stack spacing={2}>
            <Paper sx={{ p: 3, height: 280 }} data-testid="enhancement-sql-chart">
              <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 0.5 }}>
                <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600 }}>
                  Enhancement factor (SQL)
                </Typography>
                <ClaimTierChip
                  tier="speculative_exploratory"
                  testId="overview-enhancement-claim-tier"
                />
              </Stack>
              <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
                X-axis is created_at date. Experiment name is in the tooltip. Scale is enhancement ×, not keV.
              </Typography>
              <ResponsiveContainer width="100%" height="75%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" interval="preserveStartEnd" tick={{ fontSize: 11 }} />
                  <YAxis
                    label={{
                      value: 'Enhancement (×)',
                      angle: -90,
                      position: 'insideLeft',
                      style: { fontSize: 11 },
                    }}
                  />
                  <RechartsTooltip content={<SqlChartTooltip />} />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="enhancement"
                    stroke="#8884d8"
                    name="Enhancement Factor"
                    dot={{ r: 3 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </Paper>
            <Paper sx={{ p: 3, height: 280 }} data-testid="energy-sql-chart">
              <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 0.5 }}>
                <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600 }}>
                  Energy output (SQL keV)
                </Typography>
                <ClaimTierChip
                  tier="speculative_exploratory"
                  testId="overview-energy-claim-tier"
                />
              </Stack>
              <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
                Separate scale from enhancement. A 2500 keV Taleyarkhan row must not flatten 5–85× factors.
              </Typography>
              <ResponsiveContainer width="100%" height="75%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" interval="preserveStartEnd" tick={{ fontSize: 11 }} />
                  <YAxis
                    label={{
                      value: 'Energy (keV)',
                      angle: -90,
                      position: 'insideLeft',
                      style: { fontSize: 11 },
                    }}
                  />
                  <RechartsTooltip content={<SqlChartTooltip />} />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="energy"
                    stroke="#82ca9d"
                    name="Energy Output (keV)"
                    dot={{ r: 3 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </Paper>
          </Stack>
        </Grid>

        <Grid size={{ xs: 12, md: 4 }}>
          <Stack spacing={2}>
            <Paper sx={{ p: 3, height: 280 }} data-testid="experiment-type-pie">
              <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600 }} gutterBottom>
                Stored experiment type
              </Typography>
              <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
                SQL <code>experiment_type</code> enum, not experiment identity.
              </Typography>
              <ResponsiveContainer width="100%" height="70%">
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="45%"
                    outerRadius={60}
                    fill="#8884d8"
                    dataKey="value"
                    nameKey="name"
                  >
                    {pieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={CHART_COLORS[index % CHART_COLORS.length]} />
                    ))}
                  </Pie>
                  <RechartsTooltip formatter={(value, name) => [`${value} rows`, name]} />
                  <Legend
                    layout="horizontal"
                    verticalAlign="bottom"
                    align="center"
                    wrapperStyle={{ paddingTop: '10px' }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </Paper>
            <Paper sx={{ p: 3, height: 280 }} data-testid="source-class-pie">
              <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600 }} gutterBottom>
                Source class
              </Typography>
              <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
                Baseline / Campaign / Auto / User from SQL source flags.
              </Typography>
              <ResponsiveContainer width="100%" height="70%">
                <PieChart>
                  <Pie
                    data={sourcePieData}
                    cx="50%"
                    cy="45%"
                    outerRadius={60}
                    fill="#8884d8"
                    dataKey="value"
                    nameKey="name"
                  >
                    {sourcePieData.map((entry, index) => (
                      <Cell
                        key={`source-cell-${index}`}
                        fill={CHART_COLORS[index % CHART_COLORS.length]}
                      />
                    ))}
                  </Pie>
                  <RechartsTooltip formatter={(value, name) => [`${value} rows`, name]} />
                  <Legend layout="horizontal" verticalAlign="bottom" align="center" />
                </PieChart>
              </ResponsiveContainer>
            </Paper>
          </Stack>
        </Grid>

        <Grid size={12}>
          <Accordion
            defaultExpanded={false}
            disableGutters
            sx={{ '&:before': { display: 'none' } }}
            data-testid="overview-advanced-charts"
          >
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Typography variant="h2" sx={{ typography: 'subtitle1', fontWeight: 600 }}>
                Advanced: temperature distribution
              </Typography>
            </AccordionSummary>
            <AccordionDetails>
              <Paper sx={{ p: 3, height: 350 }} elevation={0}>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                  Histogram of stored temperature_k bins — not a calorimetry posterior.
                </Typography>
                <ResponsiveContainer width="100%" height="85%">
                  <BarChart data={temperatureData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="range" />
                    <YAxis />
                    <RechartsTooltip />
                    <Legend />
                    <Bar dataKey="count" fill="#8884d8" name="Experiment Count" />
                  </BarChart>
                </ResponsiveContainer>
              </Paper>
            </AccordionDetails>
          </Accordion>
        </Grid>
      </Grid>
    </>
  );
}
