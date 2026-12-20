/**
 * TheoryPaperPage.jsx
 * 
 * Displays the full Unified Theoretical Framework paper with corrections and improvements integrated.
 * This page makes the complete theoretical foundation accessible for contributors and researchers.
 * 
 * For beta launch on www.conscious.energy - accessible to all visitors for contribution and review.
 */

import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Box,
  Paper,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Divider,
  Chip,
  Stack,
  Alert,
  AlertTitle,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Button,
  useTheme,
  alpha,
  Tabs,
  Tab,
  Link as MuiLink
} from '@mui/material';
import Grid from '@mui/material/Grid';
import { Link as RouterLink } from 'react-router-dom';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import ScienceIcon from '@mui/icons-material/Science';
import FunctionsIcon from '@mui/icons-material/Functions';
import LibraryBooksIcon from '@mui/icons-material/LibraryBooks';
import DescriptionIcon from '@mui/icons-material/Description';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import AutoFixHighIcon from '@mui/icons-material/AutoFixHigh';
import EmailIcon from '@mui/icons-material/Email';
import GitHubIcon from '@mui/icons-material/GitHub';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import PlayArrowIcon from '@mui/icons-material/PlayArrow';
import Tooltip from '@mui/material/Tooltip';
import ReferencesSection from './theory-paper/ReferencesSection';
import ScienceEvidenceSection from './theory-paper/ScienceEvidenceSection';
import OpenChallengesSection from '../components/OpenChallengesSection';
import ResearchCrossLinks from '../components/research/ResearchCrossLinks';
import { APP_VERSION } from '../config/version';
import { FEEDBACK_EMAIL, PUBLIC_GITHUB_MAIN } from '../config/publicLinks';
import { track } from '../analytics/events';

