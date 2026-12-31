/**
 * SPA freeze for the 19-row holdout status board (offline / honesty-fail fallback).
 * Mirrors frozen holdout_split.v1.json assignments and current typed residuals.
 * Never invents σ_Q. Computable holdout count stays 0.
 */
import { OPEN_EQ_IDS } from '../../config/unifiedTheoryScienceEvidence';

const freezeRow = (literature_id, partition, residual_status, extra = {}) =>
  Object.freeze({
    literature_id,
    partition,
    residual_status,
    used_in_holdout_verdict: false,
    z: null,
    ...extra,
  });

export const HOLDOUT_STATUS_BOARD_FREEZE = Object.freeze({
  schema: 'lenr-holdout-status-board-v1',
  source_dataset: 'literature_baselines.v1.json',
  split_dataset: 'holdout_split.v1.json',
  frozen_at: '2026-12-12',
  assignments_sha256:
    '3ca1037e5c8ad318bfe6c889761c4e451c416ff1974dedde7369dbf7572209f9',
  n_rows: 19,
  n_train: 11,
  n_holdout: 5,
  n_holdout_studies: 4,
  n_excluded: 3,
  n_computable_holdout: 0,
  min_computable_holdout_rows: 3,
  verdict: 'insufficient_holdout_data',
  is_experimental_proof: false,
  lenr_proved: false,
  closes_eq_open: false,
  eq_open_status: Object.freeze(
    Object.fromEntries((OPEN_EQ_IDS || []).map((id) => [id, 'OPEN'])),
  ),
  honesty:
    'The frozen holdout currently has 0 computable residuals, so the verdict is insufficient_holdout_data. That status is not a null result about nature and not a positive LENR result. Seed-scale watts are not measurements. Missing sigma_Q is not filled from instrument floors. Train labs are not reused as validation. A later computable holdout residual would still be a model check on a frozen split. lenr_proved stays false; EQ-OPEN-* stay OPEN; claim tiers are unchanged.',
  rows: Object.freeze([
    freezeRow('fleischmann-pons-1989', 'holdout', 'seed_scale_q_not_a_measurement', {
      q_is_seed_scale: true,
    }),
    freezeRow('fleischmann-pons-mit-1989', 'train', 'seed_scale_q_not_a_measurement', {
      q_is_seed_scale: true,
    }),
    freezeRow('mckubre-sri-p13-p14-1992', 'train', 'seed_scale_q_not_a_measurement', {
      q_is_seed_scale: true,
    }),
    freezeRow('mckubre-high-loading-1998', 'train', 'seed_scale_q_not_a_measurement', {
      q_is_seed_scale: true,
    }),
    freezeRow('spawar-cr39-2007', 'holdout', 'not_measured'),
    freezeRow('pyyhtia-cr39-cavitation-2026', 'excluded', 'not_measured', {
      excluded_by: 'detector_control_study',
    }),
    freezeRow('spawar-dpf-2009', 'holdout', 'not_measured'),
    freezeRow('iwamura-cs-pr-2002', 'train', 'not_measured'),
    freezeRow('iwamura-sr-mo-2006', 'train', 'not_measured'),
    freezeRow('brillouin-ni-h-2012', 'train', 'seed_scale_q_not_a_measurement', {
      q_is_seed_scale: true,
    }),
    freezeRow('clean-planet-ni-cu-2018', 'train', 'seed_scale_q_not_a_measurement', {
      q_is_seed_scale: true,
    }),
    freezeRow('taleyarkhan-sonofusion-2002', 'holdout', 'not_measured'),
    freezeRow('chubb-lattice-tunneling-2004', 'excluded', 'not_measured', {
      excluded_by: 'theory_or_model_row',
    }),
    freezeRow('hagelstein-phonon-2010', 'excluded', 'not_measured', {
      excluded_by: 'theory_or_model_row',
    }),
    freezeRow('berlinguette-arpa-e-2019', 'holdout', 'seed_scale_q_not_a_measurement', {
      q_is_seed_scale: true,
    }),
    freezeRow('safire-plasma-2020', 'train', 'seed_scale_q_not_a_measurement', {
      q_is_seed_scale: true,
    }),
    freezeRow('deninno-tid-1995', 'train', 'seed_scale_q_not_a_measurement', {
      q_is_seed_scale: true,
    }),
    freezeRow('miles-1993', 'train', 'computed'),
    freezeRow(
      'parkhomov-cd-wrapped-snm14-contested',
      'train',
      'seed_scale_q_not_a_measurement',
      { q_is_seed_scale: true },
    ),
  ]),
});
