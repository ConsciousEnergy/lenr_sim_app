/**
 * Live holdout status board fetch — honesty gates.
 */
import {
  fetchHoldoutStatusBoard,
  HOLDOUT_STATUS_BOARD_PATH,
  isHonestHoldoutStatusBoard,
} from './fetchHoldoutStatusBoard';
import { HOLDOUT_STATUS_BOARD_FREEZE } from './holdoutStatusBoardFreeze';

describe('fetchHoldoutStatusBoard honesty', () => {
  test('accepts honest freeze-shaped payload and rejects lock violations', () => {
    expect(isHonestHoldoutStatusBoard(HOLDOUT_STATUS_BOARD_FREEZE)).toBe(true);
    expect(
      isHonestHoldoutStatusBoard({ ...HOLDOUT_STATUS_BOARD_FREEZE, closes_eq_open: true }),
    ).toBe(false);
    expect(
      isHonestHoldoutStatusBoard({ ...HOLDOUT_STATUS_BOARD_FREEZE, lenr_proved: true }),
    ).toBe(false);
    expect(
      isHonestHoldoutStatusBoard({
        ...HOLDOUT_STATUS_BOARD_FREEZE,
        n_computable_holdout: 1,
      }),
    ).toBe(false);
    expect(
      isHonestHoldoutStatusBoard({
        ...HOLDOUT_STATUS_BOARD_FREEZE,
        verdict: 'consistent_with_null_on_holdout',
      }),
    ).toBe(false);
  });

  test('returns live payload on 200 honest JSON', async () => {
    const fetchImpl = jest.fn(async () => ({
      ok: true,
      json: async () => HOLDOUT_STATUS_BOARD_FREEZE,
    }));
    const payload = await fetchHoldoutStatusBoard({ fetchImpl });
    expect(payload.n_rows).toBe(19);
    expect(fetchImpl).toHaveBeenCalledWith(
      expect.stringContaining(HOLDOUT_STATUS_BOARD_PATH),
      expect.objectContaining({ method: 'GET' }),
    );
  });

  test('returns null when honesty locks fail', async () => {
    const fetchImpl = jest.fn(async () => ({
      ok: true,
      json: async () => ({ ...HOLDOUT_STATUS_BOARD_FREEZE, lenr_proved: true }),
    }));
    await expect(fetchHoldoutStatusBoard({ fetchImpl })).resolves.toBeNull();
  });
});
