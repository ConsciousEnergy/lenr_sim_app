/**
 * Ranking tab — association rank, relevance map; reviewer panels collapsed by default.
 * Scores = model association, not empirical P(LENR) / lab posteriors.
 */
import React from 'react';
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  FormControl,
  FormControlLabel,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Slider,
  Stack,
  Switch,
  Typography,
} from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import { PlayArrow as PlayArrowIcon } from '@mui/icons-material';
import AssociationRankPanel from './AssociationRankPanel';
import ClaimTierChip from './ClaimTierChip';
import RelevanceMap from './RelevanceMap';
import ReviewerAnalyticsPanels from './ReviewerAnalyticsPanels';
import { formatAssociationScore, formatRunSpread, formatSensitivity, isUncalibratedScore } from './analyticsFormatters';

export default function AnalyticsRankingTab({
  campaignOverlay,
  graphData,
  theoryScores,
  graphLoading,
  graphError,
  selectedCategory,
  onSelectedCategory,
  selectedProperty,
  onSelectedProperty,
  propertiesTaxonomy = {},
  minScoreFilter,
  onMinScoreFilter,
  scoreMode,
  onScoreMode,
  literatureScoreMode,
  onLiteratureScoreMode,
  onRunScores,
  onUsePersistedScores,
  onNodeClick,
}) {
  return (
    <Stack spacing={2}>
      <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600 }}>
        Model association ranking
      </Typography>
      <Typography variant="body2" color="text.secondary" data-testid="ranking-honesty-blurb">
        Ranked scores are five-factor GM × claim-tier under stated conditions — not laboratory
        posteriors and not EQ-OPEN discharge. Eligible / AFFIRM bookkeeping stays separate from
        OPEN closed.
      </Typography>
      <AssociationRankPanel overlay={campaignOverlay} />

      <Box sx={{ display: 'flex', gap: 2, flexDirection: { xs: 'column', lg: 'row' } }}>
        <Box sx={{ flex: 3, minWidth: 0 }}>
          <Paper sx={{ p: 2, display: 'flex', flexDirection: 'column' }}>
            <Box
              sx={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                mb: 1,
                flexWrap: 'wrap',
                gap: 1,
              }}
            >
              <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600 }}>
                Theory relevance network
              </Typography>
              <Stack direction="row" spacing={1} alignItems="center" flexWrap="wrap" useFlexGap>
                <FormControl size="small" sx={{ minWidth: 130 }}>
                  <InputLabel>Category</InputLabel>
                  <Select
                    value={selectedCategory}
                    label="Category"
                    onChange={(e) => onSelectedCategory(e.target.value)}
                  >
                    <MenuItem value="">All</MenuItem>
                    <MenuItem value="mechanism">Mechanism</MenuItem>
                    <MenuItem value="measurement">Measurement</MenuItem>
                    <MenuItem value="engineering">Engineering</MenuItem>
                    <MenuItem value="triggering">Triggering</MenuItem>
                  </Select>
                </FormControl>
                <FormControl size="small" sx={{ minWidth: 160 }}>
                  <InputLabel>Property</InputLabel>
                  <Select
                    value={selectedProperty}
                    label="Property"
                    onChange={(e) => onSelectedProperty(e.target.value)}
                  >
                    <MenuItem value="">All Properties</MenuItem>
                    {Object.entries(propertiesTaxonomy).map(([key]) => (
                      <MenuItem key={key} value={key}>
                        {key.replace(/_/g, ' ')}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <Typography variant="caption" color="text.secondary" sx={{ whiteSpace: 'nowrap' }}>
                    Min: {minScoreFilter}%
                  </Typography>
                  <Slider
                    value={minScoreFilter}
                    onChange={(e, v) => onMinScoreFilter(v)}
                    min={0}
                    max={100}
                    size="small"
                    sx={{ width: 100 }}
                  />
                </Box>
                <Button
                  variant={scoreMode === 'live' ? 'contained' : 'outlined'}
                  size="small"
                  startIcon={<PlayArrowIcon />}
                  onClick={() => onRunScores()}
                  disabled={graphLoading}
                  data-testid="run-live-scores"
                >
                  Run live scores
                </Button>
                <FormControlLabel
                  control={
                    <Switch
                      size="small"
                      checked={literatureScoreMode === 'five_factor_plus_literature'}
                      onChange={(event) => {
                        onLiteratureScoreMode(
                          event.target.checked
                            ? 'five_factor_plus_literature'
                            : 'five_factor',
                        );
                      }}
                      inputProps={{ 'aria-label': 'Literature likelihood' }}
                    />
                  }
                  label="Literature likelihood"
                />
                <Button
                  variant={scoreMode === 'persisted_mean' ? 'contained' : 'outlined'}
                  size="small"
                  disabled={graphLoading || !(campaignOverlay?.n_runs > 0)}
                  onClick={onUsePersistedScores}
                  data-testid="use-persisted-scores"
                >
                  Use SQL means
                </Button>
              </Stack>
            </Box>
            {campaignOverlay?.n_runs > 0 && (
              <Alert severity="info" sx={{ mb: 1 }} data-testid="campaign-overlay-disclaimer">
                {scoreMode === 'persisted_mean'
                  ? `Node size uses mean final_score from ${campaignOverlay.n_runs} persisted theory_runs (SQL).`
                  : 'Live five-factor scores at stated conditions. SQL means are available via Use SQL means.'}{' '}
                This is model-output association, not empirical confidence. Curated edge strength
                is unchanged. SQL mean is not experimental confirmation.
              </Alert>
            )}
            <Stack direction="row" spacing={0.5} sx={{ mb: 1, flexWrap: 'wrap', gap: 0.5 }}>
              {campaignOverlay?.score_formula && (
                <Chip
                  size="small"
                  variant="outlined"
                  label={campaignOverlay.score_formula}
                  data-testid="score-formula-chip"
                />
              )}
              <Chip
                size="small"
                variant="outlined"
                label="persisted sensitivity: not computed"
                data-testid="sensitivity-note-chip"
              />
              {campaignOverlay?.n_runs > 0 && (
                <Chip
                  size="small"
                  variant="outlined"
                  label={`N=${campaignOverlay.n_runs}`}
                  data-testid="overlay-n-chip"
                />
              )}
            </Stack>
            <Box sx={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
              <RelevanceMap
                graphData={graphData}
                scores={theoryScores}
                campaignOverlay={campaignOverlay}
                scoreMode={scoreMode}
                loading={graphLoading}
                error={graphError}
                onNodeClick={onNodeClick}
                onRunScores={onRunScores}
                selectedProperty={selectedProperty || null}
                selectedCategory={selectedCategory || null}
                minScore={minScoreFilter}
              />
            </Box>
          </Paper>
        </Box>

        <Box sx={{ flex: 1, minWidth: 260 }}>
          <Paper sx={{ p: 2, maxHeight: 720, overflow: 'auto' }}>
            <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600 }} gutterBottom>
              Theory scores
              <Chip
                size="small"
                sx={{ ml: 1 }}
                label={scoreMode === 'persisted_mean' ? 'SQL mean' : 'Live'}
                data-testid="score-mode-chip"
              />
              <Chip
                size="small"
                sx={{ ml: 1 }}
                variant="outlined"
                label={literatureScoreMode}
                data-testid="live-score-mode-chip"
              />
            </Typography>
            {theoryScores ? (
              Object.entries(theoryScores)
                .sort(([, a], [, b]) => (b.final_score || 0) - (a.final_score || 0))
                .map(([tid, s]) => (
                  <Card key={tid} variant="outlined" sx={{ mb: 1 }}>
                    <CardContent sx={{ py: 1, px: 1.5, '&:last-child': { pb: 1 } }}>
                      <Box
                        sx={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          flexWrap: isUncalibratedScore(tid, s) ? 'wrap' : 'nowrap',
                          gap: 0.5,
                        }}
                      >
                        <Typography variant="body2" fontWeight={600} sx={{ fontSize: '0.8rem' }}>
                          {tid.replace(/_/g, ' ')}
                        </Typography>
                        <Stack
                          direction="row"
                          spacing={0.5}
                          alignItems="center"
                          useFlexGap={isUncalibratedScore(tid, s)}
                          flexWrap={isUncalibratedScore(tid, s) ? 'wrap' : 'nowrap'}
                        >
                          <Chip
                            label={formatAssociationScore(s.final_score, { ...s, theory_id: tid })}
                            size="small"
                            sx={{
                              fontWeight: 700,
                              bgcolor:
                                isUncalibratedScore(tid, s)
                                  ? '#607D8B'
                                  : s.final_score > 0.7
                                    ? '#4CAF50'
                                    : s.final_score > 0.4
                                      ? '#FF9800'
                                      : '#F44336',
                              color: '#fff',
                              fontSize: '0.7rem',
                            }}
                            data-testid={`score-association-${tid}`}
                          />
                          {s.claim_tier ? (
                            <ClaimTierChip
                              tier={s.claim_tier}
                              testId={`score-claim-tier-${tid}`}
                            />
                          ) : (
                            <ClaimTierChip
                              tier="speculative_exploratory"
                              testId={`score-claim-tier-${tid}`}
                            />
                          )}
                        </Stack>
                      </Box>
                      <Stack
                        direction="row"
                        spacing={0.3}
                        sx={{ mt: 0.5, flexWrap: 'wrap', gap: 0.3 }}
                      >
                        {!isUncalibratedScore(tid, s) && (
                          <>
                            <Chip
                              label={`Phys: ${(s.physical_consistency * 100).toFixed(0)}%`}
                              size="small"
                              variant="outlined"
                              sx={{ fontSize: '0.6rem' }}
                            />
                            <Chip
                              label={`Exp: ${(s.experimental_agreement * 100).toFixed(0)}%`}
                              size="small"
                              variant="outlined"
                              sx={{ fontSize: '0.6rem' }}
                            />
                            <Chip
                              label={formatSensitivity(s)}
                              size="small"
                              variant="outlined"
                              sx={{ fontSize: '0.6rem' }}
                              data-testid={`score-sens-${tid}`}
                            />
                        </>
                      )}
                        {Number.isFinite(s.n) && (
                          <Chip
                            label={`N=${s.n}`}
                            size="small"
                            variant="outlined"
                            sx={{ fontSize: '0.6rem' }}
                            data-testid={`score-n-${tid}`}
                          />
                        )}
                        {!isUncalibratedScore(tid, s) && formatRunSpread(s.spread_lo ?? s.ci_lo, s.spread_hi ?? s.ci_hi) && (
                          <Chip
                            label={formatRunSpread(s.spread_lo ?? s.ci_lo, s.spread_hi ?? s.ci_hi)}
                            size="small"
                            variant="outlined"
                            sx={{ fontSize: '0.6rem' }}
                            data-testid={`score-ci-${tid}`}
                          />
                        )}
                      </Stack>
                    </CardContent>
                  </Card>
                ))
            ) : (
              <Typography variant="body2" color="text.secondary">
                {graphLoading
                  ? 'Computing scores...'
                  : 'Persisted SQL means appear after Theory Testbed or campaign runs. Click "Run live scores" for the heuristic at default conditions.'}
              </Typography>
            )}
          </Paper>

          <Accordion
            defaultExpanded={false}
            disableGutters
            sx={{ mt: 1, '&:before': { display: 'none' } }}
            data-testid="ranking-advanced-reviewer"
          >
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                Advanced: parameter sweep & validation
              </Typography>
            </AccordionSummary>
            <AccordionDetails sx={{ p: 0 }}>
              <ReviewerAnalyticsPanels />
            </AccordionDetails>
          </Accordion>
        </Box>
      </Box>
    </Stack>
  );
}
