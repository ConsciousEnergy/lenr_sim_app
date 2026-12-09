/**
 * TheoryDocumentationPanel.test.jsx
 * Phase 4.3: Component tests for updated formula displays.
 * Asserts: P_1s ≈ 1.125×10⁻¹⁵ + proxy OOM (not 5×10⁻³), "Delocalized Interface Electrons" (not "Halo Electrons"),
 * nuclear radius 5 fm.
 */

import React from 'react';
import { render, screen } from '../../tests/test-utils';
import TheoryDocumentationPanel from './TheoryDocumentationPanel';

describe('TheoryDocumentationPanel', () => {
  test('renders normalized 1s comparator and cubic proxy overlap values', () => {
    render(<TheoryDocumentationPanel />);
    // Correct formula: P_1s ≈ 1.125 × 10⁻¹⁵ / proxy OOM (not the old 5×10⁻³)
    expect(screen.getByText(/1\.125\s*×\s*10⁻¹⁵/)).toBeInTheDocument();
    expect(screen.getByText(/8\.435\s*×\s*10⁻¹⁶/)).toBeInTheDocument();
  });

  test('does not display incorrect P_overlap value 5×10⁻³', () => {
    render(<TheoryDocumentationPanel />);
    expect(screen.queryByText(/5 × 10⁻³/)).not.toBeInTheDocument();
  });

  test('renders Delocalized Interface Electrons (not Halo Electrons)', () => {
    render(<TheoryDocumentationPanel />);
    expect(screen.getByText('2. Delocalized Interface Electrons')).toBeInTheDocument();
    expect(screen.getByText(/Delocalized Interface Electrons are weakly bound electrons/)).toBeInTheDocument();
    expect(screen.queryByText(/Halo Electrons/)).not.toBeInTheDocument();
  });

  test('renders nuclear radius 5 fm', () => {
    render(<TheoryDocumentationPanel />);
    expect(screen.getByText(/rₙ = 5 fm \(nuclear core radius\)/)).toBeInTheDocument();
  });

  test('renders Unified LENR Theoretical Framework header', () => {
    render(<TheoryDocumentationPanel />);
    expect(screen.getByText('Unified LENR Theoretical Framework')).toBeInTheDocument();
  });

  test('marks Poisson–Schrödinger / FEM as aspirational, not live on beta', () => {
    render(<TheoryDocumentationPanel />);
    const honesty = screen.getByTestId('theory-docs-honesty');
    expect(honesty).toHaveTextContent(/aspirational research method/i);
    expect(honesty).toHaveTextContent(/not deployed/i);
    expect(honesty).toHaveTextContent(/WKB\/Gamow/i);
  });
});
