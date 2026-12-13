/**
 * Reaction identity (backend `reaction_spec`, reaction-spec-v1, Review 03 P0-02).
 *
 * The nuclear channel follows the loaded isotope, never the host label. When a
 * run has no backend block yet (e.g. a stream preview), the identity is
 * reported as unresolved rather than guessed from the host.
 */

export const RATE_STATUS_COMPUTED = 'computed';

const RATE_STATUS_LABELS = {
  computed: 'computed',
  unsupported_channel: 'not computed (unsupported channel)',
  population_unknown: 'not computed (population unknown)',
  loaded_isotope_unknown: 'not computed (loaded isotope unknown)',
};

export function formatRateStatus(status) {
  if (!status) return 'unresolved';
  return RATE_STATUS_LABELS[status] || `not computed (${status})`;
}

export function reactionIdentityFromRun(simulationData, parameters) {
  const spec = simulationData?.reaction_spec || {};
  return {
    hostMaterial: spec.host_material || parameters?.hostMaterial || '',
    reactant: spec.requested_reactant || parameters?.reactant || '',
    loadedIsotope: spec.loaded_isotope || null,
    reactionId: spec.reaction_id || null,
    rateStatus: spec.rate_status || null,
  };
}

export function formatReactionIdentity(identity) {
  const reaction = identity.reactionId || 'unresolved';
  const isotope = identity.loadedIsotope || 'unresolved';
  return `${reaction} · loaded ${isotope} in ${identity.hostMaterial || 'host'} · rate ${formatRateStatus(identity.rateStatus)}`;
}
