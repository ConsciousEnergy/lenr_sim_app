import {
  isOpenQuestionsLanding,
  OPEN_QUESTION_SHORT_ROWS,
  OPEN_QUESTIONS_TAB,
} from './openQuestionsLanding';

describe('openQuestionsLanding', () => {
  test('recognizes Open Questions tab aliases', () => {
    expect(OPEN_QUESTIONS_TAB).toBe('open-questions');
    expect(isOpenQuestionsLanding('open-questions')).toBe(true);
    expect(isOpenQuestionsLanding('open-q')).toBe(true);
    expect(isOpenQuestionsLanding('results')).toBe(false);
    expect(isOpenQuestionsLanding(null)).toBe(false);
  });

  test('lists five OPEN still-missing rows and never closes an obligation', () => {
    expect(OPEN_QUESTION_SHORT_ROWS).toHaveLength(5);
    OPEN_QUESTION_SHORT_ROWS.forEach((row) => {
      expect(row.id).toMatch(/^EQ-OPEN-/);
      expect(row.stillMissing).toMatch(/^Still missing:/);
    });
  });
});
