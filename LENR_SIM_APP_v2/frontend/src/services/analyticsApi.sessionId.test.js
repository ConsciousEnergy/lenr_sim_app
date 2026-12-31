import { getSessionId } from './analyticsApi';

jest.mock('./api', () => ({
  __esModule: true,
  default: { get: jest.fn(), post: jest.fn() },
  ApiError: class ApiError extends Error {},
}));

describe('getSessionId', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('reuses a saved lenr_session_id without regenerating it', () => {
    localStorage.setItem('lenr_session_id', 'session_legacy_saved');
    expect(getSessionId()).toBe('session_legacy_saved');
    expect(getSessionId()).toBe('session_legacy_saved');
    expect(localStorage.getItem('lenr_session_id')).toBe('session_legacy_saved');
  });

  it('creates and stores a crypto-backed id when none is saved', () => {
    const sessionId = getSessionId();
    expect(sessionId).toMatch(/^session_\d+_[0-9a-f]+$/);
    expect(localStorage.getItem('lenr_session_id')).toBe(sessionId);
    expect(getSessionId()).toBe(sessionId);
  });
});
