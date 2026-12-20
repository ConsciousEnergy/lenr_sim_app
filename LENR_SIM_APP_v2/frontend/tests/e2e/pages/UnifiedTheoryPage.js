/**
 * Page object for the Unified Theory route, which also hosts the Theory Testbed.
 *
 * "Theory Testbed" is not a route of its own - it is tab index 4 of
 * /unified-theory, reachable directly via ?tab=testbed. The page has two
 * independent run actions that fill different data sources, which is the crux of
 * the navigation loop this spec suite guards:
 *   - "Run Physics Simulation" -> simulationResult  (Bubble Collapse tab)
 *   - "Run Selected Theories"  -> theoryResult      (Theory Summary tab)
 */
export class UnifiedTheoryPage {
  constructor(page) {
    this.page = page;
  }

  async goto() {
    await this.page.goto('/unified-theory');
  }

  async gotoVisualization() {
    await this.page.goto('/unified-theory?tab=visualization');
  }

  async gotoTestbed() {
    await this.page.goto('/unified-theory?tab=testbed');
  }

  /** #409 M5 — 3D Visual tab canvas + VIZ-01 scrubber. */
  visualizationCanvas() {
    return this.page.locator('canvas').first();
  }

  timelineControls() {
    return this.page.getByTestId('bubble-lattice-timeline-controls');
  }

  scrubber() {
    return this.page.getByTestId('ublv-scrubber');
  }

  mobileTierChip() {
    return this.page.getByTestId('ublv-mobile-tier-chip');
  }

  /** Fills simulationResult. Does NOT populate the Theory Summary tab. */
  runSimulationButton() {
    return this.page.getByRole('button', {
      name: /run physics simulation|calculating/i,
    });
  }

  /** Fills theoryResult, which is what the Theory Summary tab reads. */
  runTheoriesButton() {
    return this.page.getByRole('button', {
      name: /run selected theories|run coupled pipeline/i,
    });
  }

  /** Appears only after theories have run; closes the round trip. */
  viewInAdvancedAnalysisLink() {
    return this.page.getByRole('link', { name: /view in advanced analysis/i });
  }

  async runTheories() {
    await this.runTheoriesButton().click();
  }

  tab(name) {
    return this.page.getByRole('tab', { name });
  }

  async openEnhancementTimeline() {
    await this.tab(/enhancement timeline/i).click();
  }

  async openResults() {
    await this.tab(/^results$/i).click();
  }

  detailLevel(name) {
    return this.page.getByRole('button', { name: new RegExp(`^${name}$`, 'i') });
  }

  async selectDetailLevel(name) {
    await this.detailLevel(name).click();
  }

  async expandFormalAudit() {
    const expander = this.page.getByTestId('formal-audit-details').getByRole('button').first();
    if (await expander.getAttribute('aria-expanded') !== 'true') {
      await expander.click();
    }
  }

  /** Engine legend, electrolyte, and sliders live under collapsed Case details. */
  async openCaseDetails() {
    const expander = this.page.getByRole('button', { name: /case details/i });
    await expander.scrollIntoViewIfNeeded();
    if (await expander.getAttribute('aria-expanded') !== 'true') {
      await expander.click();
    }
    await this.page.getByTestId('unified-case-details').getByText('Electrolyte System').waitFor();
  }

  firstResultCard() {
    return this.page.getByTestId('first-result-card');
  }

  /**
   * Legend entry of the enhancement chart. Recharts renders nothing at all when
   * its container resolves to zero height, so asserting a legend label is what
   * catches a silently collapsed chart.
   */
  enhancementLegendEntry(name) {
    return this.page.getByText(name, { exact: true });
  }

  collapseTrajectoryHeading() {
    return this.page.getByText(/integrated collapse trajectory/i);
  }

  saturationBanner() {
    return this.page.getByText(/samples exceed the/i);
  }

  enhancementWaterfall() {
    return this.page.getByTestId('enhancement-waterfall');
  }

  predictionReadoutPanel() {
    return this.page.getByTestId('prediction-readout-panel');
  }

  openQuestionsVirtualLab() {
    return this.page.getByTestId('open-questions-virtual-lab');
  }

  /** WH-ENP-01 coupled ledger panel inside the virtual lab. */
  whPanel() {
    return this.page.getByTestId('wh-enp-01-panel');
  }

  channelDag() {
    return this.page.getByTestId('wh-channel-dag');
  }

  scenarioControls() {
    return this.page.getByTestId('wh-scenario-controls');
  }

  scenarioSelect(label) {
    return this.scenarioControls().getByLabel(label);
  }

  remainderVector() {
    return this.page.getByTestId('wh-remainder-vector');
  }

  unlicensedNcohChip() {
    return this.page.getByText(/unlicensed by EQ-WH-DICKE-N-01/);
  }

  franckCondonChart() {
    return this.page.getByTestId('wh-franck-condon-chart');
  }

  /** Either the R3F canvas wrapper or its text fallback (no WebGL). */
  tscScene() {
    return this.page.getByTestId('tsc-cluster-scene');
  }

  tscSceneFallback() {
    return this.page.getByTestId('tsc-cluster-scene-fallback');
  }

  tscSceneOrFallback() {
    return this.tscScene().or(this.tscSceneFallback());
  }

  collapseSlider() {
    return this.page.getByRole('slider', { name: /TSC collapse/i });
  }

  logScaleToggle() {
    return this.page.getByRole('switch', { name: /log-scale radii/i });
  }

  /** Collapsible summary of group winners and excluded overlapping theories. */
  compositionSummary() {
    return this.page.getByText(/how this was composed/i);
  }

  excludedOverlapNotice() {
    return this.page.getByText(/excluded as overlapping alternatives/i);
  }

  /**
   * Full inventory of registered modules, fed from /api/physics/theories.
   * MUI wraps an AccordionSummary in its own heading element, so target the
   * expandable control rather than the heading to stay unambiguous.
   */
  registeredModulesSection() {
    return this.page.getByRole('button', { name: /registered theory modules/i });
  }
}