function TabPanel({ children, value, index, ...other }) {
  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`paper-tabpanel-${index}`}
      aria-labelledby={`paper-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ py: 3 }}>{children}</Box>}
    </div>
  );
}

const TheoryPaperPage = () => {
  const theme = useTheme();
  const [expandedSection, setExpandedSection] = useState('abstract');
  const [tabValue, setTabValue] = useState(0);

  useEffect(() => {
    track.docsViewed({ slug: 'theory-paper', source: 'theory-paper' });
  }, []);

  const handleChange = (section) => (event, isExpanded) => {
    setExpandedSection(isExpanded ? section : false);
  };

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      <Paper elevation={3} sx={{ p: 4, borderRadius: 2 }}>
        {/* Header */}
        <Box sx={{ textAlign: 'center', mb: 4 }}>
          <Typography 
            variant="h3" 
            gutterBottom 
            sx={{ 
              fontWeight: 'bold',
              background: 'linear-gradient(90deg, #0d47a1, #1976d2, #4fc3f7, #fff176, #ffb74d, #e65100)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent'
            }}
          >
            A Computational Framework for Evaluating Proposed Low-Energy Nuclear Reaction Mechanisms in Hydrogen-Loaded Condensed Matter
          </Typography>
          
          <Box sx={{ mt: 3, mb: 2, textAlign: 'center', maxWidth: 760, mx: 'auto' }}>
            <Typography variant="subtitle2" sx={{ fontWeight: 'bold' }}>Authors</Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>
              Diadon Acs (lead, Conscious Energies); contributing Autonomous Intelligences:
              LENR-ARA/GPT-4, GPT-5.2, Sonnet 4.5, Sonnet 4.6, Opus 4.5, Opus 4.6, Opus 4.8,
              Gemini 2.5, Gemini 3.0, Grok 4.6, Composer (Cursor). See the Author Contributions &amp; AI Assistance statement below.
            </Typography>
            <Stack direction="row" spacing={2} justifyContent="center" flexWrap="wrap" useFlexGap>
              <Chip
                label="Organization: Conscious Energies"
                size="small"
                color="secondary"
                variant="outlined"
              />
              <Chip
                label={`Date: 2026-02-14 (revised 2026-12-18, Review 03/07 honesty sync, v${APP_VERSION})`}
                size="small"
                variant="outlined"
                data-testid="manuscript-revision-chip"
              />
            </Stack>
          </Box>
          <Stack direction="row" spacing={1} justifyContent="center" sx={{ mb: 2 }}>
            <Chip label="Established Physics" size="small" color="success" variant="outlined" />
            <Chip label="Empirical LENR Correlation" size="small" color="warning" variant="outlined" />
            <Chip label="Speculative/Exploratory" size="small" color="default" variant="outlined" />
            <Chip label="Modelled / Contested Hydro" size="small" color="info" variant="outlined" />
            <Chip label="Aspirational" size="small" color="default" variant="outlined" />
            <Chip
              label="Liquid-phase Phase B (speculative)"
              size="small"
              color="default"
              variant="outlined"
              data-testid="manuscript-liquid-phase-hold-chip"
            />
          </Stack>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1, textAlign: 'center' }}>
            Manuscript claims are model estimates, not laboratory measurements.
            EQ-OPEN stay OPEN. lenr_proved stays false.
          </Typography>

          <Box
            component="details"
            data-testid="theory-paper-header-details"
            sx={{ mt: 2, textAlign: 'left' }}
          >
            <Box component="summary" sx={{ cursor: 'pointer' }}>
              <Typography component="span" variant="subtitle2" sx={{ fontWeight: 600 }}>
                Details
              </Typography>
            </Box>
            <Stack direction="row" spacing={1} sx={{ mt: 1 }} flexWrap="wrap" useFlexGap>
              <Chip
                label="AFFIRM Eligible = bookkeeping"
                size="small"
                color="default"
                variant="outlined"
                data-testid="manuscript-affirm-bookkeeping-chip"
              />
            </Stack>
            <Alert severity="info" sx={{ mt: 2, textAlign: 'left' }} data-testid="app-manuscript-version-map">
              <AlertTitle><strong>App / manuscript version map</strong></AlertTitle>
              <Typography variant="body2">
                Hosted application build: <strong>{APP_VERSION}</strong>. This manuscript revision
                label is <strong>v{APP_VERSION} (revised 2026-12-18, Review 03/07 honesty sync)</strong> —
                cite the build and revision date when reporting results. Markers are{' '}
                <strong>{APP_VERSION}</strong> (heading unchanged; not bumped here); no speculative→EMP upgrades; all{' '}
                <code>EQ-OPEN-*</code> remain OPEN; <code>lenr_proved</code> stays false; AFFIRM Eligible is bookkeeping only.
                Release / Prefer-merge chronology lives in the versioned Supplementary Methods companion, not in the
                core scientific front matter. A negative rate-budget determination (for example{' '}
                <code>BUDGET_DOES_NOT_CLOSE</code>) is a readable scientific no-result under stated caps — not a blank
                failure and not empirical proof against every mechanism class.
              </Typography>
            </Alert>
          </Box>

          <Box sx={{ mt: 2, textAlign: 'left' }}>
            <ResearchCrossLinks current="theory-paper" testId="theory-paper-research-crosslinks" />
          </Box>

          <Alert severity="info" sx={{ mt: 3, textAlign: 'left' }}>
            <AlertTitle><strong>Note for Contributors</strong></AlertTitle>
            <Typography variant="body2">
              This paper includes all mathematical corrections and theoretical enhancements. 
              Sections marked with <CheckCircleIcon sx={{ fontSize: 14, verticalAlign: 'middle' }} /> have been 
              reviewed and corrected. Sections marked with <AutoFixHighIcon sx={{ fontSize: 14, verticalAlign: 'middle' }} /> 
              include enhancements added during review.
            </Typography>
          </Alert>

          <Alert severity="warning" sx={{ mt: 2, textAlign: 'left' }}>
            <AlertTitle><strong>Author Contributions &amp; AI Assistance</strong></AlertTitle>
            <Typography variant="body2" paragraph>
              <strong>Diadon Acs</strong> (Conscious Energies) directs this research, sets its scientific
              direction, and is solely accountable for its content, claims, and conclusions. The listed
              Autonomous Intelligences (the GPT, Claude/Sonnet/Opus, Gemini, and xAI/Grok
              model families, and Composer in Cursor) assisted with literature compilation, mathematical derivation and verification,
              simulation code, manuscript drafting, and multi-agent review under the human author's direction
              and review.
            </Typography>
            <Typography variant="body2" paragraph>
              Listing AI systems as contributors is unconventional and not accepted by all venues; it is
              disclosed here deliberately, in the interest of honesty, credit, and reproducibility, rather
              than to assert independent agency or authorship rights. All AI-assisted derivations were
              checked by the human author, and every quantitative claim is governed by the claim-tier and
              evidence-class labels described above and in the Reaction-Rate Engine governance panel.
            </Typography>
            <Typography variant="body2">
              Multi-body lattice–bubble constructions in this framework are <strong>exploratory models</strong>,
              not empirically validated nuclear-engineering predictions. Experimental correlations and
              speculative mechanisms are labeled separately.
            </Typography>
          </Alert>

          {/* Key Equations Quick Reference Panel */}
          <Paper 
            sx={{ 
              mt: 4, 
              p: 3, 
              bgcolor: alpha(theme.palette.primary.main, 0.05),
              border: `1px solid ${alpha(theme.palette.primary.main, 0.2)}`,
              borderRadius: 2
            }}
          >
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2, gap: 1 }}>
              <FunctionsIcon color="primary" />
              <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                Key Equations Quick Reference
              </Typography>
              <Tooltip title="Most of these equations have a direct counterpart in the live beta engine (WKB/Gamow, RP/KM). Some mechanisms use phenomenological multipliers. Poisson–Schrödinger / FEM continuum coupling is aspirational research — not solved self-consistently and not deployed on the public beta. Click 'Try it' only for implemented paths.">
                <InfoOutlinedIcon sx={{ fontSize: 18, color: 'text.secondary' }} />
              </Tooltip>
            </Box>

            <Grid container spacing={2}>
              {/* Gamow Tunneling */}
              <Grid size={{ xs: 12, md: 6, lg: 4 }}>
                <Paper sx={{ p: 2, height: '100%' }}>
                  <Typography variant="subtitle2" color="primary" gutterBottom>
                    Gamow Tunneling Probability
                  </Typography>
                  <Box sx={{ p: 1.5, bgcolor: 'background.default', borderRadius: 1, mb: 1, fontFamily: 'monospace', fontSize: '0.85rem' }}>
                    P = exp(-2πη)
                  </Box>
                  <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
                    η = Z₁Z₂e²/(4πε₀ℏv) is the Sommerfeld parameter
                  </Typography>
                  <Button 
                    size="small" 
                    startIcon={<PlayArrowIcon />}
                    component={RouterLink}
                    to="/unified-theory?tab=tunneling"
                    sx={{ mt: 1 }}
                  >
                    Try it
                  </Button>
                </Paper>
              </Grid>

              {/* Screening Enhancement */}
              <Grid size={{ xs: 12, md: 6, lg: 4 }}>
                <Paper sx={{ p: 2, height: '100%' }}>
                  <Typography variant="subtitle2" color="primary" gutterBottom>
                    Screening Enhancement
                  </Typography>
                  <Box sx={{ p: 1.5, bgcolor: 'background.default', borderRadius: 1, mb: 1, fontFamily: 'monospace', fontSize: '0.85rem' }}>
                    f = exp(πη·Uₑ/E)
                  </Box>
                  <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
                    Assenbaum–Rolfs form. Algebraic gate Uₑ &lt; E (EQ-ASSEN-DOM-01) is
                    weaker than the F07 accuracy license Uₑ/E ≤ ε (EQ-ASSEN-ACC-01;
                    ε=0.1 model assumption). Outside the accuracy regime the companion
                    returns approximation-not-licensed and emits no physical Assenbaum
                    enhancement (sensitivity bookkeeping only). Material Uₑ ranges are
                    RR-007 cited priors (distinct from algebraic and accuracy domains).
                  </Typography>
                  <Button 
                    size="small" 
                    startIcon={<PlayArrowIcon />}
                    component={RouterLink}
                    to="/unified-theory?tab=screening"
                    sx={{ mt: 1 }}
                  >
                    Try it
                  </Button>
                </Paper>
              </Grid>

              {/* Casimir Effect */}
              <Grid size={{ xs: 12, md: 6, lg: 4 }}>
                <Paper sx={{ p: 2, height: '100%' }}>
                  <Typography variant="subtitle2" color="primary" gutterBottom>
                    Casimir Effect
                  </Typography>
                  <Box sx={{ p: 1.5, bgcolor: 'background.default', borderRadius: 1, mb: 1, fontFamily: 'monospace', fontSize: '0.85rem' }}>
                    F = -π²ℏcA/(240d⁴)
                  </Box>
                  <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
                    A = plate area (m²), d = separation (m)
                  </Typography>
                  <Button 
                    size="small" 
                    startIcon={<PlayArrowIcon />}
                    component={RouterLink}
                    to="/unified-theory?tab=casimir"
                    sx={{ mt: 1 }}
                  >
                    Try it
                  </Button>
                </Paper>
              </Grid>

              {/* Rayleigh Collapse */}
              <Grid size={{ xs: 12, md: 6, lg: 4 }}>
                <Paper sx={{ p: 2, height: '100%' }}>
                  <Typography variant="subtitle2" color="primary" gutterBottom>
                    Rayleigh Collapse Time
                  </Typography>
                  <Box sx={{ p: 1.5, bgcolor: 'background.default', borderRadius: 1, mb: 1, fontFamily: 'monospace', fontSize: '0.85rem' }}>
                    tᵣ = 0.915·R₀√(ρ/ΔP)
                  </Box>
                  <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
                    R₀ = initial cavity radius, ρ = liquid density, ΔP = P∞ − P_cavity (far-field liquid pressure minus cavity-interior pressure)
                  </Typography>
                  <Button 
                    size="small" 
                    startIcon={<PlayArrowIcon />}
                    component={RouterLink}
                    to="/unified-theory?tab=bubble-dynamics"
                    sx={{ mt: 1 }}
                  >
                    Try it
                  </Button>
                </Paper>
              </Grid>

              {/* Gamow Energy */}
              <Grid size={{ xs: 12, md: 6, lg: 4 }}>
                <Paper sx={{ p: 2, height: '100%' }}>
                  <Typography variant="subtitle2" color="primary" gutterBottom>
                    Gamow Energy
                  </Typography>
                  <Box sx={{ p: 1.5, bgcolor: 'background.default', borderRadius: 1, mb: 1, fontFamily: 'monospace', fontSize: '0.85rem' }}>
                    Eɢ = 2μc²(παZ₁Z₂)²
                  </Box>
                  <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
                    μ = reduced mass, α = fine structure constant
                  </Typography>
                  <Button 
                    size="small" 
                    startIcon={<PlayArrowIcon />}
                    component={RouterLink}
                    to="/unified-theory?tab=fusion"
                    sx={{ mt: 1 }}
                  >
                    Try it
                  </Button>
                </Paper>
              </Grid>

              {/* Reaction Rate */}
              <Grid size={{ xs: 12, md: 6, lg: 4 }}>
                <Paper sx={{ p: 2, height: '100%' }}>
                  <Typography variant="subtitle2" color="primary" gutterBottom>
                    Thermal Cross Section
                  </Typography>
                  <Box sx={{ p: 1.5, bgcolor: 'background.default', borderRadius: 1, mb: 1, fontFamily: 'monospace', fontSize: '0.85rem' }}>
                    σ(E) = S(E)/E·exp[−√(E_G/E)]
                  </Box>
                  <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
                    S(E) = astrophysical S-factor (keV·barn)
                  </Typography>
                  <Button 
                    size="small" 
                    startIcon={<PlayArrowIcon />}
                    component={RouterLink}
                    to="/unified-theory?tab=reactions"
                    sx={{ mt: 1 }}
                  >
                    Try it
                  </Button>
                </Paper>
              </Grid>
            </Grid>

            <Box sx={{ mt: 3, textAlign: 'center' }}>
              <Button
                component={RouterLink}
                to="/documentation"
                variant="outlined"
                size="small"
              >
                View Complete Physics Documentation
              </Button>
            </Box>
          </Paper>
        </Box>

        <Divider sx={{ my: 4 }} />

        {/* Navigation Tabs */}
        <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
          <Tabs 
            value={tabValue} 
            onChange={handleTabChange} 
            variant="scrollable"
            scrollButtons="auto"
            aria-label="paper sections"
          >
            <Tab icon={<DescriptionIcon />} label="Full Paper" iconPosition="start" />
            <Tab icon={<AutoFixHighIcon />} label="Corrections & Improvements" iconPosition="start" />
            <Tab icon={<LibraryBooksIcon />} label="References" iconPosition="start" />
          </Tabs>
        </Box>

        {/* Tab 0: Full Paper */}
        <TabPanel value={tabValue} index={0}>
          {/* Abstract */}
          <Accordion expanded={expandedSection === 'abstract'} onChange={handleChange('abstract')}>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                Abstract
              </Typography>
            </AccordionSummary>
            <AccordionDetails>
              <Typography variant="body1" paragraph>
                We present an open computational framework for evaluating proposed LENR mechanisms. It compares
                bubble dynamics, screening assumptions and nuclear transition models against reaction-rate
                requirements and experimental observables. The calculations identify assumptions that require
                independent tests. The current models have yet to demonstrate a mechanism that quantitatively
                accounts for reported anomalous heat under ordinary lattice conditions.
              </Typography>
              <Typography variant="body2" color="text.secondary" paragraph>
                Honesty locks retained outside the abstract: Lean records non-closure / bounds under stated
                assumptions; it does <strong>not</strong> prove LENR (<code>lenr_proved = false</code>). All five{' '}
                <code>EQ-OPEN-*</code> obligations remain open. Implemented equations, sensitivity scenarios, and
                planned continuum solvers are listed separately in §3.
              </Typography>
            </AccordionDetails>
          </Accordion>

          {/* Introduction */}
          <Accordion expanded={expandedSection === 'introduction'} onChange={handleChange('introduction')}>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                  1. Introduction
                </Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', mt: 2 }}>
                1.1 Background and Challenges
              </Typography>
              <Typography variant="body1" paragraph>
                Low-Energy Nuclear Reactions (LENR) refer to nuclear processes hypothesized to occur at or near room 
                temperature and pressure, challenging the conventional high-energy paradigm of nuclear fusion or fission. 
                Over the past several decades, experiments have reported:
              </Typography>
              <List>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="success" /></ListItemIcon>
                  <ListItemText 
                    primary="Anomalous Heat Generation" 
                    secondary="Measured energy outputs exceeding what chemical processes alone can produce"
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="success" /></ListItemIcon>
                  <ListItemText 
                    primary="Isotopic Transmutations" 
                    secondary="Conversion of elements without the high-energy nuclear by-products usually observed"
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="success" /></ListItemIcon>
                  <ListItemText 
                    primary="Minimal Radiation" 
                    secondary="Comparatively negligible ionizing radiation despite evidence of nuclear-scale events"
                  />
                </ListItem>
              </List>

              <Typography variant="body1" paragraph sx={{ mt: 2 }}>
                However, the field faces two major hurdles:
              </Typography>
              <List>
                <ListItem>
                  <ListItemText 
                    primary="Reproducibility" 
                    secondary="Varying experimental conditions lead to inconsistent results across different laboratories"
                  />
                </ListItem>
                <ListItem>
                  <ListItemText 
                    primary="Theoretical Fragmentation" 
                    secondary="Absence of a unifying theoretical and mathematical framework that convincingly explains the diverse observed phenomena"
                  />
                </ListItem>
              </List>

              <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', mt: 3 }}>
                1.2 Objectives
              </Typography>
              <Typography variant="body1" paragraph>
                This paper aims to:
              </Typography>
              <List>
                <ListItem>
                  <ListItemText 
                    primary="1. Unify Diverse Phenomena" 
                    secondary="Integrate Rydberg Matter (RM), halo electrons, double-layer QED, Casimir effect, the Oppenheimer-Phillips process, and quantum tunneling enhancements into a single LENR model"
                  />
                </ListItem>
                <ListItem>
                  <ListItemText 
                    primary="2. Quantify Mechanisms" 
                    secondary="Use detailed mathematical formulations, computational simulations, and statistical analysis to quantify each key mechanism"
                  />
                </ListItem>
                <ListItem>
                  <ListItemText 
                    primary="3. Propose Reproducible Protocols" 
                    secondary="Offer experimental procedures and theoretical guidelines that can be scaled for industrial or commercial LENR applications"
                  />
                </ListItem>
              </List>
            </AccordionDetails>
          </Accordion>

          {/* Section 2: Theoretical Framework */}
          <Accordion expanded={expandedSection === 'section2'} onChange={handleChange('section2')}>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <ScienceIcon color="primary" />
                <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                  2. Theoretical Framework
                </Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              {/* 2.1 Rydberg Matter */}
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', mt: 2 }}>
                  2.1 Rydberg Matter (RM) <CheckCircleIcon sx={{ fontSize: 18, color: 'success.main', verticalAlign: 'middle', ml: 1 }} />
                </Typography>
                <Typography variant="body1" paragraph>
                  <strong>Definition:</strong> Rydberg Matter is a phase in which atoms or molecules occupy highly excited 
                  electronic states with extended orbitals.
                </Typography>

                <Paper sx={{ p: 2, bgcolor: 'background.default', borderRadius: 1, mb: 2 }}>
                  <Typography variant="subtitle2" gutterBottom color="text.secondary">Energy Calculation</Typography>
                  <Typography variant="body2" sx={{ fontFamily: 'monospace', mb: 1 }}>
                    E_n = -13.6 eV / n²
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    For n=10: E_10 = -0.136 eV, indicating a weaker binding energy than ground-state levels
                  </Typography>
                </Paper>

                <Alert severity="info" sx={{ mt: 2 }} data-testid="screening-domain-honesty-alert">
                  <AlertTitle><strong>Strong Screening (Thomas-Fermi) — domain-limited</strong> <AutoFixHighIcon sx={{ fontSize: 14, verticalAlign: 'middle' }} /></AlertTitle>
                  <Typography variant="body2" paragraph>
                    In LENR host materials, electron screening is typically <strong>strong</strong> (not Salpeter weak screening). Thomas-Fermi theory applies:
                  </Typography>
                  <Box sx={{ p: 1.5, bgcolor: 'background.paper', borderRadius: 1, fontFamily: 'monospace', fontSize: '0.85rem' }}>
                    V_screened(r) = (Ze²/4πε₀r) × exp(-k_TF × r)
                  </Box>
                  <Typography variant="body2" sx={{ mt: 1 }} paragraph>
                    where k_TF ≈ 10¹⁰ m⁻¹, giving a screening length λ_TF ≈ 0.1 nm for typical metal densities.
                  </Typography>
                  <Typography variant="body2">
                    Companion software uses the Assenbaum–Rolfs form f = exp(πη·Uₑ/E) with
                    cited material Uₑ ranges (RR-007). Algebraic applicability is Uₑ &lt; E
                    (EQ-ASSEN-DOM-01 / Lean Assenbaum). Physical Assenbaum output requires
                    the F07 accuracy license Uₑ/E ≤ ε (EQ-ASSEN-ACC-01; ε=0.1 model
                    assumption). Uₑ/E is reported as the expansion parameter of the
                    first-order form, not as an error bound on the enhancement; outside
                    that regime the kernel returns approximation-not-licensed and
                    physical_enhancement is null (the factor is omitted, not measured
                    absent). Thermal metal hosts usually sit outside
                    the accuracy regime. The adiabatic gas-target floor (~25 eV) is a
                    separate RR-007 anomalous-screening flag, not the Assenbaum predicate.
                  </Typography>
                </Alert>
              </Box>

              <Divider sx={{ my: 3 }} />

              {/* 2.2 Halo Electrons */}
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold' }}>
                  2.2 Delocalized Interface Electrons <CheckCircleIcon sx={{ fontSize: 18, color: 'success.main', verticalAlign: 'middle', ml: 1 }} />
                </Typography>
                <Typography variant="body1" paragraph>
                  <strong>Definition:</strong> Halo electrons are weakly bound electrons whose extended orbitals overlap 
                  significantly with nuclear wavefunctions.
                </Typography>

                <Alert severity="warning" sx={{ mt: 2 }}>
                  <AlertTitle><strong>Corrected Overlap Probability (R2-05)</strong> <AutoFixHighIcon sx={{ fontSize: 14, verticalAlign: 'middle' }} /></AlertTitle>
                  <Typography variant="body2" paragraph>
                    For orbital extension a = 10a₀ = 0.529 nm and nuclear core radius rₙ = 5 fm (hydrogenic 1s comparator):
                  </Typography>
                  <Box sx={{ p: 1.5, bgcolor: 'background.paper', borderRadius: 1, fontFamily: 'monospace', fontSize: '0.85rem', mb: 1 }}>
                    P_1s = 1 − e⁻²ˣ(1+2x+2x²) ≈ 1.125 × 10⁻¹⁵
                    <br />
                    P_proxy ≈ (rₙ/a)³ × exp(-2rₙ/a) ≈ 8.435 × 10⁻¹⁶ (OOM only)
                  </Box>
                  <Typography variant="caption" color="text.secondary">
                    <strong>Note:</strong> Normalized comparator ≠ cubic proxy; nonzero overlap is necessary in-model but not sufficient for energetically forbidden EC.
                  </Typography>
                </Alert>
              </Box>

              <Divider sx={{ my: 3 }} />

              {/* 2.3 Double-Layer QED */}
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold' }}>
                  2.3 Double-Layer QED Effects <AutoFixHighIcon sx={{ fontSize: 18, color: 'info.main', verticalAlign: 'middle', ml: 1 }} />
                </Typography>
                <Typography variant="body1" paragraph>
                  <strong>Definition:</strong> Charge separation at electrolyte or lattice interfaces can form high 
                  electric fields in thin double layers.
                </Typography>

                <Paper sx={{ p: 2, bgcolor: 'background.default', borderRadius: 1, mb: 2 }}>
                  <Typography variant="subtitle2" gutterBottom color="text.secondary">Field Calculation</Typography>
                  <Typography variant="body2" sx={{ fontFamily: 'monospace', mb: 1 }}>
                    E = ΔV/d = 0.1 V / 1 nm = 10⁸ V/m
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Field strengths up to 10⁸ V/m can significantly modify electron dynamics
                  </Typography>
                </Paper>

                <Alert severity="info" sx={{ mt: 2 }}>
                  <AlertTitle><strong>QED Lagrangian Foundation</strong> <AutoFixHighIcon sx={{ fontSize: 14, verticalAlign: 'middle' }} /></AlertTitle>
                  <Typography variant="body2">
                    The double-layer QED effects can be rigorously formulated using quantum electrodynamics in condensed matter. 
                    The fundamental QED Lagrangian includes field-matter coupling terms that explain how electromagnetic fields 
                    in double layers couple to lattice dynamics and influence nuclear processes.
                  </Typography>
                </Alert>
              </Box>

              <Divider sx={{ my: 3 }} />

              {/* 2.4 Storms' Hydroton / NAE */}
              <Box sx={{ mb: 3 }}>
                  <Typography variant="h6" sx={{ mt: 3, color: 'primary.main' }}>2.4 Storms' Hydroton and Nuclear Active Environment (NAE)</Typography>
                  <Alert severity="warning" sx={{ mb: 2 }}>
                    Hydroton is deprecated for default runtime scoring in v0.3.6-beta and retained only as legacy/archival context.
                  </Alert>
                  <Typography variant="body2" paragraph>
                    Edmund Storms proposes that LENR occurs within specific Nuclear Active Environments (NAE) — nano-scale cracks (~1 nm width) in metallic surfaces formed through repeated hydrogen loading/unloading cycles. Within these NAE sites, hydrogen atoms form the <strong>Hydroton</strong>: a linear covalent H-e-H-e-H chain (related to Rydberg matter and metallic hydrogen) that undergoes resonance-driven fusion.
                  </Typography>
                  <Typography variant="body2" paragraph>
                    The key physics: the chain vibrates at resonance frequency, and when kinetic energy aligns at a node, D+D → He-4 fusion occurs. Energy is released as a cascade of multiple lower-energy photons (each ~1-5 MeV) rather than a single 23.8 MeV gamma, explaining the absence of dangerous radiation. The reaction rate depends on gap fitness (Gaussian centered at 1 nm), loading factor, and resonance alignment probability via the Boltzmann factor exp(-ℏω/k_BT).
                  </Typography>
              </Box>

              <Divider sx={{ my: 3 }} />

              {/* 2.5 Casimir Effect */}
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold' }}>
                  2.5 Casimir Effect <CheckCircleIcon sx={{ fontSize: 18, color: 'success.main', verticalAlign: 'middle', ml: 1 }} />
                </Typography>
                <Typography variant="body1" paragraph>
                  <strong>Definition:</strong> Quantum vacuum fluctuations produce an attractive force between closely spaced 
                  conductive or dielectric surfaces.
                </Typography>

                <Alert severity="error" sx={{ mt: 2 }}>
                  <AlertTitle><strong>Corrected Force Calculation</strong> <AutoFixHighIcon sx={{ fontSize: 14, verticalAlign: 'middle' }} /></AlertTitle>
                  <Typography variant="body2" paragraph>
                    For area A = 1 μm² and separation d = 1 nm:
                  </Typography>
                  <Box sx={{ p: 1.5, bgcolor: 'background.paper', borderRadius: 1, fontFamily: 'monospace', fontSize: '0.85rem', mb: 1 }}>
                    F_Casimir = -(π²ℏc/240) × (A/d⁴) ≈ -1.3 × 10⁻³ N = -1.3 mN
                  </Box>
                  <Typography variant="caption" color="text.secondary">
                    <strong>Correction:</strong> Original estimate was -10⁻⁷ N (incorrect by 4 orders of magnitude). 
                    The primary ideal-plate force remains -1.3 mN. For |F| = 10⁻⁷ N, either A ≈ 7.69 × 10⁻¹⁷ m² 
                    (at d = 1 nm) or d ≈ 10.68 nm (at A = 1 μm²). Ideal parallel-plate model only.
                  </Typography>
                </Alert>

                <Alert severity="info" sx={{ mt: 2 }}>
                  <AlertTitle><strong>Coherence Length Scale</strong> <AutoFixHighIcon sx={{ fontSize: 14, verticalAlign: 'middle' }} /></AlertTitle>
                  <Typography variant="body2">
                    For coherent tunneling clusters: ξ = ℏv_F/ΔE ≈ 6.6 nm. This sets the scale for multi-body coherent 
                    effects in LENR systems.
                  </Typography>
                </Alert>
              </Box>

              <Divider sx={{ my: 3 }} />

              {/* 2.6 BEC */}
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold' }}>
                  2.6 Bose-Einstein Condensation (BEC) <CheckCircleIcon sx={{ fontSize: 18, color: 'success.main', verticalAlign: 'middle', ml: 1 }} />
                </Typography>
                <Typography variant="body1" paragraph>
                  <strong>Definition:</strong> Non-equilibrium BEC can occur when particles coalesce into a single quantum state under driven conditions, enabling 
                  coherent interactions.
                </Typography>

                <Alert severity="warning" sx={{ mt: 2 }}>
                  <AlertTitle><strong>Ideal-Gas Comparator T_c (F03)</strong> <AutoFixHighIcon sx={{ fontSize: 14, verticalAlign: 'middle' }} /></AlertTitle>
                  <Typography variant="body2" paragraph>
                    For density n = 1 × 10²⁸ m⁻³ of bare deuterons (ideal homogeneous 3D Bose gas):
                  </Typography>
                  <Box sx={{ p: 1.5, bgcolor: 'background.paper', borderRadius: 1, fontFamily: 'monospace', fontSize: '0.85rem', mb: 1 }}>
                    T_c = (2πℏ²/mk_B) × (n/ζ(3/2))^(2/3) ≈ 3.70 K
                  </Box>
                  <Typography variant="caption" color="text.secondary">
                    <strong>Correction:</strong> Prior manuscript evaluation ≈ 7.9 K was arithmetic error; independent SciPy check gives ≈ 3.70 K.
                    This is an ideal-gas comparator only — not a lattice deuteron condensate claim.
                  </Typography>
                </Alert>
              </Box>

              <Divider sx={{ my: 3 }} />

              {/* 2.7 Oppenheimer-Phillips Stripping */}
              <Box sx={{ mb: 3 }}>
                  <Typography variant="h6" sx={{ mt: 3, color: 'primary.main' }}>2.7 Oppenheimer-Phillips Stripping</Typography>
                  <Typography variant="body2" paragraph>
                    The Oppenheimer-Phillips (O-P) process is a deuteron stripping reaction where the neutron from an incident deuteron is captured by a target nucleus while the proton is repelled by the Coulomb barrier. Because only the neutron needs to penetrate the nuclear potential, the effective Coulomb barrier is significantly reduced compared to full deuteron absorption, enabling nuclear reactions at sub-Coulomb energies.
                  </Typography>
                  <Typography variant="body2" paragraph>
                    Entrance channel is deuteron stripping (d + X → Y + p): rate density n_d n_X ⟨σ_OP v_d⟩, or thin-target form Φ_d σ_OP N_X with deuteron flux Φ_d — not free-neutron flux Φ_n (R2-02 / F14). Combined with lattice screening effects (Section 2.1), the O-P mechanism is sometimes cited for sub-Coulomb transmutation pathways in Pd-D; any numeric enhancement remains claim-tiered and is not a new licensed rate from this honesty pass.
                  </Typography>
              </Box>

              <Divider sx={{ my: 3 }} />

              {/* 2.8 Quantum Tunneling */}
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold' }}>
                  2.8 Quantum Tunneling Enhancements <AutoFixHighIcon sx={{ fontSize: 18, color: 'info.main', verticalAlign: 'middle', ml: 1 }} />
                </Typography>
                <Typography variant="body1" paragraph>
                  Standard tunneling probability:
                </Typography>
                <Paper sx={{ p: 2, bgcolor: 'background.default', borderRadius: 1, mb: 2 }}>
                  <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
                    P_tunnel = exp(-2/ℏ ∫√[2m(V(x)-E)]dx)
                  </Typography>
                </Paper>
                <Typography variant="body1" paragraph>
                  Under LENR conditions, combined effects of electron screening, phonon coupling, and QED enhancement
                  can increase tunneling probability by factors of 10³ to 10⁵ (revised downward from earlier 10⁸
                  estimates; consistent with the abstract and issue-ledger item IL-002).
                </Typography>

                <Alert severity="info" sx={{ mt: 2 }}>
                  <AlertTitle><strong>Phonon-Nuclear Coupling (R2-01)</strong> <AutoFixHighIcon sx={{ fontSize: 14, verticalAlign: 'middle' }} /></AlertTitle>
                  <Typography variant="body2">
                    Illustrative lattice-displacement coupling energy g_ph-nuc ≈ 0.397–3.97 eV at ω = 10¹³ rad/s
                    (u_zpf ≈ 0.397 Å; ℏω ≈ 6.582 meV) — units of energy, not eV/Å. Schematic multiphonon power laws
                    are not licensed probabilities; no new rates from these bookkeeping corrections.
                  </Typography>
                </Alert>
              </Box>

              <Divider sx={{ my: 3 }} />

              <Alert severity="success" sx={{ mt: 3 }}>
                <AlertTitle><strong>Interactive Simulation Available</strong></AlertTitle>
                <Typography variant="body2" paragraph>
                  Explore the unified theory through our interactive simulation with real-time parameter adjustments 
                  and 3D visualizations.
                </Typography>
                <Button
                  component={RouterLink}
                  to="/unified-theory"
                  variant="contained"
                  startIcon={<ScienceIcon />}
                  sx={{ mt: 1 }}
                >
                  Launch Unified Theory Simulation
                </Button>
              </Alert>
            </AccordionDetails>
          </Accordion>

          {/* Section 3: Computational Methods */}
          <Accordion expanded={expandedSection === 'section3'} onChange={handleChange('section3')}>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <FunctionsIcon color="primary" />
                <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                  3. Computational Methods
                </Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Typography variant="body1" paragraph>
                This section keeps three equation classes distinct: <strong>implemented equations</strong> (public-beta
                WKB/Gamow tunneling and approximate Rayleigh–Plesset / Keller–Miksis solvers),{' '}
                <strong>sensitivity scenarios</strong> (named exploratory envelopes such as screening prescriptions
                and the 10³–10⁵ tunneling-enhancement policy band), and <strong>planned continuum solvers</strong>{' '}
                (Poisson–Schrödinger coupling and COMSOL-class FEM). Planned continuum solvers remain{' '}
                <strong>aspirational research methods</strong> — research formulations, not solvers running on this
                beta. EQ-OPEN-* remain OPEN.
              </Typography>

              <Alert severity="warning" sx={{ mt: 2 }} data-testid="theory-paper-methods-aspirational">
                <AlertTitle>Aspirational — not live on public beta</AlertTitle>
                <Typography variant="body2">
                  Poisson–Schrödinger / FEM continuum work is a modeling roadmap. Do not treat Theory
                  Methods write-ups of those equations as evidence that a continuum solver executed
                  on the VPS.
                </Typography>
              </Alert>

              <Alert severity="info" sx={{ mt: 2 }} data-testid="theory-paper-methods-bubble-collapse">
                <AlertTitle><strong>3.2 Bubble Collapse Dynamics</strong> — modelled / contested hydro</AlertTitle>
                <Typography variant="body2">
                  Sonofusion is the in-dev Bubble Fusion feature (ENG-BUBBLE-FUSION-01; existing engines
                  only). Rayleigh–Plesset / Keller–Miksis trajectories and collapse UQ are companion-software
                  sensitivity explorations. Taleyarkhan-class nuclear claims remain disputed; Pyyhtiä et al.
                  2026 cite electrolytic HER nanobubble cavitation as a CR-39 pit confounder beside
                  Mulnix / SPAWAR peers—not LENR-rate proof. EQ-OPEN-* stay OPEN; lenr_proved stays false.
                </Typography>
              </Alert>

              <Alert severity="info" sx={{ mt: 2 }} data-testid="theory-paper-methods-heating-hold">
                <AlertTitle>
                  <strong>3.9 Heating modes / Phase B liquid helpers / viz fidelity</strong>
                  {' '}
                  <Chip
                    label="Speculative/Exploratory"
                    size="small"
                    variant="outlined"
                    sx={{ fontSize: '0.65rem', height: 18, ml: 0.5 }}
                  />
                </AlertTitle>
                <Typography variant="body2" paragraph>
                  Engineering heat inputs stay split as P_joule (electrolytic), P_resistive (gaseous),
                  and P_photonic (laser) — never one generic joule knob. Excess heat ≠ host-melt switch.
                  Phase B ADR registers hard-split <code>liquid_phase_pd</code> / <code>liquid_phase_ni</code>
                  materials helpers (0 W, no nuclear rate); Pd T_m = 1828 K and Ni T_m = 1728 K plus local
                  enthalpy liquid fraction f_L remain <strong>speculative_exploratory</strong>. VIZ-12…16
                  liquid overlays are schematic speculative channels — GAP refuse inventing f_L / power from
                  T or excess heat; never blended Pd/Ni; never nuclear proof. 4D viz remains an
                  engine-sample player with quantitative vs schematic fidelity chips — no bare HUD
                  nuclear claims. Review 07 freezes a completed run under a run ID and shares one
                  physical clock; preview/fallback frames stay labelled previews. RH / theta-lift
                  language, if present, is aspirational math only and is never scored.
                </Typography>
                <Typography variant="body2">
                  <code>santilli_icnf</code> stays <code>speculative_exploratory</code> (keys{' '}
                  <code>kadeisvili2013</code> / related-only <code>santilli2007</code>); stub presence
                  and AFFIRM Eligible payloads do not discharge EQ-OPEN-*.
                </Typography>
              </Alert>

              <Alert severity="info" sx={{ mt: 2 }}>
                <AlertTitle><strong>Non-Equilibrium Thermodynamics</strong> <AutoFixHighIcon sx={{ fontSize: 14, verticalAlign: 'middle' }} /></AlertTitle>
                <Typography variant="body2">
                  Energy continuity equations with source terms, entropy production analysis, and heat transport equations 
                  provide a thermodynamic framework for interpreting experimental heat measurements in LENR systems.
                </Typography>
              </Alert>

              <Box sx={{ mt: 3 }}>
                <Button
                  component={RouterLink}
                  to="/theory?tab=methods"
                  variant="outlined"
                  startIcon={<FunctionsIcon />}
                >
                  View Computational Methods
                </Button>
              </Box>
            </AccordionDetails>
          </Accordion>

          {/* Section 4: Experimental Context and Reported Correlations */}
          <Accordion expanded={expandedSection === 'section4'} onChange={handleChange('section4')}>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <ScienceIcon color="primary" />
                <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                  4. Experimental Context and Reported Correlations
                </Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', mt: 2 }}>
                4.1 Electrolytic Reactors
              </Typography>
              <Typography variant="body1" paragraph>
                Electrolytic reactors represent the foundational experimental approach to LENR research, dating back to 
                the original Fleischmann-Pons experiments.
              </Typography>

              <Paper sx={{ p: 2, bgcolor: 'background.default', borderRadius: 1, mb: 2 }}>
                <Typography variant="subtitle2" gutterBottom color="text.secondary">Setup Requirements</Typography>
                <List dense>
                  <ListItem>
                    <ListItemText 
                      primary="Palladium Electrodes" 
                      secondary=">99.99% purity for optimal loading capacity"
                    />
                  </ListItem>
                  <ListItem>
                    <ListItemText 
                      primary="Heavy Water (D₂O) Electrolytes" 
                      secondary="With lithium salts for enhanced conductivity"
                    />
                  </ListItem>
                  <ListItem>
                    <ListItemText 
                      primary="Current Density" 
                      secondary="0.1–1 A/cm² for optimal loading and reaction conditions"
                    />
                  </ListItem>
                </List>
              </Paper>

              <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 'bold', mt: 2 }}>
                Measurements
              </Typography>
              <List>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="primary" /></ListItemIcon>
                  <ListItemText 
                    primary="Calorimetry" 
                    secondary="Input power (voltage × current) vs. output power via isoperibolic or flow calorimeters"
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="primary" /></ListItemIcon>
                  <ListItemText 
                    primary="Mass Spectrometry" 
                    secondary="Detection of helium-4, tritium, or other isotopes in off-gas"
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="primary" /></ListItemIcon>
                  <ListItemText 
                    primary="Neutron Counters" 
                    secondary="Helium-3 or BF₃ detectors above background sensitivity"
                  />
                </ListItem>
              </List>

              <Alert severity="info" sx={{ mt: 2 }}>
                <AlertTitle>
                  <strong>Reported Results</strong>
                  <Chip
                    label="empirical LENR correlation"
                    size="small"
                    color="primary"
                    variant="outlined"
                    sx={{ ml: 1 }}
                  />
                </AlertTitle>
                <Typography variant="body2">
                  Reported in the literature: up to 50% excess heat relative to electrical
                  input, helium-4 and tritium production, and low-level neutron flux
                  compared with conventional nuclear reactions. These are reported
                  experimental observations with contested reproducibility, not outputs
                  this simulation predicts or validates.
                </Typography>
              </Alert>

              <Divider sx={{ my: 3 }} />

              <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold' }}>
                4.2 Gaseous Reactors
              </Typography>
              <Typography variant="body1" paragraph>
                Gaseous reactor systems offer an alternative approach using hydrogen gas with high-surface-area metal powders, 
                particularly nickel.
              </Typography>

              <Paper sx={{ p: 2, bgcolor: 'background.default', borderRadius: 1, mb: 2 }}>
                <Typography variant="subtitle2" gutterBottom color="text.secondary">Setup Requirements</Typography>
                <List dense>
                  <ListItem>
                    <ListItemText 
                      primary="Nickel Powders" 
                      secondary="High surface area for maximum hydrogen loading"
                    />
                  </ListItem>
                  <ListItem>
                    <ListItemText 
                      primary="Hydrogen Gas" 
                      secondary="1–10 atm pressure for optimal loading"
                    />
                  </ListItem>
                  <ListItem>
                    <ListItemText 
                      primary="Operating Temperature" 
                      secondary="300–800 K for thermal activation"
                    />
                  </ListItem>
                </List>
              </Paper>

              <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 'bold', mt: 2 }}>
                Measurements
              </Typography>
              <List>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="primary" /></ListItemIcon>
                  <ListItemText 
                    primary="Calorimetry" 
                    secondary="Monitoring of potential excess heat production"
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="primary" /></ListItemIcon>
                  <ListItemText 
                    primary="Spectroscopy" 
                    secondary="Raman, infrared, or other techniques to detect Rydberg Matter or ultra-dense hydrogen states"
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="primary" /></ListItemIcon>
                  <ListItemText 
                    primary="Elemental Analysis" 
                    secondary="Post-run detection of transmutation products such as copper and zinc in nickel"
                  />
                </ListItem>
              </List>

              <Alert severity="info" sx={{ mt: 2 }} data-testid="section-42-typical-results">
                <AlertTitle><strong>Typical Results (literature reports)</strong></AlertTitle>
                <Typography variant="body2">
                  Literature reports in this corpus include anomalous heat up to 1 kW in certain
                  high-surface-area setups, Rydberg Matter detection via spectroscopic signatures,
                  and claimed transmutations with new elemental species on nickel surfaces. These
                  are external reports — not measurements produced or validated by this simulator.
                </Typography>
              </Alert>
            </AccordionDetails>
          </Accordion>

          {/* Section 5: Results and Discussion */}
          <Accordion expanded={expandedSection === 'section5'} onChange={handleChange('section5')}>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <LibraryBooksIcon color="primary" />
                <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                  5. Results and Discussion
                </Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', mt: 2 }}>
                5.1 Statistical Mechanics of Reaction Rates <AutoFixHighIcon sx={{ fontSize: 18, color: 'info.main', verticalAlign: 'middle', ml: 1 }} />
              </Typography>
              <Typography variant="body1" paragraph>
                Complete reaction rate formula with thermal averaging and covariance-aware error propagation
                (shared density latents; independent RSS only when uncorrelated). Sparse-count significance uses
                exact Poisson tails — the large-count (n−b)/√b score is an approximation only and can overstate
                significance. A 5σ analytics bar is not universal proof of mechanism; σ_Q is never fabricated.
              </Typography>

              <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', mt: 3 }}>
                5.2.1 Detailed Energy Accounting <AutoFixHighIcon sx={{ fontSize: 18, color: 'info.main', verticalAlign: 'middle', ml: 1 }} />
              </Typography>
              <Typography variant="body1" paragraph>
                For D+D → ⁴He reactions, the total energy release is E_released = 23.8 MeV. Energy balance: Q_output = Q_input + Q_nuclear. This energy must be 
                distributed among:
              </Typography>
              <List>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="success" /></ListItemIcon>
                  <ListItemText 
                    primary="Lattice Phonons" 
                    secondary="E_phonon = Σ_i ℏω_i n_i"
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="success" /></ListItemIcon>
                  <ListItemText 
                    primary="Electronic Excitations" 
                    secondary="E_electronic = Σ_k E_k f_k"
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="success" /></ListItemIcon>
                  <ListItemText 
                    primary="Nuclear Recoil" 
                    secondary="E_recoil = p²/2M"
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircleIcon color="success" /></ListItemIcon>
                  <ListItemText 
                    primary="Radiation (suppressed in LENR)" 
                    secondary="E_γ << E_nuclear"
                  />
                </ListItem>
              </List>
              <Typography variant="body1" paragraph sx={{ mt: 2 }}>
                Energy conservation requires that E_nuclear = E_phonon + E_electronic + E_recoil + E_γ. The suppression 
                of high-energy gamma emission in LENR suggests most energy is channeled into lattice and electronic 
                degrees of freedom, consistent with observed excess heat without commensurate radiation.
              </Typography>
            </AccordionDetails>
          </Accordion>

          {/* Section 6: Extended Theoretical Models */}
          
          {/* Section 5A: Open Theoretical Challenges (reuses OpenChallengesSection) */}
          <Accordion expanded={expandedSection === 'section5a'} onChange={handleChange('section5a')}>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                5A. Open Theoretical Challenges
              </Typography>
            </AccordionSummary>
            <AccordionDetails>
              <OpenChallengesSection embedded />
              <Alert
                severity="info"
                sx={{ mt: 2 }}
                data-testid="theory-paper-lab-ask-path"
              >
                <AlertTitle>
                  <strong>5A.6 Laboratory Experiments path (Lab Ask / NEXT_LAB)</strong>
                </AlertTitle>
                <Typography variant="body2" paragraph>
                  First-class hub at{' '}
                  <MuiLink component={RouterLink} to="/lab-experiments">
                    /lab-experiments
                  </MuiLink>
                  {' '}gathers NEXT_LAB checklist, Affirmative / Falsification / Does-not-count
                  walkthrough, and positive-results operator path. Five asks stay{' '}
                  <code>blocked_awaiting_lab</code> with <code>closes_eq_open: false</code>. Lab Ask
                  met ≠ EQ-OPEN discharge (Lean <code>LabAskProxies</code>). Soft analytics clear ≠
                  discovery; refuse fabricated σ_Q beyond Kasagi 2/26.
                </Typography>
                <Stack direction="row" spacing={1} useFlexGap flexWrap="wrap">
                  <Button
                    component={RouterLink}
                    to="/lab-experiments#next-lab"
                    size="small"
                    variant="outlined"
                    data-testid="theory-paper-next-lab-cta"
                  >
                    NEXT_LAB checklist
                  </Button>
                  <Button
                    component={RouterLink}
                    to="/docs/eq-open-closure-runway"
                    size="small"
                    variant="text"
                  >
                    EQ-OPEN runway
                  </Button>
                  <Button
                    component={RouterLink}
                    to="/docs/testable-predictions"
                    size="small"
                    variant="text"
                  >
                    TESTABLE_PREDICTIONS
                  </Button>
                </Stack>
              </Alert>
            </AccordionDetails>
          </Accordion>

          {/* Section 5B: Science evidence (Phase E — campaign / ranking / Lean / runway) */}
          <Accordion expanded={expandedSection === 'section5b'} onChange={handleChange('section5b')}>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, flexWrap: 'wrap' }}>
                <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                  5B. Science Evidence (Campaign, Ranking, Formalization)
                </Typography>
                <Chip
                  label="lenr_proved: false"
                  size="small"
                  color="warning"
                  variant="outlined"
                  sx={{ fontSize: '0.65rem', height: 20 }}
                />
                <Chip
                  label="EQ-OPEN OPEN"
                  size="small"
                  color="warning"
                  variant="outlined"
                  sx={{ fontSize: '0.65rem', height: 20 }}
                />
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <ScienceEvidenceSection embedded />
            </AccordionDetails>
          </Accordion>

          <Accordion expanded={expandedSection === 'extended'} onChange={handleChange('extended')}>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Typography variant="h5">6. Conclusion &amp; Extended Theoretical Models</Typography>
            </AccordionSummary>
            <AccordionDetails>
              <Typography variant="body2" paragraph>
                Manuscript §6 concludes the claim-tiered framework and points at Lean mechanized
                consistency (§6.1): identities / clamps / non-closure only — not nature proof.
                Beyond the core mechanisms, the workbench also registers additional peer-reviewed LENR
                hypotheses as pluggable <code>TheoryModule</code> ids (including conventional controls
                and nulls). Modules share experiment inputs for comparative scoring — this is a
                comparative scientific workbench, not an endorsement of contested mechanisms.
                <code>EQ-OPEN-*</code> remain OPEN.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>
                6.1 Takahashi Tetrahedral Symmetric Condensate (TSC)
                <Chip label="Speculative/Exploratory" size="small" color="default" variant="outlined" sx={{ ml: 1, fontSize: '0.65rem', height: 18 }} />
              </Typography>
              <Typography variant="body2" paragraph>
                Akito Takahashi's TSC theory proposes that four deuterons can form a tetrahedral symmetric condensate within the Pd lattice. The theory claims the collapsed end state fuses (4D → He-4 + He-4 + 47.6 MeV) with no neutrons and no primary gamma rays; these products are the hypothesis&apos;s claim, not an established result (Takahashi 2014 allows weak 1–10 keV electromagnetic transitions, and the ⁸Be* spin-parity is unresolved in Takahashi 2009). In the papers the multi-body barrier is exp(−nΓ) through EQPET potentials, with enhancement from a deep screened well; the simulator&apos;s scalar surrogate is not that model.
                This remains an <strong>open speculative channel</strong> (<em>claim tier: speculative_exploratory</em>;
                software mode <code>trapped_state</code> beside the default <code>two_body</code> baseline, RR-006).
                Takahashi (2026) restates a 4H/TSC Weak-Strong (protium) channel in brief view; that path is
                <strong>literature context only</strong> and is not a separate registered theory_id. Its WS yield is the author&apos;s estimate,
                conditional on an assumed end-state lifetime and on an unresolved weak-capture threshold (272 keV in the decks vs 0.782 MeV for capture by a free proton).
                Criticism of unrelated experiments does not close this class.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>
                6.2 Hagelstein Phonon-Nuclear Coupling
                <Chip label="Speculative/Exploratory" size="small" color="default" variant="outlined" sx={{ ml: 1, fontSize: '0.65rem', height: 18 }} />
                <Chip label="approx" size="small" color="warning" variant="outlined" sx={{ ml: 0.5, fontSize: '0.65rem', height: 18 }} />
              </Typography>
              <Typography variant="body2" paragraph>
                Peter Hagelstein's hypothesis proposes coherent energy transfer between nuclear and
                phonon degrees of freedom as one candidate MeV-gap path: the ~23.8 MeV of D+D → He-4
                would couple into many soft phonons (order ~meV each) via a relativistic
                phonon-nuclear coupling with published coupling-strength estimates around
                g_ph-nuc ≈ 0.397–3.97 eV at stated ω (energy units; R2-01). The simulator exposes this as an approximate module with free
                or fitted parameters. Radiation-suppression and MeV-gap <code>EQ-OPEN-*</code> items
                remain OPEN — this module does not close them.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>
                6.3 Vysotskii Coherent Correlated States (CCS)
                <Chip label="Speculative/Exploratory" size="small" color="default" variant="outlined" sx={{ ml: 1, fontSize: '0.65rem', height: 18 }} />
                <Chip label="approx" size="small" color="warning" variant="outlined" sx={{ ml: 0.5, fontSize: '0.65rem', height: 18 }} />
              </Typography>
              <Typography variant="body2" paragraph>
                Vladimir Vysotskii's CCS hypothesis argues that particles in a non-stationary
                (time-varying) potential well can develop large nuclear overlap integrals when
                position-momentum correlation |r| approaches 1 (wavepacket squeeze ~√(1−r²)).
                Extreme literature enhancement figures (up to ~10⁴⁰ vs Gamow) are composition-capped
                in this app (governed band ~10³–10⁵; see EQ-COMP-01) and treated as speculative
                upper bounds, not demonstrated rates. Biological-transmutation claims remain
                contested literature context.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>
                6.4 Swartz NANOR/LANR Optimal Operating Point
                <Chip label="Speculative/Exploratory" size="small" color="default" variant="outlined" sx={{ ml: 1, fontSize: '0.65rem', height: 18 }} />
                <Chip label="EMP" size="small" color="info" variant="outlined" sx={{ ml: 0.5, fontSize: '0.65rem', height: 18 }} />
              </Typography>
              <Typography variant="body2" paragraph>
                Mitchell Swartz reported an Optimal Operating Point (OOP) in deuterium loading vs.
                applied current density for NANOR (ZrO₂-PdD) devices, including MIT-era excess-heat
                reports near that OOP. The module models a 2D Gaussian response surface as a
                phenomenological / empirical LENR correlation (claim-tiered) — not a certified
                reproducible nuclear result.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>6.5 Miles Heat-Helium Correlation</Typography>
              <Typography variant="body2" paragraph>
                Melvin Miles reported an empirical excess-heat / He-4 correlation in Pd-D systems (~2.6 × 10¹¹ atoms/s
                per watt, consistent with a D+D → He-4 + ~24 MeV thermal band). This is treated as an
                <strong> empirical LENR correlation</strong> (claim-tiered), not definitive proof that every excess-heat
                observation is nuclear. Independent reports exist; reproducibility remains contested.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>
                6.6 Widom-Larsen Ultra-Low-Momentum Neutrons
                <Chip label="Speculative/Exploratory" size="small" color="default" variant="outlined" sx={{ ml: 1, fontSize: '0.65rem', height: 18 }} />
                <Chip label="approx" size="small" color="warning" variant="outlined" sx={{ ml: 0.5, fontSize: '0.65rem', height: 18 }} />
              </Typography>
              <Typography variant="body2" paragraph>
                The Widom–Larsen hypothesis proposes that collective surface plasmon polaritons on
                metal hydride surfaces can renormalize electron mass above the inverse-beta threshold
                (e⁻ + p → n + νₑ), yielding ultra-low-momentum neutrons that may be captured nearby.
                Radiation and Q-value questions remain open in the ledger; the module is an
                approximate electroweak-entrance scaffold, not a solved radiation-free pathway.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>6.7 Matsumoto Electro-Nuclear Collapse (ENC)</Typography>
              <Typography variant="body2" paragraph>
                Takaaki Matsumoto's ENC theory proposes that under extreme electrolytic conditions, micro-ball-lightning-like structures can form and collapse, concentrating nuclear-scale energy densities. The collapse produces transmutation products and a characteristic pattern of nuclear fragments.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>6.8 Chubb Ion Band State</Typography>
              <Typography variant="body2" paragraph>
                Scott and Talbot Chubb propose that deuterons in a Pd lattice can occupy Bloch-symmetric quantum states (ion band states), enabling nuclear reactions through a fundamentally different mechanism than point-particle tunnelling. The periodic lattice potential delocalizes the deuteron wavefunction across multiple unit cells.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>6.9 Piantelli Nickel-Hydrogen</Typography>
              <Typography variant="body2" paragraph>
                Francesco Piantelli's Ni-H model focuses on proton absorption in nickel at elevated temperatures (400–700 K activation range). The system produces excess heat through proton-nickel nuclear interactions rather than D-D fusion, representing an alternative LENR pathway.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>6.10 Iwamura Transmutation</Typography>
              <Typography variant="body2" paragraph>
                Yasuhiro Iwamura demonstrated selective nuclear transmutation using multi-layer Pd/CaO/Pd thin-film structures with deuterium gas permeation. Elements deposited on the surface (e.g., Cs, Ba, Sr) were transmuted to higher-Z elements, confirmed by XPS and ICP-MS analysis.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>6.11 Letts-Cravens Dual-Laser Stimulation</Typography>
              <Typography variant="body2" paragraph>
                Dennis Letts and Dennis Cravens reported that irradiating loaded Pd cathodes with two lasers near
                ~670–685 nm (Lorentzian peak ~682 nm) correlates with excess heat relative to unstimulated controls
                (ICCF proceedings, 2003–2009). This is treated as an <strong>empirical LENR correlation</strong>
                (claim-tiered), not a first-principles MeV-gap solution. Dual-beam beat-frequency coupling to optical
                phonons remains a hypothesis (module docstring); <code>letts_laser.calculate()</code> implements the
                wavelength Lorentzian only.
              </Typography>

              <Divider sx={{ my: 2 }} />
              <Typography variant="subtitle2" sx={{ fontWeight: 'bold', mb: 1 }}>
                2026 Rigor-Review Additions
                <Chip label="Speculative/Exploratory" size="small" color="default" variant="outlined" sx={{ ml: 1, fontSize: '0.65rem', height: 18 }} />
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>6.12 KG-RP Harmonic Locking (Mulnix 2026)</Typography>
              <Typography variant="body2" paragraph>
                The Klein-Gordon / Rayleigh-Plesset (KG-RP) harmonic-locking framework (Mulnix, 2026,
                doi:10.5281/zenodo.19079074) treats sonoluminescent bubble collapse as a driven field that can
                lock to integer harmonics of the acoustic drive. In this app it is implemented as a
                <em> diagnostic and hypothesis layer</em> (<code>cavitation_kgrp.py</code>) on top of the existing
                Rayleigh-Plesset solver: it reports the collapse/drive locking ratio, nearest-integer harmonic,
                detuning, and dimensionless compression/Mach invariants without altering the collapse dynamics or
                reaction-rate magnitude. Surfaced on <code>/unified-theory</code> (Results tab). <em>Claim tier:
                speculative_exploratory.</em>
              </Typography>
              <Typography variant="body2" paragraph>
                Detector honesty peer: Pyyhtiä et al. 2026 (<code>pyyhtia2026</code>, DOI 10.1016/j.jelechem.2026.120104)
                show electrolytic HER nanobubble cavitation damages CR-39 and confounds pit=nuclear SPAWAR-class
                interpretations. Cite beside Mulnix / Taleyarkhan cavitation literature; does not prove LENR or
                close EQ-OPEN-RAD-01. Collapse hydro remains modelled enhancement / contested hydro.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>6.13 Shell-Structure Nucleon Pairing (Nguyen et al., Nature 2026)</Typography>
              <Typography variant="body2" paragraph>
                Nguyen et al. (Nature, 2026, doi:10.1038/s41586-026-10616-2) report that proton-neutron pairing is
                organized by nuclear shell structure. We use this only as a <em>relative branching prior</em>
                (<code>shell_pairing_prior.py</code>): among already-allowed transmutation products, even-even and
                magic-number (doubly-magic He-4) channels are structurally favoured. This re-weights product
                channels for explanatory purposes and never changes any reaction rate, Q-value, or absolute number
                of reactions. <em>Claim tier: speculative_exploratory.</em>
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>6.14 Reaction-Rate Engine &amp; Uncertainty Quantification</Typography>
              <Typography variant="body2" paragraph>
                The reaction-rate engine (<code>unified_lenr_model/reaction_rate_engine.py</code>) exposes
                explicitly labelled formalisms so the conservative baseline and speculative CMNS rates never
                silently replace one another: a <strong>two-body</strong> textbook thermonuclear rate
                (0.5·n²·⟨σv⟩·P, <em>claim tier: established_reference</em>, reported as a lower bound);
                a <strong>trapped-state</strong> Fermi's-golden-rule / TSC rate at sub-picometre separation
                (Takahashi 2016; <em>claim tier: speculative_exploratory</em>); and a <strong>three-body</strong>
                cavitation chain <code>p+e⁻→n</code> then <code>n+d→products</code> (Widom–Larsen class +
                Oppenheimer–Phillips / NASA LCF follow-on; <em>claim tier: speculative_exploratory</em>,
                default conversion ≪&nbsp;1). Optional Sobol/Bayesian
                uncertainty quantification (<code>reaction_rate_uq.py</code>) propagates the priors of a named
                scenario through the same evaluator as the point (<code>rate_evaluator.py</code>) to a
                predictive/credible interval (p05-p95) with a variance-based sensitivity ranking, optionally
                anchored to an experimental rate band. An interval is reported for the point only when the
                scenario&apos;s model ID equals the point&apos;s; the two-body rate has no case-specific priors,
                so its default interval is not run.
              </Typography>

              <Typography variant="h6" sx={{ mt: 2, color: 'primary.main' }}>6.15 Stellar-Scaling MHD &amp; the MeV-Gap Down-Conversion Hypothesis</Typography>
              <Typography variant="body2" paragraph>
                A cross-regime <code>stellar_scaling_mhd</code> comparison track is included as a strictly
                down-weighted context line (applicable only at <em>T ≥ 10⁶ K, B ≥ 10⁴ T, n ≥ 10²⁴ m⁻³</em>) so
                stellar-scaling intuition is visible but cannot dominate LENR-grounded tracks
                (<em>claim tier: speculative_exploratory; evidence class: cross_regime_extrapolation</em>). The
                open <strong>MeV-gap problem</strong> — how a ~24 MeV nuclear release fragments into lattice
                excitations without hard radiation — is treated as a <em>falsifiable hypothesis</em>: KG-RP
                harmonic locking is proposed as a necessary-not-sufficient condition for coherent down-conversion
                (see <code>docs/REVIEW_2026/MEV_GAP_HYPOTHESIS.md</code>), not as an established result.
              </Typography>

              <Typography variant="h6" sx={{ mt: 3, color: 'primary.main' }}>Theory-to-Simulation Mapping</Typography>
              <Typography variant="body2" component="div">
                <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: 8 }}>
                  <thead>
                    <tr style={{ borderBottom: '2px solid rgba(255,255,255,0.3)' }}>
                      <th style={{ textAlign: 'left', padding: '6px 8px' }}>Section</th>
                      <th style={{ textAlign: 'left', padding: '6px 8px' }}>Module ID</th>
                      <th style={{ textAlign: 'left', padding: '6px 8px' }}>Simulation Page</th>
                    </tr>
                  </thead>
                  <tbody>
                    {[
                      ['2.1 Rydberg / Screening', 'electron_screening', '/unified-theory'],
                      ['2.1 Holmlid H(0)/D(0) UDH', 'holmlid_udh (≠ kim_bec / ≠ generic BEC Tc)', '/unified-theory'],
                      ['2.3 Double-Layer QED', 'coherent_qed', '/unified-theory'],
                      ['2.4 Hydroton / NAE', 'nae_model (hydroton: legacy/deprecated)', '/unified-theory'],
                      ['2.5 Casimir', 'casimir_confinement', '/unified-theory?tab=casimir'],
                      ['2.6 BEC / Kim', 'kim_bec', '/unified-theory'],
                      // app/physics/oppenheimer_phillips.py exists but is not a
                      // registered TheoryModule, so it cannot be run from the testbed.
                      ['2.7 Oppenheimer-Phillips', 'oppenheimer_phillips (not registered in pipeline)', 'not runnable'],
                      ['2.8 Tunneling', 'quantum_tunneling', '/unified-theory'],
                      ['Null control', 'null_recombination', '/unified-theory'],
                      ['Shoulders EVO (pheno)', 'shoulders_evo', '/unified-theory'],
                      ['Santilli ICNF (pheno stub)', 'santilli_icnf (speculative_exploratory)', '/unified-theory'],
                      ['6.1 Takahashi TSC', 'takahashi_tsc', '/unified-theory'],
                      ['6.2 Hagelstein Phonon', 'hagelstein_phonon', '/unified-theory'],
                      ['6.3 Vysotskii CCS', 'vysotskii_ccs', '/unified-theory'],
                      ['6.4 Swartz NANOR', 'swartz_nanor', '/unified-theory'],
                      ['6.5 Miles Heat-He', 'miles_heat_helium', '/analytics'],
                      ['6.6 Widom-Larsen', 'widom_larsen', '/unified-theory'],
                      ['6.7 Matsumoto ENC', 'matsumoto_enc', '/unified-theory'],
                      ['6.8 Chubb Ion Band', 'chubb_ion_band', '/unified-theory'],
                      ['6.9 Piantelli Ni-H', 'piantelli_ni_h', '/unified-theory'],
                      ['6.10 Iwamura', 'iwamura_transmutation', '/unified-theory'],
                      ['6.11 Letts Laser', 'letts_laser', '/unified-theory'],
                      ['6.12 KG-RP Harmonic Locking', 'kgrp_harmonic_locking', '/unified-theory (Results)'],
                      ['6.13 Shell-Pairing Prior', 'shell_pairing_prior', '/unified-theory (Results)'],
                      ['6.14 Reaction-Rate Engine + UQ', 'reaction_rate_engine / reaction_rate_uq', '/unified-theory (Results)'],
                      ['6.15 Stellar-Scaling MHD', 'stellar_scaling_mhd', '/unified-theory'],
                    ].map(([section, moduleId, page], i) => (
                      <tr key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
                        <td style={{ padding: '4px 8px', fontSize: '0.85rem' }}>{section}</td>
                        <td style={{ padding: '4px 8px', fontSize: '0.85rem', fontFamily: 'monospace' }}>{moduleId}</td>
                        <td style={{ padding: '4px 8px', fontSize: '0.85rem' }}>{page}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </Typography>
            </AccordionDetails>
          </Accordion>
        </TabPanel>

        {/* Tab 1: Corrections & Improvements */}
        <TabPanel value={tabValue} index={1}>
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 'bold', mb: 3 }}>
            Mathematical Corrections & Theoretical Enhancements
          </Typography>

          <Alert severity="info" sx={{ mb: 3 }}>
            <AlertTitle><strong>Review Status</strong></AlertTitle>
            <Typography variant="body2">
              All corrections and enhancements have been applied to the main paper. This section documents what was 
              corrected and enhanced during the comprehensive review process.
            </Typography>
          </Alert>

          {/* Correction 1 */}
          <Accordion defaultExpanded>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Alert severity="error" sx={{ p: 0, minWidth: 'auto' }}>
                  <Typography variant="body2" sx={{ fontWeight: 'bold' }}>CORRECTED</Typography>
                </Alert>
                <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                  Correction 1: Casimir Effect Calculation (Section 2.5)
                </Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Typography variant="body1" paragraph>
                <strong>Original Error:</strong> Stated F_Casimir ≈ -10⁻⁷ N (incorrect by 4 orders of magnitude)
              </Typography>
              <Typography variant="body1" paragraph>
                <strong>Corrected Value:</strong> F_Casimir ≈ -1.3 × 10⁻³ N = -1.3 mN
              </Typography>
              <Paper sx={{ p: 2, bgcolor: 'background.default', borderRadius: 1, fontFamily: 'monospace', fontSize: '0.85rem', mb: 2 }}>
                F_Casimir = -(π²ℏc/240) × (A/d⁴)
                <br />
                Using: ℏ = 1.055 × 10⁻³⁴ J·s, c = 3.00 × 10⁸ m/s
                <br />
                A = 1 × 10⁻¹² m², d = 1 × 10⁻⁹ m
                <br />
                Result: -1.3 × 10⁻³ N
              </Paper>
              <Typography variant="body2" color="text.secondary">
                <strong>Impact:</strong> Ensures physical accuracy and prevents misinterpretation of Casimir effect magnitudes.
              </Typography>
            </AccordionDetails>
          </Accordion>

          {/* Correction 2 */}
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Alert severity="warning" sx={{ p: 0, minWidth: 'auto' }}>
                  <Typography variant="body2" sx={{ fontWeight: 'bold' }}>CORRECTED</Typography>
                </Alert>
                <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                  Correction 2: Overlap Probability Formula (Section 2.2)
                </Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Typography variant="body1" paragraph>
                <strong>Original Error:</strong> Formula P_overlap ≈ 1/(πa³) × exp(-2r₀/a) was dimensionally incorrect
              </Typography>
              <Typography variant="body1" paragraph>
                <strong>Corrected Formula (R2-05):</strong> Normalized 1s comparator P_1s ≈ 1.125 × 10⁻¹⁵;
                cubic proxy ≈ 8.435 × 10⁻¹⁶ (order-of-magnitude only).
              </Typography>
              <Paper sx={{ p: 2, bgcolor: 'background.default', borderRadius: 1, fontFamily: 'monospace', fontSize: '0.85rem', mb: 2 }}>
                For a = 10a₀ = 0.529 nm, rₙ = 5 fm:
                <br />
                P_1s = 1 − exp(-2x)(1+2x+2x²) ≈ 1.125 × 10⁻¹⁵ (x = rₙ/a)
                <br />
                P_proxy = (rₙ/a)³ × exp(-2rₙ/a) ≈ 8.435 × 10⁻¹⁶
              </Paper>
              <Typography variant="body2" color="text.secondary">
                <strong>Impact:</strong> Names comparator vs proxy; nonzero overlap ≠ EC energy closure.
              </Typography>
            </AccordionDetails>
          </Accordion>

          {/* Correction 3 */}
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Alert severity="warning" sx={{ p: 0, minWidth: 'auto' }}>
                  <Typography variant="body2" sx={{ fontWeight: 'bold' }}>CORRECTED</Typography>
                </Alert>
                <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                  Correction 3: BEC Critical Temperature (Section 2.6)
                </Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Typography variant="body1" paragraph>
                <strong>Original Error:</strong> Manuscript evaluated ideal-gas T_c ≈ 7.9 K (earlier drafts also stated ~5 K)
              </Typography>
              <Typography variant="body1" paragraph>
                <strong>Corrected Value:</strong> Ideal-gas comparator T_c ≈ 3.70 K for n = 1 × 10²⁸ m⁻³ bare deuterons (MATH-03 / F03)
              </Typography>
              <Paper sx={{ p: 2, bgcolor: 'background.default', borderRadius: 1, fontFamily: 'monospace', fontSize: '0.85rem', mb: 2 }}>
                T_c = (2πℏ²/mk_B) × (n/ζ(3/2))^(2/3)
                <br />
                Using m = 3.344 × 10⁻²⁷ kg (deuteron mass)
                <br />
                Result: ≈ 3.70 K (ideal-gas comparator only — not a condensate claim)
              </Paper>
              <Typography variant="body2" color="text.secondary">
                <strong>Impact:</strong> Corrects arithmetic; keeps the formula labelled as an ideal-gas comparator, not lattice BEC proof.
              </Typography>
            </AccordionDetails>
          </Accordion>

          {/* Enhancement Summary */}
          <Divider sx={{ my: 4 }} />
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 'bold', mb: 3 }}>
            Theoretical Enhancements Added
          </Typography>

          <Grid container spacing={2}>
            <Grid size={{ xs: 12, md: 6 }}>
              <Paper sx={{ p: 2, bgcolor: alpha(theme.palette.info.main, 0.1) }}>
                <Typography variant="h6" gutterBottom>
                  <AutoFixHighIcon sx={{ verticalAlign: 'middle', mr: 1 }} />
                  Enhanced Screening Model (Section 2.1)
                </Typography>
                <Typography variant="body2">
                  Added Thomas-Fermi screening theory with quantitative screening wavevector calculation and screening 
                  enhancement factors for D+D reactions.
                </Typography>
              </Paper>
            </Grid>

            <Grid size={{ xs: 12, md: 6 }}>
              <Paper sx={{ p: 2, bgcolor: alpha(theme.palette.info.main, 0.1) }}>
                <Typography variant="h6" gutterBottom>
                  <AutoFixHighIcon sx={{ verticalAlign: 'middle', mr: 1 }} />
                  Quantum Coherence Length (Section 2.5.1)
                </Typography>
                <Typography variant="body2">
                  Added coherence length calculation ξ ≈ 6.6 nm, quantifying spatial scale for multi-body coherent effects.
                </Typography>
              </Paper>
            </Grid>

            <Grid size={{ xs: 12, md: 6 }}>
              <Paper sx={{ p: 2, bgcolor: alpha(theme.palette.info.main, 0.1) }}>
                <Typography variant="h6" gutterBottom>
                  <AutoFixHighIcon sx={{ verticalAlign: 'middle', mr: 1 }} />
                  QED Lagrangian Foundation (Section 2.3.1)
                </Typography>
                <Typography variant="body2">
                  Added rigorous QED foundation with vacuum fluctuations and field-matter coupling in condensed systems.
                </Typography>
              </Paper>
            </Grid>

            <Grid size={{ xs: 12, md: 6 }}>
              <Paper sx={{ p: 2, bgcolor: alpha(theme.palette.info.main, 0.1) }}>
                <Typography variant="h6" gutterBottom>
                  <AutoFixHighIcon sx={{ verticalAlign: 'middle', mr: 1 }} />
                  Phonon-Nuclear Coupling (Section 2.8.1)
                </Typography>
                <Typography variant="body2">
                  Added illustrative coupling energy g_ph-nuc ≈ 0.397–3.97 eV at stated ω (R2-01); multiphonon schematic labelled non-probability.
                </Typography>
              </Paper>
            </Grid>

            <Grid size={{ xs: 12, md: 6 }}>
              <Paper sx={{ p: 2, bgcolor: alpha(theme.palette.info.main, 0.1) }}>
                <Typography variant="h6" gutterBottom>
                  <AutoFixHighIcon sx={{ verticalAlign: 'middle', mr: 1 }} />
                  Non-Equilibrium Thermodynamics (Section 3.3)
                </Typography>
                <Typography variant="body2">
                  Added energy continuity equations and heat transport framework for interpreting experimental measurements.
                </Typography>
              </Paper>
            </Grid>

            <Grid size={{ xs: 12, md: 6 }}>
              <Paper sx={{ p: 2, bgcolor: alpha(theme.palette.info.main, 0.1) }}>
                <Typography variant="h6" gutterBottom>
                  <AutoFixHighIcon sx={{ verticalAlign: 'middle', mr: 1 }} />
                  Statistical Mechanics (Section 5.1.1)
                </Typography>
                <Typography variant="body2">
                  Added complete reaction rate formula with thermal averaging and uncertainty quantification.
                </Typography>
              </Paper>
            </Grid>
          </Grid>

          <Box sx={{ mt: 4, textAlign: 'center' }}>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              Source is public on GitHub.
              Use the in-app Full Paper tab, or browse the repository.
              License text: <MuiLink href="/LICENSE">/LICENSE</MuiLink>.
            </Typography>
            <Stack direction="row" spacing={2} justifyContent="center" flexWrap="wrap" useFlexGap>
              <Button
                variant="outlined"
                startIcon={<GitHubIcon />}
                href={PUBLIC_GITHUB_MAIN}
                component={MuiLink}
                target="_blank"
                rel="noopener noreferrer"
              >
                Source on GitHub
              </Button>
              <Button
                variant="outlined"
                startIcon={<EmailIcon />}
                href={FEEDBACK_EMAIL}
                component={MuiLink}
              >
                Email feedback
              </Button>
            </Stack>
          </Box>
        </TabPanel>

        {/* Tab 2: References */}
        <TabPanel value={tabValue} index={2}>
          <ReferencesSection />
        </TabPanel>
        {/* Footer Actions */}
        <Divider sx={{ my: 4 }} />
        <Box sx={{ display: 'flex', justifyContent: 'center', gap: 2, flexWrap: 'wrap' }}>
          <Button
            component={RouterLink}
            to="/unified-theory"
            variant="contained"
            startIcon={<ScienceIcon />}
            size="large"
          >
            Explore Interactive Simulation
          </Button>
          <Button
            component={RouterLink}
            to="/theory?tab=methods"
            variant="outlined"
            startIcon={<FunctionsIcon />}
            size="large"
          >
            View Theory Summary
          </Button>
        </Box>

        <Box sx={{ textAlign: 'center', mt: 4 }}>
          <Typography variant="body2" color="text.secondary">
            This paper is part of the LENR Simulation Platform developed by Conscious Energies.
            <br />
            For questions or contributions, contact: <MuiLink href="mailto:diadon@conscious.energy">diadon@conscious.energy</MuiLink>
          </Typography>
        </Box>
      </Paper>
    </Container>
  );
};

export default TheoryPaperPage;
