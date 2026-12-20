import { apiClient } from '../api/client';
import { requestRpKmComparison } from './requestRpKmComparison';

jest.mock('../api/client', () => ({
  apiClient: { post: jest.fn() },
}));

describe('requestRpKmComparison', () => {
  test('posts include_dynamics_comparison and returns the diagnostic block', async () => {
    apiClient.post.mockResolvedValue({
      data: {
        dynamics_comparison: { schema: 'rp-km-comparison-v1', inputs_identical: true },
      },
    });
    const comparison = await requestRpKmComparison({
      num_cycles: 2,
      include_km_wall_term_study: true,
    });
    expect(apiClient.post).toHaveBeenCalledWith(
      '/api/unified/bubble-lattice',
      expect.objectContaining({
        num_cycles: 2,
        include_dynamics_comparison: true,
      }),
      expect.objectContaining({ timeout: 60000 }),
    );
    const sent = apiClient.post.mock.calls[0][1];
    expect(sent.include_km_wall_term_study).toBeUndefined();
    expect(comparison.schema).toBe('rp-km-comparison-v1');
  });
});
