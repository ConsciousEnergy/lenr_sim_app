/**
 * Lean / AFFIRM bookkeeping parked behind Details on the Open Questions lab.
 * Eligible is not OPEN closed. lenr_proved stays false.
 */
import React from 'react';
import { Box, Typography } from '@mui/material';
import AffirmativeUnderwriteHonesty, {
  AFFIRM_ELIGIBLE_BANNER,
} from './AffirmativeUnderwriteHonesty';

const QUESTION_BLOCKS = Object.freeze([
  'q_mev_gap',
  'q_radiation',
  'q_statistical',
  'q_electron_capture',
  'q_integrated_yield',
]);

/**
 * @param {object} props
 * @param {object} props.openQuestions
 */
export default function OpenQuestionsLeanAffirmDetails({ openQuestions }) {
  if (!openQuestions) return null;
  return (
    <Box
      component="details"
      data-testid="open-questions-lean-affirm-details"
      sx={{ mb: 1.5 }}
    >
      <Box component="summary" sx={{ cursor: 'pointer', mb: 0.75 }}>
        <Typography component="span" variant="body2" sx={{ fontWeight: 600 }}>
          Details
        </Typography>
      </Box>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
        When and how under named conditions and data. Not a nature theorem. Not LENR_PROVED.
        Model when/how exploration is distinct from corpus NEXT_LAB MoE asks — Lab Ask met ≠
        EQ-OPEN discharge. {AFFIRM_ELIGIBLE_BANNER}
      </Typography>
      {QUESTION_BLOCKS.map((key) => {
        const block = openQuestions[key];
        if (!block?.affirmative_underwrite) return null;
        return (
          <AffirmativeUnderwriteHonesty
            key={block.id || key}
            underwrite={block.affirmative_underwrite}
            questionId={block.id}
          />
        );
      })}
    </Box>
  );
}
