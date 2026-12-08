/**
 * ENG-01/02 heat-bridge honesty chips — labels only; no invented heat.
 */
import React from 'react';
import { render, screen } from '../../tests/test-utils';
import HeatBridgeHonestyChips, {
  LETTS_OFF_PROTOCOL_BANNER,
  MODEL_Q_NE_LITERATURE_Q,
  UNIFIED_NULL_BANNER,
  resolveHeatBridgeHonesty,
} from './HeatBridgeHonestyChips';

const NULL_BRIDGE = {
  excess_heat: { value: 0, honesty_class: 'model_output', is_model_output: true },
  coupled_heat_he: {
    bridged: false,
    source: 'volumetric_reaction_rate',
    heating_mode: 'joule',
    honesty_class: 'model_output',
    model_q_ne_literature_q: true,
    unified_null_not_literature_residual: true,
    unified_null_on_literature_positive_cells: true,
    letts_off_protocol_dominance_gated: true,
    letts_gated_off_non_laser: true,
    lenr_proved: false,
    note: `${MODEL_Q_NE_LITERATURE_Q} ${UNIFIED_NULL_BANNER}`,
  },
};

const BRIDGED_BRIDGE = {
  excess_heat: { value: 1.0, honesty_class: 'model_output' },
  coupled_heat_he: {
    bridged: true,
    heating_mode: 'joule',
    model_q_ne_literature_q: true,
    unified_null_not_literature_residual: false,
    unified_null_on_literature_positive_cells: false,
    letts_off_protocol_dominance_gated: true,
    lenr_proved: false,
  },
};

describe('HeatBridgeHonestyChips', () => {
  test('resolveHeatBridgeHonesty flags null literature-positive cells + letts gate', () => {
    const honesty = resolveHeatBridgeHonesty(NULL_BRIDGE);
    expect(honesty.present).toBe(true);
    expect(honesty.modelQNeLiteratureQ).toBe(true);
    expect(honesty.unifiedNull).toBe(true);
    expect(honesty.literaturePositiveNull).toBe(true);
    expect(honesty.lettsGated).toBe(true);
    expect(honesty.lenrProvedFalse).toBe(true);
  });

  test('renders model Q ≠ literature Q, unified null, letts gated, locks', () => {
    render(<HeatBridgeHonestyChips observablesBridge={NULL_BRIDGE} />);
    expect(screen.getByTestId('heat-bridge-honesty-model-q'))
      .toHaveTextContent(/model Q ≠ literature Q/);
    expect(screen.getByTestId('heat-bridge-honesty-lit-null'))
      .toHaveTextContent(/unified null ≠ literature residual/);
    expect(screen.getByTestId('heat-bridge-honesty-letts'))
      .toHaveTextContent(/letts off-protocol gated/);
    expect(screen.getByTestId('heat-bridge-honesty-lenr-proved'))
      .toHaveTextContent('lenr_proved: false');
    expect(screen.getByTestId('heat-bridge-honesty-eq-open'))
      .toHaveTextContent(/EQ-OPEN stay OPEN/);
    expect(screen.getByTestId('heat-bridge-honesty-null-alert'))
      .toHaveTextContent(/algebraic or uncomputed null/);
    expect(MODEL_Q_NE_LITERATURE_Q).toMatch(/model Q ≠ literature Q/);
    expect(LETTS_OFF_PROTOCOL_BANNER).toMatch(/off-protocol/);
  });

  test('bridged nonzero still shows model Q ≠ literature Q + letts gate', () => {
    render(<HeatBridgeHonestyChips observablesBridge={BRIDGED_BRIDGE} />);
    expect(screen.getByTestId('heat-bridge-honesty-model-q')).toBeInTheDocument();
    expect(screen.getByTestId('heat-bridge-honesty-letts')).toBeInTheDocument();
    expect(screen.queryByTestId('heat-bridge-honesty-lit-null')).not.toBeInTheDocument();
    expect(screen.queryByTestId('heat-bridge-honesty-null-alert')).not.toBeInTheDocument();
  });

  test('returns null without bridge payload', () => {
    const { container } = render(<HeatBridgeHonestyChips observablesBridge={null} />);
    expect(container).toBeEmptyDOMElement();
  });

  test('never implies lenr_proved true', () => {
    render(<HeatBridgeHonestyChips observablesBridge={NULL_BRIDGE} />);
    expect(screen.queryByText(/lenr_proved:\s*true/i)).not.toBeInTheDocument();
  });
});
