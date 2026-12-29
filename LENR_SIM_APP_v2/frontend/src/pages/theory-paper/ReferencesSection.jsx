/**
 * ReferencesSection - LENR Theory Paper references list
 */
import React from 'react';
import {
  Typography,
  Box,
  List,
  ListItem,
  Divider,
  Alert,
  AlertTitle,
  Chip,
} from '@mui/material';
import { Link as MuiLink } from '@mui/material';
import {
  FEEDBACK_EMAIL,
  PUBLIC_GITHUB_MAIN,
  PUBLIC_GITHUB_REPO_LABEL,
} from '../../config/publicLinks';
import { CLAIM_TIERS } from '../../utils/theoryGovernance';

function ClaimTierChip({ tier, testId }) {
  if (!tier) return null;
  const info = CLAIM_TIERS[tier];
  return (
    <Chip
      label={info?.label || String(tier).replace(/_/g, ' ')}
      title={info?.description || tier}
      color={info?.color || 'default'}
      size="small"
      variant="outlined"
      data-testid={testId}
      data-claim-tier={tier}
      sx={{ fontSize: '0.65rem', height: 18, ml: 0.5, verticalAlign: 'middle' }}
    />
  );
}

export default function ReferencesSection() {
  return (<><Typography variant="h5" gutterBottom sx={{ fontWeight: 'bold', mb: 3 }}>
            References
          </Typography>
          
          <Typography variant="body2" color="text.secondary" paragraph sx={{ mb: 3 }}>
            Sources that support the mathematical modeling—preferring replicable experimental reports
            (calorimetry, helium/isotope assays, screening) and established mechanisms used in the equations.
            The full numbered list (1–34) lives in the markdown paper; this tab highlights key entries.
            All links open in a new tab.
          </Typography>

          <List>
            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="overline" color="text.secondary">Subtitle homage (listed first)</Typography>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [vaswani2017] Vaswani, A. et al. (2017)
              </Typography>
              <Typography variant="body2" paragraph>
                Attention Is All You Need. <em>Advances in Neural Information Processing Systems</em> 30.
                Methodological metaphor only—not a LENR physics source. The outreach phrase &quot;Coupling is all you need&quot;
                echoes this framing of coupled multi-agent representations. It is not a scientific subtitle of the manuscript.
              </Typography>
              <MuiLink
                href="https://arxiv.org/abs/1706.03762"
                target="_blank"
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem', mr: 2 }}
              >
                arXiv:1706.03762
              </MuiLink>
              <MuiLink
                href="https://papers.nips.cc/paper_files/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html"
                target="_blank"
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                NeurIPS 2017
              </MuiLink>
            </ListItem>

            <Divider sx={{ my: 2 }} />
            <Typography variant="subtitle1" sx={{ fontWeight: 'bold', mb: 2 }}>
              Selected modeling / evidence sources
            </Typography>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [1] Fleischmann, M. & Pons, S. (1989)
              </Typography>
              <Typography variant="body2" paragraph>
                Electrochemically Induced Nuclear Fusion of Deuterium. <em>Journal of Electroanalytical Chemistry</em>, 261(2), 301-308.
              </Typography>
              <MuiLink 
                href="https://doi.org/10.1016/0022-0728(89)80006-3" 
                target="_blank" 
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                DOI: 10.1016/0022-0728(89)80006-3
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [2] Gamow, G. (1928)
              </Typography>
              <Typography variant="body2" paragraph>
                Zur Quantentheorie des Atomkernes [On the Quantum Theory of Atomic Nuclei]. <em>Zeitschrift für Physik</em>, 51(3-4), 204-212.
              </Typography>
              <MuiLink
                href="https://doi.org/10.1007/BF01343196"
                target="_blank"
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                DOI: 10.1007/BF01343196
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [3] Hagelstein, P. L., Chaudhary, I. U., & McKubre, M. C. H. (2015)
              </Typography>
              <Typography variant="body2" paragraph>
                Coherent Energy Exchange Between Lattice and Nuclear Degrees of Freedom. <em>Journal of Condensed Matter Nuclear Science</em>, 15, 1-24.
              </Typography>
              <MuiLink 
                href="https://www.lenr-canr.org/acrobat/HagelsteinPcoherenten.pdf" 
                target="_blank" 
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                Full Text (LENR-CANR.org)
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [4] Storms, E. (2007)
              </Typography>
              <Typography variant="body2" paragraph>
                <em>The Science of Low Energy Nuclear Reaction: A Comprehensive Compilation of Evidence and Explanations About Cold Fusion</em>. World Scientific Publishing Company.
              </Typography>
              <MuiLink 
                href="https://www.worldscientific.com/worldscibooks/10.1142/6420" 
                target="_blank" 
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                World Scientific (ISBN: 978-981-270-620-1)
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [5] Holmlid, L. (2009, 2017)
              </Typography>
              <Typography variant="body2" paragraph>
                Rydberg Matter and Mesoscopic Physics. Multiple papers on ultra-dense hydrogen and Rydberg Matter states.
              </Typography>
              <MuiLink 
                href="https://doi.org/10.1016/j.ijhydene.2017.07.180" 
                target="_blank" 
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                Recent Work: International Journal of Hydrogen Energy
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [6] Widom, A. & Larsen, L. (2006)
              </Typography>
              <Typography variant="body2" paragraph>
                Ultra Low Momentum Neutron Catalyzed Nuclear Reactions on Metallic Hydride Surfaces. <em>European Physical Journal C</em>, 46(1), 107-111.
              </Typography>
              <MuiLink 
                href="https://doi.org/10.1140/epjc/s2006-02479-8" 
                target="_blank" 
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                DOI: 10.1140/epjc/s2006-02479-8
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [7] Casimir, H. B. G. (1948)
              </Typography>
              <Typography variant="body2" paragraph>
                On the attraction between two perfectly conducting plates. <em>Proceedings of the Koninklijke Nederlandse Akademie van Wetenschappen</em>, 51(7), 793-795.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [8] McKubre, M. C. H. et al. (1994)
              </Typography>
              <Typography variant="body2" paragraph>
                Excess power observations in electrochemical studies of the D/Pd system. <em>Journal of Electroanalytical Chemistry</em>, 368(1-2), 55-66.
              </Typography>
              <MuiLink 
                href="https://doi.org/10.1016/0022-0728(94)87098-5" 
                target="_blank" 
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                DOI: 10.1016/0022-0728(94)87098-5
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [9] Mizuno, T. & Rothwell, J. (2019)
              </Typography>
              <Typography variant="body2" paragraph>
                Increased Excess Heat from Palladium Deposited on Nickel. <em>Journal of Condensed Matter Nuclear Science</em>, 29, 1-30.
              </Typography>
              <MuiLink 
                href="https://www.lenr-canr.org/acrobat/MizunoTincreasedexc.pdf" 
                target="_blank" 
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                Full Text (LENR-CANR.org)
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [10] Arata, Y. & Zhang, Y. C. (2002)
              </Typography>
              <Typography variant="body2" paragraph>
                Observation of anomalous heat release and helium-4 production from highly deuterated palladium. <em>Proceedings of the Japan Academy, Series B</em>, 78(7), 57-61.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [11] Levi, G. et al. (2013)
              </Typography>
              <Typography variant="body2" paragraph>
                Indications of anomalous heat energy production in a reactor device containing hydrogen loaded nickel powder. <em>arXiv preprint</em>.
              </Typography>
              <MuiLink 
                href="https://arxiv.org/abs/1305.3913" 
                target="_blank" 
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                arXiv:1305.3913 [physics.gen-ph]
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [12] Fralick, G., Decher, R., & Rousar, D. (2003)
              </Typography>
              <Typography variant="body2" paragraph>
                Anomalous Heat Effects in Metal Hydrides. <em>NASA Glenn Research Center Technical Report</em>.
              </Typography>
              <MuiLink 
                href="https://ntrs.nasa.gov/api/citations/20030060580/downloads/20030060580.pdf" 
                target="_blank" 
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                NASA Technical Report (NTRS)
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [13] Schwinger, J. (1990)
              </Typography>
              <Typography variant="body2" paragraph>
                Cold Fusion: A Hypothesis. <em>Zeitschrift für Naturforschung A</em>, 45(7), 756-758.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [14] Miley, G. H. & Patterson, J. A. (1996)
              </Typography>
              <Typography variant="body2" paragraph>
                Evidence of Transmutation Products in Thin-Film Nickel. <em>Fusion Technology</em>, 30(1), 156-159.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [15] Takahashi, A. (2004)
              </Typography>
              <Typography variant="body2" paragraph>
                Tetrahedral Symmetric Condensate Fusion Model and Multi-body Fusion in Deuterated Metal. <em>Journal of Condensed Matter Nuclear Science</em>, 1, 4-17.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [16] Storms, E. (2010)
              </Typography>
              <Typography variant="body2" paragraph>
                A critical analysis of the LENR phenomenon. <em>Naturwissenschaften</em>, 97(10), 861-881.
              </Typography>
              <MuiLink 
                href="https://doi.org/10.1007/s00114-010-0691-x" 
                target="_blank" 
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                DOI: 10.1007/s00114-010-0691-x
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [17] Preparata, G. (1995)
              </Typography>
              <Typography variant="body2" paragraph>
                <em>QED Coherence in Matter</em>. World Scientific Publishing Company.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [18] Acs, D. et al. (2025–2026)
              </Typography>
              <Typography variant="body2" paragraph>
                A Computational Framework for Evaluating Proposed Low-Energy Nuclear Reaction Mechanisms in Hydrogen-Loaded Condensed Matter.
                <em> Conscious Energies</em> (manuscript honesty sync 2026-12-18; companion software 0.4.3-beta).
              </Typography>
              <MuiLink
                href={PUBLIC_GITHUB_MAIN}
                target="_blank"
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem', mr: 2 }}
              >
                Source on GitHub
              </MuiLink>
              <MuiLink
                href={FEEDBACK_EMAIL}
                sx={{ fontSize: '0.875rem' }}
              >
                Email feedback
              </MuiLink>
              <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 0.5 }}>
                Public repository ({PUBLIC_GITHUB_REPO_LABEL}) — curated paper is in-app; GPL at{' '}
                <MuiLink href="/LICENSE">/LICENSE</MuiLink>.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [19] Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., &amp; Polosukhin, I. (2017)
              </Typography>
              <Typography variant="body2" paragraph>
                Attention Is All You Need. <em>Advances in Neural Information Processing Systems (NeurIPS)</em>.
                Homage source for this paper&apos;s subtitle framing of multi-agent coupling.
              </Typography>
              <MuiLink
                href="https://doi.org/10.48550/arXiv.1706.03762"
                target="_blank"
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                arXiv:1706.03762
              </MuiLink>
            </ListItem>

            <Divider sx={{ my: 2 }} />
            <Typography variant="subtitle1" sx={{ fontWeight: 'bold', mt: 2, mb: 2 }}>
              Computational Flow Visualization References
            </Typography>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [A1] Wang, S., Zhou, J., Feng, F., Li, Z., Sun, Y., Chen, D., Turk, G., & Zhu, B. (2025)
              </Typography>
              <Typography variant="body2" paragraph>
                Fluid Simulation on Vortex Particle Flow Maps (VPFM). <em>ACM Transactions on Graphics (SIGGRAPH 2025)</em>.
              </Typography>
              <MuiLink
                href="https://arxiv.org/pdf/2505.21946"
                target="_blank"
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem', mr: 2 }}
              >
                arXiv:2505.21946
              </MuiLink>
              <MuiLink
                href="https://github.com/pfm-gatech/VPFM"
                target="_blank"
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                VPFM GitHub Repository
              </MuiLink>
            </ListItem>

            <Divider sx={{ my: 2 }} />
            <Typography variant="subtitle1" sx={{ fontWeight: 'bold', mt: 2, mb: 2 }}>
              Extended Theory Module References
            </Typography>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [19] Oppenheimer, J. R. & Phillips, M. (1935)
              </Typography>
              <Typography variant="body2" paragraph>
                Note on the Transmutation Function for Deuterons. <em>Physical Review</em>, 48(6), 500-502.
              </Typography>
              <MuiLink 
                href="https://doi.org/10.1103/PhysRev.48.500" 
                target="_blank" 
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                DOI: 10.1103/PhysRev.48.500
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [20] Storms, E. (2014)
              </Typography>
              <Typography variant="body2" paragraph>
                <em>The Explanation of Low Energy Nuclear Reaction: An Examination of the Relationship Between Observation and Explanation</em>. Infinite Energy Press. Introduces the Hydroton model and Nuclear Active Environment (NAE) theory.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [21] Vysotskii, V. I., Adamenko, S. V., & Vysotskyy, M. V. (2012)
              </Typography>
              <Typography variant="body2" paragraph>
                Coherent correlated states of interacting particles — the possible key to paradoxes and features of LENR. <em>Current Science</em>, 108(4), 30-36.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [22] Swartz, M. (2012)
              </Typography>
              <Typography variant="body2" paragraph>
                NANOR-type CF/LANR Components and the Optimal Operating Point Manifold. <em>Journal of Condensed Matter Nuclear Science</em>, 6, 1-18. Demonstrated at MIT IAP courses.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [23] Miles, M. H. & Bush, B. F. (1994)
              </Typography>
              <Typography variant="body2" paragraph>
                Heat and Helium Measurements in Deuterated Palladium. <em>Transactions of Fusion Technology</em>, 26(4T), 156-159. Established the heat-helium correlation at ~2.6 × 10¹¹ He-4 atoms/s per watt.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [24] Matsumoto, T. (1995)
              </Typography>
              <Typography variant="body2" paragraph>
                Electro-Nuclear Collapse and the Formation of Nuclear Products. <em>Fusion Technology</em>, 27, 194-206.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [25] Chubb, S. R. & Chubb, T. A. (1994)
              </Typography>
              <Typography variant="body2" paragraph>
                Ion Band State Fusion. <em>Fusion Technology</em>, 24(4), 403-415. Bloch-symmetric quantum states for deuterons in periodic lattice potentials.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [26] Piantelli, F. (2010)
              </Typography>
              <Typography variant="body2" paragraph>
                Nickel-Hydrogen Exothermal Reactions. <em>Patent WO2010058288A1</em>. Proton absorption in nickel at 400–700 K producing anomalous heat.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [27] Iwamura, Y. et al. (2002)
              </Typography>
              <Typography variant="body2" paragraph>
                Elemental Analysis of Pd Complexes: Effects of D₂ Gas Permeation. <em>Japanese Journal of Applied Physics</em>, 41(7A), 4642-4650. Selective nuclear transmutation via Pd/CaO/Pd multilayer structures.
              </Typography>
              <MuiLink 
                href="https://doi.org/10.1143/JJAP.41.4642" 
                target="_blank" 
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                DOI: 10.1143/JJAP.41.4642
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [28] Letts, D. & Cravens, D. (2006)
              </Typography>
              <Typography variant="body2" paragraph>
                Laser Stimulation of Deuterated Palladium: Past and Present. <em>Proceedings of the 10th International Conference on Cold Fusion (ICCF-10)</em>. Dual-laser beat-frequency triggering of excess heat via phonon-mode coupling.
              </Typography>
            </ListItem>

            <Divider sx={{ my: 2 }} />
            <Typography variant="subtitle1" sx={{ fontWeight: 'bold', mt: 2, mb: 1 }}>
              2026 Rigor-Review Sources (canonical citation keys)
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              These entries use DOI-first <code>AuthorYear</code> keys (per <code>docs/REVIEW_2026/CITATION_STANDARD.md</code>)
              and resolve every <code>references</code> key emitted by the backend physics modules (rate engine, UQ,
              KG-RP, shell-pairing, screening). See <code>docs/REVIEW_2026/REFERENCES_AUDIT.md</code> for the
              canonical list and old&rarr;new numbering map.
            </Typography>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [mulnix2026] Mulnix, A. (2026)
              </Typography>
              <Typography variant="body2" paragraph>
                Structural Theory of Sonoluminescence via Klein-Gordon / Rayleigh-Plesset Harmonic Locking. <em>Zenodo</em>.
              </Typography>
              <MuiLink href="https://doi.org/10.5281/zenodo.19079074" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.5281/zenodo.19079074
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [pyyhtia2026] Pyyhtiä, K. et al. (2026)
              </Typography>
              <Typography variant="body2" paragraph>
                Investigation of CR-39 damaging mechanisms in electrochemical environments.
                <em> Journal of Electroanalytical Chemistry</em>, 1013, 120104.
                OA experimental support that HER nanobubble cavitation damages CR-39 and confounds
                pit=nuclear interpretations; does not prove LENR. Cite beside Taleyarkhan / SPAWAR CR-39 peers.
              </Typography>
              <MuiLink href="https://doi.org/10.1016/j.jelechem.2026.120104" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.1016/j.jelechem.2026.120104
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [nguyen2026] Nguyen, T. et al. (2026)
              </Typography>
              <Typography variant="body2" paragraph>
                Quantum shell structure of proton-neutron pairing. <em>Nature</em>.
              </Typography>
              <MuiLink href="https://doi.org/10.1038/s41586-026-10616-2" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.1038/s41586-026-10616-2
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [takahashi2004] Takahashi, A. (2003)
              </Typography>
              <Typography variant="body2" paragraph>
                Mechanism of Deuteron Cluster Fusion by EQPET Model. <em>Proc. ICCF-10</em> (2003), pp. 809–818. EQPET multi-body barrier paper (the key keeps its legacy 2004 suffix; this is not the 2005 <em>Recent Res. Devel. Phys.</em> review).
              </Typography>
              <MuiLink href="https://doi.org/10.1142/9789812701510_0074" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.1142/9789812701510_0074
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [takahashi2007bosonized] Takahashi, A. (2007)
              </Typography>
              <Typography variant="body2" paragraph>
                Fusion Rates of Bosonized Condensates. <em>Journal of Condensed Matter Nuclear Science</em>, 1, 106–128. Volume 1 of JCMNS is 2007; the older key takahashi2008 (JCMNS 1, 86–96) refers to the same volume.
              </Typography>
              <MuiLink href="https://doi.org/10.70923/001c.72106" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.70923/001c.72106
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [takahashi2008langevin] Takahashi, A. &amp; Yabuuchi, N. (2008)
              </Typography>
              <Typography variant="body2" paragraph>
                Study on 4D/TSC Condensation Motion by Non-Linear Langevin Equation. <em>ACS Symposium Series 998</em> (Low-Energy Nuclear Reactions Sourcebook, vol. 1), ch. 4, pp. 57–83. Condensation-motion model estimate; not a measurement.
              </Typography>
              <MuiLink href="https://doi.org/10.1021/bk-2008-0998.ch004" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.1021/bk-2008-0998.ch004
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [takahashi2009langevin] Takahashi, A. (2009)
              </Typography>
              <Typography variant="body2" paragraph>
                The Basics of Deuteron-Cluster Dynamics as Shown by a Langevin Equation. <em>ACS Symposium Series 1029</em> (Low-Energy Nuclear Reactions Sourcebook, vol. 2), ch. 11, pp. 193–217. Notes that the final-state interaction of ⁸Be* is complicated by unknown spin-parity and isospin states.
              </Typography>
              <MuiLink href="https://doi.org/10.1021/bk-2009-1029.ch011" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.1021/bk-2009-1029.ch011
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [takahashi2014] Takahashi, A. (2014)
              </Typography>
              <Typography variant="body2" paragraph>
                Physics of Cold Fusion by TSC Theory. <em>Journal of Condensed Matter Nuclear Science</em>, 13, 565–578. Allows weak 1–10 keV electromagnetic transitions from the deformed ⁸Be* band; states that no formula for the D(H)-cluster formation rate has been given.
              </Typography>
              <MuiLink href="https://doi.org/10.70923/001c.72286" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.70923/001c.72286
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [takahashirocha2014] Takahashi, A. &amp; Rocha, D. (2014)
              </Typography>
              <Typography variant="body2" paragraph>
                D(H)-Cluster Langevin Code and Some Calculated Results. <em>Proc. JCF-14</em>, pp. 113–140. Published BASIC Langevin code listing (the base code behind later DDL variants); reproduction is a separate task, not implemented here.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [takahashi2016jcf16] Takahashi, A. (2016)
              </Typography>
              <Typography variant="body2" paragraph>
                Chaotic End-State Oscillation of 4H/TSC and WS Fusion. <em>Proc. JCF16</em> (Kyoto, 11–12 Dec 2015), pp. 41–65. The weak-strong (WS) yield is the author’s estimate, conditional on an assumed end-state lifetime.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [takahashi2016] Takahashi, A. (2016)
              </Typography>
              <Typography variant="body2" paragraph>
                Fundamentals of Rate Theory for CMNS (Tetrahedral Symmetric Condensate). <em>Journal of Condensed Matter Nuclear Science</em>, 19, 298-315.
              </Typography>
              <MuiLink href="https://www.lenr-canr.org/acrobat/TakahashiAfundamenta.pdf" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                Full text (LENR-CANR.org)
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [takahashi2026brief] Takahashi, A. (2026)
              </Typography>
              <Typography variant="body2" paragraph>
                4HTSC WS Fusion Theory in brief view (Weak-Strong protium channel; not Woods–Saxon). ResearchGate publication 412949900. Cited as literature context for the existing Takahashi TSC module; not implemented as a separate theory_id. The WS yield is the author’s estimate, conditional on an assumed end-state lifetime and on an unresolved weak-capture threshold (272 keV in the decks vs 0.782 MeV for capture by a free proton).
              </Typography>
              <MuiLink href="https://www.researchgate.net/publication/412949900_4HTSC_WS_Fusion_Theory_in_brief_view" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                ResearchGate 412949900
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [czerski2024a] Czerski, K. et al. (2024)
              </Typography>
              <Typography variant="body2" paragraph>
                Observation of Thermal Deuteron-Deuteron Fusion in Ion Tracks. <em>arXiv:2409.02112</em>.
              </Typography>
              <MuiLink href="https://arxiv.org/abs/2409.02112" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                arXiv:2409.02112
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [kadeisvili2013] Kadeisvili, J.V., Lynch, C., Yang, Y. (2013)
              </Typography>
              <Typography variant="body2" paragraph>
                Confirmations of Santilli&apos;s Intermediate Controlled Nuclear Fusion of Deuterium and Carbon
                Into Nitrogen Without Harmful Radiations. <em>Open Physical Chemistry Journal</em>, 5, 17–27.
                Primary source for the speculative <code>santilli_icnf</code> phenomenological stub (D+C→N arc path);
                does not prove LENR and does not close EQ-OPEN-*.
              </Typography>
              <MuiLink
                href="https://www.santilli-foundation.org/docs/ICNF-Conf-2013.pdf"
                target="_blank"
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                ICNF-Conf-2013.pdf (Bentham Open)
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [michaelson1977] Michaelson, H.B. (1977)
              </Typography>
              <Typography variant="body2" paragraph>
                The work function of the elements and its periodicity. <em>Journal of Applied Physics</em>, 48, 4729.
                Preferred polycrystal Pd/Ni work-function anchors for liquid-phase thermionic helpers
                (<code>liquid_phase_pd</code> / <code>liquid_phase_ni</code>); liquid-surface Wf remains GAP.
              </Typography>
              <MuiLink href="https://doi.org/10.1063/1.323539" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                doi:10.1063/1.323539
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [dubridge1932] DuBridge, L.A. &amp; Roehr, W.W. (1932)
              </Typography>
              <Typography variant="body2" paragraph>
                Photoelectric and thermionic properties of palladium. <em>Physical Review</em>, 39, 99.
                Pd Richardson A ≈60 A cm⁻² K⁻²{' '}
                <ClaimTierChip
                  tier="established_reference"
                  testId="references-dubridge-richardson-a-claim-tier"
                />{' '}
                anchor for <code>liquid_phase_pd</code> (solid surface).
              </Typography>
              <MuiLink href="https://doi.org/10.1103/PhysRev.39.99" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                doi:10.1103/PhysRev.39.99
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [cagran2006] Cagran, C. &amp; Pottlacher, G. (2006)
              </Typography>
              <Typography variant="body2" paragraph>
                Thermophysical Properties of Palladium. <em>Platinum Metals Review</em>, 50, 144–149.
                Pulse-heating melt / liquid Pd thermophysics cite for <code>liquid_phase_pd</code> Tm/enthalpy planning.
              </Typography>
              <MuiLink href="https://doi.org/10.1595/147106706X129079" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                doi:10.1595/147106706X129079
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [verbruggen1984] Verbruggen, A.H. et al. (1984)
              </Typography>
              <Typography variant="body2" paragraph>
                Hall Voltage Induced by Hydrogen Diffusion in Palladium. <em>Physical Review Letters</em>, 52, 1625.
                Verbruggen Hall measurement supports a direct-force contribution; total electromigration Z* ≈1{' '}
                <ClaimTierChip
                  tier="speculative_exploratory"
                  testId="references-verbruggen-zstar-claim-tier"
                />{' '}
                used as a model assumption while <code>phase_fraction_liquid = 0</code> (not a total-Z* measurement); liquid H/D Z* is GAP.
              </Typography>
              <MuiLink href="https://doi.org/10.1103/PhysRevLett.52.1625" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                doi:10.1103/PhysRevLett.52.1625
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [fox1933] Fox, G.W. &amp; Bowie, R.M. (1933)
              </Typography>
              <Typography variant="body2" paragraph>
                A New Method for Determining the Thermionic Work Functions of Metals and Its Application to Nickel.{' '}
                <em>Physical Review</em>, 44, 345–348.
                Ni Richardson A ≈1.38×10³ A cm⁻² K⁻²{' '}
                <ClaimTierChip
                  tier="established_reference"
                  testId="references-fox-richardson-a-claim-tier"
                />{' '}
                anchor for <code>liquid_phase_ni</code> (solid surface; never reuse Pd DuBridge A).
              </Typography>
              <MuiLink href="https://doi.org/10.1103/PhysRev.44.345" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                doi:10.1103/PhysRev.44.345
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [ishikawa2004] Ishikawa, T., Paradis, P.-F. &amp; Saita, Y. (2004)
              </Typography>
              <Typography variant="body2" paragraph>
                Thermophysical Property Measurements of Molten Nickel Using an Electrostatic Levitation Furnace.
                <em> Journal of the Japan Institute of Metals</em>, 68, 781–786.
                ESL liquid-Ni density / thermophysics cite for <code>liquid_phase_ni</code> Tm planning.
              </Typography>
              <MuiLink href="https://doi.org/10.2320/jinstmet.68.781" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                doi:10.2320/jinstmet.68.781
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [rsc_ni] Royal Society of Chemistry — Nickel
              </Typography>
              <Typography variant="body2" paragraph>
                Periodic Table elemental melting point Tm = 1728 K{' '}
                <ClaimTierChip
                  tier="established_reference"
                  testId="references-rsc-ni-tm-claim-tier"
                />{' '}
                anchor for <code>liquid_phase_ni</code>.
                {/* Key kept as rsc_ni until a verified AuthorYear publication date is established. */}
              </Typography>
              <MuiLink href="https://periodic-table.rsc.org/element/28/nickel" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                periodic-table.rsc.org/element/28/nickel
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [santilli2007] Santilli, R.M. (2007)
              </Typography>
              <Typography variant="body2" paragraph>
                The Novel Controlled Intermediate Nuclear Fusion and its Possible Industrial Realization…
                <em> Journal of Applied Sciences</em>, 7, 1679–1698. Related-only precursor ICNF / hadronic-reactor
                proposal for <code>santilli_icnf</code> v1 — <strong>not modeled</strong> (magnecule dynamics out of scope).
              </Typography>
              <MuiLink
                href="https://doi.org/10.3923/jas.2007.1679.1698"
                target="_blank"
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem', mr: 2 }}
              >
                DOI: 10.3923/jas.2007.1679.1698
              </MuiLink>
              <MuiLink
                href="https://scialert.net/fulltext/?doi=jas.2007.1679.1698"
                target="_blank"
                rel="noopener noreferrer"
                sx={{ fontSize: '0.875rem' }}
              >
                SciAlert fulltext
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [kasagi2026] Kasagi, J., Itoh, T., Shibasaki, Y., Iwamura, Y. (2026)
              </Typography>
              <Typography variant="body2" paragraph>
                Measurement of Radiant Spectrum for Excess Heat Generation in NiCu and Ni Thin Film During Hydrogen Gas Desorption. <em>Journal of Condensed Matter Nuclear Science</em>, 41, 62–72.
              </Typography>
              <MuiLink href="https://doi.org/10.70923/001c.163335" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.70923/001c.163335
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [celani2019] Celani, F. et al. (2019)
              </Typography>
              <Typography variant="body2" paragraph>
                Steps to Identify Main Parameters for AHE Generation in Sub-micrometric Materials: Measurements by Isoperibolic and Air-flow Calorimetry. <em>Journal of Condensed Matter Nuclear Science</em>, 29, 52–74. Exploratory MoE only (12 ± 2 W near-miss; instrument_precision / indetermination class){' '}
                <ClaimTierChip
                  tier="speculative_exploratory"
                  testId="references-celani-claim-tier"
                />{' '}
                — not discovery-grade.
              </Typography>
              <MuiLink href="https://doi.org/10.70923/001c.72494" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.70923/001c.72494
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [czerski2022] Czerski, K. et al. (2022)
              </Typography>
              <Typography variant="body2" paragraph>
                Threshold resonance in the ⁴He compound nucleus and DD fusion at thermal energies. <em>Physical Review C</em> 106, L011601.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [engrxiv6438] Surface Ir/Rh screening DFT (2026)
              </Typography>
              <Typography variant="body2" paragraph>
                Enhancement of Electronic Screening and Coulomb Barrier Suppression in D-Pd LENR Systems through Ir and Rh Surface Engineering. <em>engrXiv</em> doi:10.31224/6438. Theoretical prior only.
              </Typography>
              <MuiLink href="https://doi.org/10.31224/6438" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.31224/6438
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                Application datasets and reviewer pack (v1)
              </Typography>
              <Typography variant="body2" paragraph>
                Versioned JSON under <code>LENR_SIM_APP_v2/datasets/</code> (literature baselines, screening priors, Parkhomov curated subset, Q1–Q5 register, PRED-01…07). Smoke reviewer pack: <code>datasets/reviewer_packs/smoke/</code>. Guide: <code>LENR_SIM_APP_v2/docs/v0.3.6-beta/RESEARCHER_REVIEW_PACK.md</code>. Lean would-close-if IDs: <code>EQ-OPEN-EC-DEFICIT-01</code>, <code>EQ-OPEN-YIELD-BAND-01</code>; the five <code>EQ-OPEN-*</code> obligations remain OPEN.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [hagelstein2025] Hagelstein, P. L. (2025)
              </Typography>
              <Typography variant="body2" paragraph>
                Phonon-nuclear coupling and coherent energy exchange in condensed matter (updated treatment). <em>Journal of Condensed Matter Nuclear Science</em>.
              </Typography>
              <MuiLink href="https://www.lenr-canr.org/acrobat/HagelsteinPcoherenten.pdf" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem', mr: 2 }}>
                Related: coherent energy exchange (LENR-CANR)
              </MuiLink>
              <MuiLink href="https://www.iscmns.org/CMNS/CMNS.htm" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                ISCMNS / JCMNS archive
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [floquetwkb2026] Floquet-WKB barrier-penetration analysis (2026)
              </Typography>
              <Typography variant="body2" paragraph>
                Floquet-WKB treatment of time-periodic barrier penetration for trapped-state reaction rates (supporting analysis for the trapped-state formalism).
              </Typography>
              <MuiLink href="https://doi.org/10.14293/PR2199.002776.v1" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.14293/PR2199.002776.v1
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [parkhomov2018] Parkhomov, A. G. (2018)
              </Typography>
              <Typography variant="body2" paragraph>
                Database of LENR transmutation reactions (curated subset). <em>LENR Academy</em>. Used for transmutation-pathway validation.
              </Typography>
              <MuiLink href="https://www.lenr-forum.com/" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                LENR Forum (community discussion / mirrors)
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [miles1993] Miles, M. H. et al. (1993)
              </Typography>
              <Typography variant="body2" paragraph>
                Correlation of excess power and helium-4 production in the D/Pd system. <em>Journal of Electroanalytical Chemistry</em>, 346(1-2), 99-117.
              </Typography>
              <MuiLink href="https://www.lenr-canr.org/acrobat/MilesMHcorrelatio.pdf" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem', mr: 2 }}>
                Full text (LENR-CANR.org)
              </MuiLink>
              <MuiLink href="https://doi.org/10.1016/0022-0728(93)85006-3" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                Related DOI (J. Electroanal. Chem.)
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [hagelstein2010] / [hagelstein2012] / [hagelstein2015] Hagelstein phonon-nuclear
              </Typography>
              <Typography variant="body2" paragraph>
                Hagelstein (2010, <em>Naturwissenschaften</em> 97, 345); Hagelstein (2012, JCMNS 12, 18);
                Hagelstein &amp; Chaudhary (2015, JCMNS 16, 46). Primary sources for the speculative
                <code>hagelstein_phonon</code> ARA P1 energy-accounting scaffold. Does <strong>not</strong> close
                EQ-OPEN-MEV-01; rates are not inferred from the phonon count.
              </Typography>
              <MuiLink href="https://www.lenr-canr.org/acrobat/HagelsteinPcoherenten.pdf" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                Related coherent energy exchange (LENR-CANR)
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [guffey2016] Guffey et al. (2016)
              </Typography>
              <Typography variant="body2" paragraph>
                Dual-laser / phonon-stimulation excess-heat non-replication (<em>JCMNS</em> 20). Contested critique
                cited beside Hagelstein phonon-nuclear claims; does <strong>not</strong> prove or disprove LENR,
                and does not close EQ-OPEN-MEV-01.
              </Typography>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                [widomlarsen2006] Widom, A. &amp; Larsen, L. (2006)
              </Typography>
              <Typography variant="body2" paragraph>
                Ultra low momentum neutron catalyzed nuclear reactions on metallic hydride surfaces.
                Basis for the speculative three-body <code>p+e⁻→n</code> step (critiqued by Tennfors 2013).
              </Typography>
              <MuiLink href="https://arxiv.org/abs/nucl-th/0608059" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem', mr: 2 }}>
                arXiv:nucl-th/0608059
              </MuiLink>
              <MuiLink href="https://doi.org/10.1140/epjc/s2006-02479-8" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                DOI: 10.1140/epjc/s2006-02479-8
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                Electron-screening sources [raiola2002], [huke2008], [czerski2023], [screeningreview2024]
              </Typography>
              <Typography variant="body2" paragraph>
                Raiola et al. (2002, deuteron screening in metals); Huke et al. (2008,
                <em> Phys. Rev. C</em> 78, 015803); Czerski et al. (2023, Pd screening);
                and the 2024 screening-potential review. These constrain the screening-potential priors used by the
                reaction-rate engine and UQ (<code>screening_data.py</code>).
              </Typography>
              <MuiLink href="https://doi.org/10.1103/PhysRevC.78.015803" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem', mr: 2 }}>
                huke2008 DOI
              </MuiLink>
              <MuiLink href="https://doi.org/10.1016/j.physletb.2023.137750" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem', mr: 2 }}>
                czerski2023 DOI
              </MuiLink>
              <MuiLink href="https://doi.org/10.3390/particles7030050" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                screeningreview2024 DOI
              </MuiLink>
            </ListItem>

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }}>
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                Supplementary keys [storms2015], [tennfors2013], [steinetz2020exp], [pines2020theory]
              </Typography>
              <Typography variant="body2" paragraph>
                Storms (2015, NAE critical review); Tennfors (2013, critique of Widom–Larsen / coherence assumptions);
                Steinetz et al. (2020, NASA lattice-confinement fusion — experiment); and the companion
                Pines et al. (2020, theory). Used by the three-body rate mode and NASA LCF gates.
              </Typography>
              <MuiLink href="https://doi.org/10.1140/epjp/i2013-13015-3" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem', mr: 2 }}>
                tennfors2013 DOI
              </MuiLink>
              <MuiLink href="https://doi.org/10.1103/PhysRevC.101.044610" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem', mr: 2 }}>
                steinetz2020exp DOI
              </MuiLink>
              <MuiLink href="https://doi.org/10.1103/PhysRevC.101.044609" target="_blank" rel="noopener noreferrer" sx={{ fontSize: '0.875rem' }}>
                pines2020theory DOI
              </MuiLink>
            </ListItem>

            

            

            

            

            

            

            

            <ListItem sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2 }} data-testid="citation-registry-keys">
              <Typography variant="body1" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                Citation registry
              </Typography>
              <Typography variant="body2" paragraph>
                Keys used by datasets, equation IR, and theory-module references. A catalog-source-only or unresolved line is not a recovered bibliography. Listing a key does not raise claim_tier or close EQ-OPEN-*.
              </Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[Assenbaum1987] Assenbaum, H. J., Langanke, K. and Rolfs, C. (1987). Z. Phys. A 327, 461. IR key spelling retained.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[CODATA_rydberg] CODATA Rydberg-constant anchor used by EQ-RYD-01. Edition year was not recovered in this slice.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[Cambridge] Davidson (2001) Intro. to MHD</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[Hill] Sutton &amp; Sherman (1965) Engineering MHD, McGraw-Hill</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[adr_liquid_phase_pd_ni] Internal ADR_LIQUID_PHASE_PD_NI reference used by the liquid-phase Pd/Ni helpers. Not a publication.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[assenbaum1993] IR key on EQ-PRED-02. No Assenbaum 1993 bibliography line was found in the paper, traceability matrix, or module references. Left unresolved.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[berlinguette2019] Berlinguette, C. P. et al. (2019). Revisiting the cold case of cold fusion. Nature 570, 45-51. doi:10.1038/s41586-019-1256-6</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[brenner_sbsl_rev_mod_phys_2002] Brenner, Hilgenfeldt and Lohse, Rev. Mod. Phys. 74, 425 (2002). Citation string already used by collapse_calculated_bounds.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[brillouin2012] Godes, R., George, R., Tanzella, F. and McKubre, M. (2014). Controlled Electron Capture and the Path toward Commercialization. JCMNS 13, 127-137. doi:10.70923/001c.72246. ICCF-17 2012. Percent excess, not catalog 8 W.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[bush1991] Bush B.F. et al. (1991) J. Electroanal. Chem. 304, 271</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[cagran2006] Cagran, C. and Pottlacher, G. (2006). Thermophysical Properties of Palladium. Platinum Metals Rev. 50, 144-149. doi:10.1595/147106706X129079</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[casimir1948] Casimir, H. B. G. (1948). Proc. K. Ned. Akad. Wet. 51, 793.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[caughlan1988] Caughlan &amp; Fowler (1988) At. Data Nucl. Data Tables 40, 283</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[celani2019] Catalog source string: Celani et al., JCMNS 29 (2019) 52-74. A fuller bibliography was not recovered in this slice.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[chubb1990] Chubb T.A. &amp; Chubb S.R. (1990) Fusion Technology 17, 710</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[chubb1994] Chubb S.R. &amp; Chubb T.A. (1994) Trans. Am. Nucl. Soc. 71, 302</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[chubb2004] Catalog source string: Chubb &amp; Chubb, Fusion Technology. Inspected ICCF-11 paper: T.A. Chubb, I. Bloch Ions, Condensed Matter Nuclear Science, 665-677 (2006), https://www.lenr-canr.org/acrobat/ChubbTAiblochions.pdf. Proceedings DOI was not assigned to this catalog row.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[chubb2005] Chubb S.R. (2005) Proc. ICCF-11, 646</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[cleanplanet2018] Catalog source string: Clean Planet Inc.. A fuller bibliography was not recovered in this slice.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[conservation] Model conservation note on EQ-WH-PART-02. Not a publication.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[czerski2022] Czerski et al., Phys. Rev. C 106, L011601 (2022)</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[czerski2024a] Czerski et al., Observation of Thermal Deuteron-Deuteron Fusion in Ion Tracks, arXiv:2409.02112</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[czerski2026] Thulichery et al., Zakopane 2026 / ICCF-27 thermal-spike talks</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[davidson2001] Davidson P.A. (2001) An Intro. to MHD, Cambridge Univ. Press</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[degroot1962] de Groot S.R. &amp; Mazur P. (1962) Non-Equilibrium Thermodynamics</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[delgiudice1998] Del Giudice &amp; Preparata (1998), J. Biol. Phys. 24, 121-137</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[delgiudice2005] Del Giudice E. et al. (2005), Electromagnetic Biology and Medicine</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[deninno1995] Catalog source string: De Ninno et al., ENEA. Inspected ICCF-5 Bertalot, De Ninno et al. paper is Pd electrolysis and has no DOI; it was not assigned as the catalog Ti-D heat row.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[driven_beam_mh_null] LENR_SIM F08 honesty null. Synthetic catalog record, not a publication.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[dubridge1932] DuBridge, L. A. and Roehr, W. W. (1932). Photoelectric and thermionic properties of palladium. Phys. Rev. 39, 99. doi:10.1103/PhysRev.39.99</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[flannigan_suslick_nature_2005] Flannigan and Suslick, Nature 2005, emission-band anchor named in collapse_calculated_bounds. Title and pages were not recovered in this slice.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[fleischmann1989] Fleischmann, M. and Pons, S. (1989). Electrochemically induced nuclear fusion of deuterium. J. Electroanal. Chem. 261, 301-308. doi:10.1016/0022-0728(89)80006-3</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[fomitchevzamilov2024] Fomitchev-Zamilov, M. (2024). Observation of neutron emission during acoustic cavitation of deuterated titanium powder. Sci. Rep. 14, 11517. doi:10.1038/s41598-024-62055-6. Peak neutron rate in excess of 6500 CPM. Author: spallation not ruled out. Detector-only.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[fomitchevzamilov2024a] Fomitchev-Zamilov, M. (2024-05-29). Critical Review of Bin-Juine Huang et al. Paper. Maximus Energy. Methodology critique of Huang 2024, not a measured heat value and not a veto.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[focardi1994] Focardi S. et al. (1994) Proc. ICCF-4, EPRI TR-104188</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[focardi1998] Focardi S. &amp; Piantelli F. (1998) Nuovo Cimento A 111, 1233</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[fox1933] Fox, G. W., &amp; Bowie, R. M. (1933). A New Method for Determining the Thermionic Work Functions of Metals and Its Application to Nickel. *Physical Review*, 44, 345–348. Ni Richardson \(A \approx 1.38\times10^3\,\mathrm{'{'}A\,cm^{'{'}-2{'}'}\,K^{'{'}-2{'}'}{'}'}\) anchor for `liquid_phase_ni` (solid surface). DOI: [10.1103/PhysRev.44.345](https://doi.org/10.1103/PhysRev.44.345)</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[gamow1928] Gamow, G. (1928). Z. Phys. 51, 204.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[groot1962] de Groot S.R. &amp; Mazur P. (1962) Non-Equilibrium Thermodynamics</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[guffey2016] Guffey, M. J., Tang, Y. and King, P. J. (2016). Attempted Replication of Excess Heat in the Letts Dual-laser Experiment. JCMNS 20, 1-28. doi:10.70923/001c.72403. Average excess 6.1 +/- 21.6 mW. Does not close EQ-OPEN-MEV-01.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[hagelstein2010] Hagelstein, P. L. (2010). Lattice-induced nuclear excitation and energy release. Naturwissenschaften 97, 345-352. Cited by hagelstein_phonon.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[hagelstein2010a] Legacy module phonon_coupling_legacy cites Hagelstein P.L. (2010) J. Cond. Mat. Nucl. Phys. 3, 41. The inspected JCMNS 3 (2010) 41-49 article at that location is Hagelstein, Secondary Neutron Yield in the Presence of Energetic Alpha Particles in PdD, doi:10.70923/001c.72119. That article is not the Naturwissenschaften phonon paper cited as hagelstein2010. The legacy module text was not retargeted.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[hagelstein2012] Hagelstein P.L. (2012) J. Condensed Matter Nucl. Sci. 12, 18</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[hagelstein2015] Hagelstein P.L. &amp; Chaudhary I.U. (2015) JCMNS 16, 46</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[hagelstein2025] Hagelstein phonon-coupling / lossy spin-boson key used by IR and hagelstein_phonon. The catalog row hagelstein-phonon-2010 still carries this key; its catalog source is ICCF-15, and no single ICCF-15 replacement was selected.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[hartmann1937] Hartmann J. (1937) Kgl. Danske Videnskab. Mat.-Fys. Medd. 15(6)</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[heisenberg_euler_1936] Heisenberg-Euler effective Lagrangian, named in bubble_lattice_interaction. The key year is 1936; a fuller bibliographic line was not recovered in this slice.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[higashizono2009] Higashizono Y. et al. (2009) Proc. ICCF-15, 435</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[holmlid2013] Holmlid, L. (2013). Direct observation of particles &gt;10 MeV/u from ultra-dense deuterium. arXiv:1302.2781.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[holmlid2015] Holmlid, L. (2015). Neutral multi-MeV/u particles from laser-induced processes. Catalogued as arXiv:1508.01332 in holmlid_udh.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[huang2024] Huang, B.-J. et al. (2024). Water can trigger nuclear reaction to produce energy and isotope gases. Sci. Rep. 14, 214. doi:10.1038/s41598-023-50824-8. Editor note 5 January 2024: conclusions under criticism. Contested EMP. Not Miles 4He.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[huba2003] Huba J.D. (2003) Space Sci. Rev. 107, 175–190 — Hall MHD</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[hylenr2026] Catalog source string: ICCF-27 presentation; 22 Sep 2026 press. A fuller bibliography was not recovered in this slice.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[ichimaru1993] Ichimaru S. (1993), Rev. Mod. Phys. 65, 255</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[ishikawa2004] Ishikawa, T., Paradis, P.-F. and Saita, Y. (2004). Thermophysical Property Measurements of Molten Nickel Using an Electrostatic Levitation Furnace. J. Jpn. Inst. Met. 68, 781-786. doi:10.2320/jinstmet.68.781</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[iwamura2002] Iwamura, Y. et al. (2002). Elemental analysis of Pd complexes: effects of D2 gas permeation. Jpn. J. Appl. Phys. 41, 4642. doi:10.1143/JJAP.41.4642. This key remains on iwamura-sr-mo-2006 because the ICCF-12 source named on that row was not uniquely identified.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[iwamura2004] Iwamura Y. et al. (2004) Proc. ICCF-11, 339</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[kadeisvili2013] Kadeisvili, J. V., Lynch, C., &amp; Yang, Y. (2013). Confirmations of Santilli’s Intermediate Controlled Nuclear Fusion of Deuterium and Carbon Into Nitrogen Without Harmful Radiations. *Open Physical Chemistry Journal*, 5, 17–27. Primary source for the speculative `santilli_icnf` phenomenological stub; does **not** prove LENR.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[kasagi2026] Kasagi, J. et al. (2026). Radiation calorimetry of NiCu multilayer films. J. Condensed Matter Nucl. Sci. 41, 62-72. doi:10.70923/001c.163335</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[kim2009] Kim, Y. E. (2009). Theory of Bose-Einstein condensation mechanism for deuteron-induced nuclear reactions. Naturwissenschaften 96, 803-811.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[kim2012] Kim Y.E. &amp; Ward T.E. (2012) JCMNS 6, 101</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[kim2013] Kim Y.E. (2013) J. Condensed Matter Nucl. Sci. 13, 265</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[klimchitskaya2009] Klimchitskaya G.L. et al. (2009), Rev. Mod. Phys. 81, 1827</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[larsenwidom2008] Larsen L. &amp; Widom A. (2008) arXiv:0709.3905</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[letts2003] Letts D. &amp; Cravens D. (2003) Proc. ICCF-10, 159</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[letts2006] Letts D. (2006) Proc. ICCF-12, 159</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[letts2009] Letts D. &amp; Hagelstein P.L. (2009) Proc. ICCF-14, 265</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[lifshitz1956] Lifshitz E.M. (1956), Sov. Phys. JETP 2, 73</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[lindemuth1983] Lindemuth &amp; Kirkpatrick (1983) Nucl. Fusion 23, 263</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[matsumoto1992] Matsumoto T. (1992) Fusion Technology 22, 164</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[matsumoto1995] Matsumoto T. (1995) Fusion Technology 27, 235</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[matsumoto1999] Matsumoto T. collected Nattoh / ENR / ENC papers (1989–1999)</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[matsumoto2000] Matsumoto T. (2000) J. New Energy 5(1), 23</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[mckubre1998] McKubre, M. C. H. and Tanzella, F. L. (1998). Materials issues of loading deuterium into palladium and the association with excess heat production. Proc. ICCF-7, Vancouver, 230.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[mckubre2000] IR key on EQ-PRED-02. No McKubre 2000 bibliography line was found in the paper, traceability matrix, or module references. Left unresolved.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[mckubre2008] McKubre, M. C. H. (2008). The importance of replication. ICCF-14. This key does not name the P13/P14 1992 row; no replacement key was assigned.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[michaelson1977] Michaelson, H. B. (1977). The work function of the elements and its periodicity. *Journal of Applied Physics*, 48, 4729. Preferred polycrystal Pd/Ni \(W_f\) for liquid-phase thermionic helpers. DOI: [10.1063/1.323539](https://doi.org/10.1063/1.323539)</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[miles1993] Miles M.H. et al. (1993) J. Electroanal. Chem. 346, 99</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[miles2000] Miles M.H. (2000) Proc. ICCF-8, 105</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[miles_calorimetric_error_followon] Miles metal-flask anomalous-effects follow-on, CANR MilesManomalouse.pdf, author-stated calorimetric error +/-0.020 W. Not the miles1993 peak-episode uncertainty.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[mit1989replication] Albagli, D. et al. (1990). Measurement and analysis of neutron and gamma-ray emission rates, other fusion products, and power in electrochemical cells having Pd cathodes. J. Fusion Energy 9, 133-148. doi:10.1007/BF02627578. Abstract reports no excess power. Catalog 2.0 W was not recovered.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[mosierboss2009] Mosier-Boss, P. A. et al. (2009). Triple tracks in CR-39 as the result of Pd-D co-deposition. Naturwissenschaften 96, 135-142. doi:10.1007/s00114-008-0449-x. This key does not identify the SPAWAR DPF 2009 technical report; no replacement key was assigned.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[moss_ion_ceiling_jasa_1996] Moss et al., JASA 1996, peak ion temperature anchor named in collapse_calculated_bounds. Title and pages were not recovered in this slice.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[natcommun2026subkev] Enhanced nuclear fusion in the sub-keV energy regime. Nature Communications (2026). doi:10.1038/s41467-026-74421-1</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[nature2025loading] Electrochemical loading enhances deuterium fusion rates in a metal target. Nature (2025). doi:10.1038/s41586-025-09042-7</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[nuclear_mass_tables] Nuclear mass-table anchor used by EQ-QDD-01. Specific compilation year was not recovered in this slice.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[paper_2_4] This manuscript, section 2.4.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[paper_5A_1] This manuscript, section 5A.1.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[paper_5A_2] This manuscript, section 5A.2.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[paper_5A_3] This manuscript, section 5A.3.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[paper_5A_4] This manuscript, section 5A.4.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[paper_5A_5] This manuscript, section 5A.5.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[parkhomov2018] Parkhomov, A. G. (2018). Nuclear reactions in LENR: review of experimental results (LENR Academy curated subset).</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[parkin2004] Parkin &amp; Pudritz (2004) astro-ph/0410075</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[pdg_fermi_constant] PDG Fermi-constant anchor used by EQ-EC-GF-01. Edition year was not recovered in this slice.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[piantelli2012] Piantelli F. (2012) Patent WO2012147045A1</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[plesset1949] Plesset M.S. (1949) J. Appl. Mech. 16, 277–282</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[pouquet1976] Pouquet A. et al. (1976) J. Fluid Mech. 77, 321</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[preparata1991] Preparata G. (1991) QED Coherence in Matter, World Scientific</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[preparata1995] Preparata G. (1995) QED Coherence in Matter, World Scientific</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[pyyhtia2026] Pyyhtiä, K., et al. (2026). Investigation of CR-39 damaging mechanisms in electrochemical environments. *Journal of Electroanalytical Chemistry*, 1013, 120104. DOI: [10.1016/j.jelechem.2026.120104](https://doi.org/10.1016/j.jelechem.2026.120104). OA experimental support that HER nanobubble cavitation damages CR-39 and confounds pit=nuclear interpretations; does **not** prove LENR.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[raiola2002] Raiola, F. et al. (2002). Electron screening in d(d,p)t for deuterated metals. Eur. Phys. J. A 13, 377-382. doi:10.1007/s10050-002-8766-5</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[raiola2002b] Raiola, F. et al. (2002). Electron screening in d(d,p)t for deuterated metals and the periodic table. Phys. Lett. B 547, 193-199. doi:10.1016/S0370-2693(02)02774-0. Table 1 metal Ue values. Distinct from raiola2002.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[rayleigh1917] Rayleigh, Lord (1917) Philos. Mag. 34, 94–98</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[rsc_ni] Royal Society of Chemistry Periodic Table, Nickel. Elemental melting point 1728 K anchor named by liquid_phase_ni. https://periodic-table.rsc.org/element/28/nickel</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[safire2020] Catalog source string: SAFIRE Project. A fuller bibliography was not recovered in this slice.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[santilli2007] Santilli, R. M. (2007). The Novel Controlled Intermediate Nuclear Fusion and its Possible Industrial Realization…. *Journal of Applied Sciences*, 7, 1679–1698. Related-only precursor for `santilli_icnf` v1 — **not modeled**. DOI: [10.3923/jas.2007.1679.1698](https://doi.org/10.3923/jas.2007.1679.1698)</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[schwinger_cold_fusion] Schwinger J. Cold Fusion: A Hypothesis. LENR-CANR acrobat/SchwingerJcoldfusion.pdf. Paper bibliography entry 24.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[schwinger_neal] Schwinger J. Nuclear Energy in an Atomic Lattice. LENR-CANR acrobat/SchwingerJnuclearene.pdf.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[screening] Ichimaru (1993) Rev. Mod. Phys. 65</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[shercliff1953] Shercliff J.A. (1953) Proc. Camb. Phil. Soc. 49, 136</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[shoulders1991] Shoulders K. (1991) EVOs / charge clusters (phenomenological reports). Phenomenological stub only.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[shoulders1996] Shoulders K. &amp; Shoulders S. (1996) observations of charge clusters</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[steinetz2020exp] Steinetz, B. M. et al. (2020). Novel nuclear reactions observed in bremsstrahlung-irradiated deuterated metals. Phys. Rev. C 101, 044610. doi:10.1103/PhysRevC.101.044610</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[storms2007] Storms E. (2007) The Science of Low Energy Nuclear Reaction, World Scientific</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[storms2012] Storms E. (2012) JCMNS 9 — An Explanation of LENR</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[storms2013] Storms E. (2013) JCMNS 11 — Role of Voids</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[storms2014] Storms E. (2014) The Explanation of LENR, Infinite Energy Press</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[storms2026] Storms E. (2026) JCMNS 41 — New and Improved Understanding</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[swartz2006] Swartz M. (2006) Proc. ICCF-11, 335</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[swartz2015] Swartz M. &amp; Hagelstein P.L. (2015) JCMNS 15, 66</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[swartz2021] Swartz M. (2021) JCMNS 33, 1</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[takahashi2011] Takahashi A. (2011) JCMNS 4 — Progress in Condensed Cluster Fusion Theory</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[takahashi2016] Takahashi A. (2016) JCMNS 19, 298</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[takahashi2026] Takahashi A. (2026) 4HTSC WS Fusion Theory in brief view</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[takahashi2026brief] Takahashi A. (2026) 4HTSC WS Fusion Theory in brief view</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[taleyarkhan2002] Taleyarkhan, R. P. et al. (2002). Evidence for nuclear emissions during acoustic cavitation. Science 295, 1868-1873. doi:10.1126/science.1067589. Contested anchor, not proof.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[tennfors2013] Tennfors, E. (2013). On the assumptions for an effective electron mass. Eur. Phys. J. Plus 128, 15. doi:10.1140/epjp/i2013-13015-3</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[valat2026] Catalog source string: ICCF-27 Session 5. A fuller bibliography was not recovered in this slice.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[verbruggen1984] Verbruggen, A. H., et al. (1984). Hall Voltage Induced by Hydrogen Diffusion in Palladium. *Physical Review Letters*, 52, 1625. Hall / direct-force contribution; total electromigration \(Z^*\) ≈1 used as a **model assumption** while \(f_L=0\) (not a total-\(Z^*\) measurement); liquid H/D \(Z^*\) remains GAP. DOI: [10.1103/PhysRevLett.52.1625](https://doi.org/10.1103/PhysRevLett.52.1625)</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[vysotskii2001] Vysotskii V.I. et al. (2001) Ann. Fond. L. de Broglie 26, 475</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[vysotskii2009] Vysotskii V.I. &amp; Kornilova A.A. (2009) Nuclear Fusion in Biological Systems</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[vysotskii2013] Vysotskii V.I. &amp; Kornilova A.A. (2013) Eur. Phys. J. A 49, 99</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[wentzel1926] Wentzel G. (1926), Z. Phys. 38, 518 (WKB)</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[widomlarsen2006] Widom, A. and Larsen, L. (2006). Ultra low momentum neutron catalyzed nuclear reactions on metallic hydride surfaces. Eur. Phys. J. C 46, 107. doi:10.1140/epjc/s2006-02479-8. arXiv:nucl-th/0608059.</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[widomlarsen2007] Widom A. &amp; Larsen L. (2007) arXiv:nucl-th/0608059v2</Typography>
              <Typography variant="body2" paragraph sx={{ mb: 0.5 }}>[xu2013] NACRE II — Xu et al. (2013) Nucl. Phys. A 918, 61–169</Typography>
            </ListItem>
          </List>

          <Divider sx={{ my: 3 }} />
          
          <Alert severity="info">
            <AlertTitle><strong>Additional Resources</strong></AlertTitle>
            <Typography variant="body2" paragraph>
              For comprehensive LENR research archives, visit:
            </Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
              <MuiLink href="https://www.lenr-canr.org" target="_blank" rel="noopener noreferrer">
                LENR-CANR.org - Cold Fusion Archive
              </MuiLink>
              <MuiLink href="https://www.lenr-forum.com/" target="_blank" rel="noopener noreferrer">
                LENR Forum - Low Energy Nuclear Reactions Community
              </MuiLink>
            </Box>
          </Alert>
  </>);}