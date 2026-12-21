import {
  fetchLiteratureHeatComparison,
  isHonestLiteratureHeatComparison,
} from './fetchLiteratureHeatComparison';
import { LITERATURE_HEAT_COMPARISON_FREEZE } from './literatureHeatComparisonFreeze';

jest.mock('../../api/client', () => ({
  apiClient: { get: jest.fn() },
}));

const { apiClient } = require('../../api/client');

describe('fetchLiteratureHeatComparison honesty', () => {
  it('accepts the freeze payload and rejects honesty-lock failures', () => {
    expect(isHonestLiteratureHeatComparison(LITERATURE_HEAT_COMPARISON_FREEZE)).toBe(true);
    expect(
      isHonestLiteratureHeatComparison({
        ...LITERATURE_HEAT_COMPARISON_FREEZE,
        lenr_proved: true,
      }),
    ).toBe(false);
    expect(
      isHonestLiteratureHeatComparison({
        ...LITERATURE_HEAT_COMPARISON_FREEZE,
        engine_fitted_to_literature_watts: true,
      }),
    ).toBe(false);
  });

  it('returns live payload when honesty locks hold', async () => {
    apiClient.get.mockResolvedValue({ data: LITERATURE_HEAT_COMPARISON_FREEZE });
    await expect(fetchLiteratureHeatComparison()).resolves.toEqual(
      LITERATURE_HEAT_COMPARISON_FREEZE,
    );
  });

  it('returns null when the live payload fails honesty locks', async () => {
    apiClient.get.mockResolvedValue({
      data: { ...LITERATURE_HEAT_COMPARISON_FREEZE, closes_eq_open: true },
    });
    await expect(fetchLiteratureHeatComparison()).resolves.toBeNull();
  });
});
