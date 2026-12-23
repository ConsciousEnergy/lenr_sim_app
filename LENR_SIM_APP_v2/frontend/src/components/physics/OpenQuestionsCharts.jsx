/**
 * Open-questions virtual lab charts. Q1 uses energy flow; Q2/Q3 use log bars.
 */
import React from 'react';
import { Box, Typography } from '@mui/material';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import EnergyPartitionFlow from './EnergyPartitionFlow';
import { formatCompact } from '../../utils/formatCompact';
import { finiteNumber } from '../../utils/pressureReportingLabels';

const OPEN_COLOR = '#c62828';
const SPEC_COLOR = '#ef6c00';
const REF_COLOR = '#1565c0';

function ChartFrame({ title, children, testId, caption }) {
  return (
    <Box sx={{ width: '100%', height: caption ? 250 : 220, mb: 2 }} data-testid={testId}>
      <Typography variant="caption" color="text.secondary">{title}</Typography>
      <ResponsiveContainer width="100%" height={caption ? '80%' : '90%'}>
        {children}
      </ResponsiveContainer>
      {caption && (
        <Typography variant="caption" color="text.secondary" display="block">{caption}</Typography>
      )}
    </Box>
  );
}

/**
 * Franck–Condon log10 P_N vs Huang–Rhys S, straight from the API arrays.
 * Renders nothing when the backend did not supply the grid.
 */
function FranckCondonChart({ franckCondon }) {
  const sGrid = franckCondon?.s_grid;
  const logP = franckCondon?.log10_p_n;
  if (!Array.isArray(sGrid) || !Array.isArray(logP) || sGrid.length === 0 || sGrid.length !== logP.length) {
    return null;
  }
  const data = sGrid.map((s, index) => ({ s: Number(s), log10_p_n: Number(logP[index]) }));
  const target = Number(franckCondon.target_log10);
  const hasTarget = Number.isFinite(target);
  const caption = [
    franckCondon.s_min_for_target != null
      ? `S_min for target ${formatCompact(franckCondon.s_min_for_target)}`
      : 'S_min for target not supplied',
    franckCondon.phonon_order_N != null ? `phonon order N ${formatCompact(franckCondon.phonon_order_N)}` : null,
    'relaxation energy ≈ Q',
    `meets target: ${franckCondon.meets_target ? 'yes' : 'no'} (OPEN)`,
  ].filter(Boolean).join(' · ');

  return (
    <ChartFrame
      title="Franck–Condon log10 P_N vs Huang–Rhys S (model assumption; target −11)"
      testId="wh-franck-condon-chart"
      caption={caption}
    >
      <LineChart data={data} margin={{ left: 20, right: 20, top: 8 }}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis
          dataKey="s"
          type="number"
          scale="log"
          domain={['dataMin', 'dataMax']}
          ticks={data.map((row) => row.s)}
          tickFormatter={formatCompact}
        />
        <YAxis tickFormatter={formatCompact} width={70} />
        <Tooltip formatter={(value) => formatCompact(value)} labelFormatter={(label) => `S = ${formatCompact(label)}`} />
        <Line type="monotone" dataKey="log10_p_n" name="log10 P_N" stroke={SPEC_COLOR} dot />
        {hasTarget && (
          <ReferenceLine
            y={target}
            stroke={OPEN_COLOR}
            strokeDasharray="4 4"
            ifOverflow="extendDomain"
            label={{ value: `target ${formatCompact(target)}`, position: 'insideTopRight', fill: OPEN_COLOR, fontSize: 11 }}
          />
        )}
      </LineChart>
    </ChartFrame>
  );
}

