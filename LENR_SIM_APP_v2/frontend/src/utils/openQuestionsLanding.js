/**
 * Open Questions landing helpers.
 * Sidebar / wayfinding Open Questions open Results, expand the block, and
 * scroll to the five EQ-OPEN rows. Status stays OPEN; lenr_proved stays false.
 */

export const OPEN_QUESTIONS_TAB = 'open-questions';
export const OPEN_QUESTIONS_BLOCK_ID = 'open-questions';

export const OPEN_QUESTION_STILL_MISSING = Object.freeze({
  'EQ-OPEN-MEV-01':
    'Still missing: a named mechanism and cited bounds that close the open MeV remainder.',
  'EQ-OPEN-RAD-01':
    'Still missing: calibrated heat and gamma (or an upper limit) with detector efficiency.',
  'EQ-OPEN-RATE-01':
    'Still missing: a named rate path that closes the event budget under measured factors.',
  'EQ-OPEN-EC-01':
    'Still missing: an independent condensed-matter path that supplies at least 0.782 MeV.',
  'EQ-OPEN-YIELD-01':
    'Still missing: time-resolved heat and helium that close the integrated yield.',
});

export const OPEN_QUESTION_SHORT_ROWS = Object.freeze([
  { id: 'EQ-OPEN-MEV-01', stillMissing: OPEN_QUESTION_STILL_MISSING['EQ-OPEN-MEV-01'] },
  { id: 'EQ-OPEN-RAD-01', stillMissing: OPEN_QUESTION_STILL_MISSING['EQ-OPEN-RAD-01'] },
  { id: 'EQ-OPEN-RATE-01', stillMissing: OPEN_QUESTION_STILL_MISSING['EQ-OPEN-RATE-01'] },
  { id: 'EQ-OPEN-EC-01', stillMissing: OPEN_QUESTION_STILL_MISSING['EQ-OPEN-EC-01'] },
  { id: 'EQ-OPEN-YIELD-01', stillMissing: OPEN_QUESTION_STILL_MISSING['EQ-OPEN-YIELD-01'] },
]);

/**
 * @param {string|null|undefined} tabParam
 * @returns {boolean}
 */
export function isOpenQuestionsLanding(tabParam) {
  const value = String(tabParam || '').toLowerCase();
  return value === 'open-questions' || value === 'open-q';
}

/**
 * Scroll the layout Main scroller so the open-questions block is in view.
 * Layout route-change reset sets Main scrollTop to 0; call after that paint.
 * @param {HTMLElement|null} [target]
 * @returns {boolean}
 */
export function scrollMainToOpenQuestions(target = null) {
  const el = target || (typeof document !== 'undefined'
    ? document.getElementById(OPEN_QUESTIONS_BLOCK_ID)
    : null);
  if (!el) return false;
  const main = typeof document !== 'undefined' ? document.querySelector('main') : null;
  if (main && typeof main.scrollTo === 'function') {
    const mainRect = main.getBoundingClientRect();
    const elRect = el.getBoundingClientRect();
    const nextTop = main.scrollTop + (elRect.top - mainRect.top) - 12;
    main.scrollTo({ top: Math.max(0, nextTop), left: 0, behavior: 'instant' });
    return true;
  }
  if (typeof el.scrollIntoView === 'function') {
    el.scrollIntoView({ block: 'start', inline: 'nearest' });
    return true;
  }
  return false;
}
