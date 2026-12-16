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
                <em> Conscious Energies</em> (manuscript wording revised 2026-12-16; companion software 0.4.3-beta).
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