export default function OpenQuestionsCharts({ openQuestions }) {
  const oq = openQuestions || {};
  if (oq.route_mode === 'local_fallback') return null;

  const part = oq.q_mev_gap?.energy_partition_mev || {};

  const branch = oq.q_radiation?.assumed_branching || { he4: 1, n: 1e-11, gamma: 0 };
  const ulLog10 = oq.q_radiation?.detector_ul_log10;
  const radData = [
    { name: 'vacuum D+D n', log10: -0.3, fill: REF_COLOR },
    { name: 'scenario n', log10: Math.log10(Math.max(branch.n || 1e-11, 1e-30)), fill: SPEC_COLOR },
    { name: 'scenario gamma', log10: Math.log10(Math.max(branch.gamma || 1e-12, 1e-30)), fill: SPEC_COLOR },
  ];
  const boundLog = oq.working_hypothesis?.q2?.derived_bound;
  if (boundLog && boundLog.meets_target === false) {
    radData.push({ name: 'derived harmonic Γ', log10: -30, fill: OPEN_COLOR });
  }
  if (ulLog10 != null && Number.isFinite(ulLog10)) {
    radData.push({ name: 'detector UL', log10: ulLog10, fill: OPEN_COLOR });
  } else {
    radData.push({ name: 'detector UL (no ingest)', log10: -6, fill: OPEN_COLOR });
  }
  radData.push({ name: 'open target 1e11', log10: 11, fill: REF_COLOR });

  const rateData = buildRateData(oq);

  const engines = buildEngineData(oq.composition);

  const mhdData = [
    { name: 'bubble/surface', valid: 1, invalid: 0 },
    { name: 'nuclear fm', valid: 0, invalid: 1 },
  ];

  return (
    <Box>
      <EnergyPartitionFlow partition={part} />

      <ChartFrame title="Q2 log10 branching (assumed scenario vs derived harmonic bound vs 10^11 target)">
        <BarChart data={radData} layout="vertical" margin={{ left: 110 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis type="number" />
          <YAxis type="category" dataKey="name" width={100} />
          <Tooltip />
          <Bar dataKey="log10">
            {radData.map((row) => (
              <Cell key={row.name} fill={row.fill} />
            ))}
          </Bar>
        </BarChart>
      </ChartFrame>

      <ChartFrame title="Q3 log10 N_events vs 1-event (modes replace, not a product)">
        <BarChart data={rateData} layout="vertical" margin={{ left: 110 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis type="number" />
          <YAxis type="category" dataKey="name" width={100} />
          <Tooltip />
          <Bar dataKey="log10">
            {rateData.map((row) => (
              <Cell key={row.name} fill={row.fill} />
            ))}
          </Bar>
        </BarChart>
      </ChartFrame>

      <FranckCondonChart franckCondon={oq.working_hypothesis?.q2?.franck_condon} />

      {engines.length > 0 && (
        <ChartFrame title="Composition engines (illegal product is pedagogy only)">
          <BarChart data={engines}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis scale="log" domain={['auto', 'auto']} />
            <Tooltip />
            <Bar dataKey="value">
              {engines.map((row) => (
                <Cell
                  key={row.name}
                  fill={row.name === 'illegal product' ? OPEN_COLOR : REF_COLOR}
                />
              ))}
            </Bar>
          </BarChart>
        </ChartFrame>
      )}

      <ChartFrame title="MHD continuum ladder (Ha not claimed at fm)">
        <BarChart data={mhdData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="name" />
          <YAxis hide />
          <Legend />
          <Bar dataKey="valid" stackId="a" fill={REF_COLOR} />
          <Bar dataKey="invalid" stackId="a" fill={OPEN_COLOR} />
        </BarChart>
      </ChartFrame>

      <Typography variant="caption" color="text.secondary">
        Sobol intervals are not calorimetry SNR. 3D gamma sprites are not measured rates.
      </Typography>
    </Box>
  );
}

/** Q3 log10 N_events rows. Exported for tests. */
export function buildRateData(oq) {
  const n2 = finiteNumber(oq.q_statistical?.n_events_log10_two_body);
  const when = oq.when || {};
  const trappedLog10 = when.trapped_state_log10_n;
  const threeBodyLog10 = when.three_body_log10_n;
  const activeLog10 = when.active_mode_log10_n;
  const rateData = [
    // Missing benchmark is labelled n/a with no bar, not drawn at 10^0 or 10^-40
    n2 != null
      ? { name: 'Paper benchmark', log10: n2, fill: REF_COLOR }
      : { name: 'Paper benchmark (n/a)', log10: null, fill: REF_COLOR },
    { name: '1-event', log10: 0, fill: OPEN_COLOR },
  ];
  if (trappedLog10 != null && Number.isFinite(trappedLog10)) {
    rateData.push({ name: 'trapped_state', log10: trappedLog10, fill: SPEC_COLOR });
  }
  if (threeBodyLog10 != null && Number.isFinite(threeBodyLog10)) {
    rateData.push({ name: 'three_body', log10: threeBodyLog10, fill: SPEC_COLOR });
  } else if (
    oq.rate_mode === 'trapped_state'
    && activeLog10 != null
    && Number.isFinite(Number(activeLog10))
  ) {
    rateData.push({ name: 'trapped_state (active)', log10: Number(activeLog10), fill: SPEC_COLOR });
  }
  if (
    when.active_expected_events?.status === 'computed'
    && activeLog10 != null
    && Number.isFinite(Number(activeLog10))
    && oq.rate_mode !== 'trapped_state'
  ) {
    rateData.push({ name: 'active run', log10: Number(activeLog10), fill: SPEC_COLOR });
  }
  return rateData;
}

/** Composition engine bars (log axis): missing and non-positive values are skipped. */
export function buildEngineData(composition) {
  const comp = composition || {};
  return [
    { name: 'pipeline', value: finiteNumber(comp.pipeline_combined_enhancement) },
    { name: 'bubble', value: finiteNumber(comp.bubble_peak_enhancement) },
    { name: 'legacy', value: finiteNumber(comp.legacy_geometric_mean) },
    { name: 'illegal product', value: finiteNumber(comp.illegal_product) },
  ].filter((row) => row.value != null && row.value > 0);
}
