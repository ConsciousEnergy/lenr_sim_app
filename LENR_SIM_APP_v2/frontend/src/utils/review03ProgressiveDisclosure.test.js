import {
  PAPER_BENCHMARK_FIXED_EXPOSURE,
  PAPER_BENCHMARK_SUPPLY_BASIS,
  SCREENING_OUTSIDE_RANGE,
  TWO_BODY_BELOW_DISPLAY,
  channelNotComputedSentence,
  deriveFirstResultConclusion,
  missingReactantName,
  normalizeDetailLevel,
} from './review03ProgressiveDisclosure';

const PD_UNDERFLOW = {
  reaction_spec: {
    requested_reactant: 'deuterium',
    loaded_isotope: 'D',
    reaction_id: 'D(d,n)He3',
    rate_status: 'computed',
  },
  reaction_rate_engine: {
    rate: {
      mode: 'two_body',
      rate_status: 'computed',
      rate_per_m3_s: 0,
      provenance: { rate_value_status: 'underflow', log10_rate_per_m3_s: -1945 },
    },
  },
  collapse_results: {
    mechanism_provenance: {
      screening: {
        accuracy_licensed: false,
        approximation_license: 'approximation_not_licensed',
      },
    },
  },
  open_questions: {
    determination: { status: 'RATE_BUDGET_DOES_NOT_CLOSE' },
    q_statistical: { n_events_log10_two_body: -40, paper_benchmark: { compact_sum: '23+12+5−80' } },
    when: { paper_benchmark: { compact_sum: '23+12+5−80' }, active_expected_events: { status: 'withheld' } },
  },
};

describe('review03ProgressiveDisclosure', () => {
  test('unknown detail levels fall back to Explorer', () => {
    expect(normalizeDetailLevel('Developer')).toBe('developer');
    expect(normalizeDetailLevel('nope')).toBe('explorer');
  });

  test('suggested first-result copy appears only when those statuses apply', () => {
    const conclusion = deriveFirstResultConclusion(PD_UNDERFLOW, { reactant: 'deuterium' }, {});
    expect(conclusion.sentences).toEqual([
      TWO_BODY_BELOW_DISPLAY,
      SCREENING_OUTSIDE_RANGE,
      PAPER_BENCHMARK_FIXED_EXPOSURE,
      PAPER_BENCHMARK_SUPPLY_BASIS,
    ]);
    expect(conclusion.showRate).toBe(true);
  });

  test('does not treat null or exact zero as below display range', () => {
    const missing = {
      ...PD_UNDERFLOW,
      reaction_rate_engine: {
        rate: {
          mode: 'two_body',
          rate_status: 'computed',
          rate_per_m3_s: null,
          provenance: { rate_value_status: 'missing' },
        },
      },
    };
    const exactZero = {
      ...PD_UNDERFLOW,
      reaction_rate_engine: {
        rate: {
          mode: 'two_body',
          rate_status: 'computed',
          rate_per_m3_s: 0,
          provenance: { rate_value_status: 'exact_zero' },
        },
      },
    };
    expect(deriveFirstResultConclusion(missing, { reactant: 'deuterium' }, {}).sentences)
      .not.toContain(TWO_BODY_BELOW_DISPLAY);
    expect(deriveFirstResultConclusion(exactZero, { reactant: 'deuterium' }, {}).sentences)
      .not.toContain(TWO_BODY_BELOW_DISPLAY);
  });

  test('omits below-display copy when the two-body rate is finite', () => {
    const finite = {
      ...PD_UNDERFLOW,
      reaction_rate_engine: {
        rate: {
          mode: 'two_body',
          rate_status: 'computed',
          rate_per_m3_s: 1.2e-12,
          provenance: { rate_value_status: 'finite' },
        },
      },
    };
    const conclusion = deriveFirstResultConclusion(finite, { reactant: 'deuterium' }, {});
    expect(conclusion.sentences).not.toContain(TWO_BODY_BELOW_DISPLAY);
  });

  test('omits screening copy when the approximation is licensed', () => {
    const licensed = {
      ...PD_UNDERFLOW,
      collapse_results: {
        mechanism_provenance: {
          screening: { accuracy_licensed: true, approximation_license: 'licensed' },
        },
      },
    };
    const conclusion = deriveFirstResultConclusion(licensed, { reactant: 'deuterium' }, {});
    expect(conclusion.sentences).not.toContain(SCREENING_OUTSIDE_RANGE);
  });

  test('omits paper-benchmark exposure copy when active events were computed', () => {
    const withEvents = {
      ...PD_UNDERFLOW,
      open_questions: {
        ...PD_UNDERFLOW.open_questions,
        when: {
          ...PD_UNDERFLOW.open_questions.when,
          active_expected_events: { status: 'computed', n_events: 1.2 },
        },
      },
    };
    const conclusion = deriveFirstResultConclusion(
      withEvents,
      { reactant: 'deuterium' },
      { volumeM3: '1e-6', dutyFraction: '1', duration: '2' },
    );
    expect(conclusion.sentences).not.toContain(PAPER_BENCHMARK_FIXED_EXPOSURE);
    expect(conclusion.sentences).not.toContain(PAPER_BENCHMARK_SUPPLY_BASIS);
  });

  test('names a missing reactant and withholds the rate', () => {
    const missing = {
      reaction_spec: {
        requested_reactant: '',
        loaded_isotope: null,
        reaction_id: 'unresolved',
        rate_status: 'loaded_isotope_unknown',
      },
      reaction_rate_engine: {
        rate: { mode: 'two_body', rate_status: 'loaded_isotope_unknown', rate_per_m3_s: 0 },
      },
    };
    expect(missingReactantName(missing, { reactant: '' })).toBe('reactant (none selected)');
    const named = deriveFirstResultConclusion(
      { ...missing, reaction_spec: { ...missing.reaction_spec, requested_reactant: 'tritium' } },
      { reactant: 'tritium' },
      {},
    );
    expect(named.kind).toBe('missing_reactant');
    expect(named.showRate).toBe(false);
    expect(named.sentences[0]).toMatch(/Missing reactant: tritium/);
    expect(named.sentences.join(' ')).not.toMatch(/two-body calculation is below/);
  });

  test('keeps Ni-H channel identity when an earlier sentence already fired', () => {
    const niH = {
      reaction_spec: {
        host_material: 'nickel',
        requested_reactant: 'hydrogen',
        loaded_isotope: 'H',
        reaction_id: 'p(p,e+nu)d',
        rate_status: 'unsupported_channel',
      },
      reaction_rate_engine: {
        rate: {
          mode: 'two_body',
          rate_status: 'unsupported_channel',
          rate_per_m3_s: 0,
        },
      },
      collapse_results: {
        mechanism_provenance: {
          screening: {
            accuracy_licensed: false,
            approximation_license: 'approximation_not_licensed',
          },
        },
      },
      open_questions: {
        determination: { status: 'RATE_BUDGET_DOES_NOT_CLOSE' },
        when: { paper_benchmark: { compact_sum: '23+12+5−80' } },
      },
    };
    const conclusion = deriveFirstResultConclusion(niH, { reactant: 'hydrogen' }, {});
    expect(conclusion.sentences[0]).toMatch(/proton–proton channel has no rate model/);
    expect(conclusion.sentences).toContain(SCREENING_OUTSIDE_RANGE);
    expect(conclusion.sentences).not.toContain(PAPER_BENCHMARK_FIXED_EXPOSURE);
    expect(conclusion.sentences).not.toContain(PAPER_BENCHMARK_SUPPLY_BASIS);
    expect(conclusion.showRate).toBe(false);
    expect(channelNotComputedSentence(niH, { reactant: 'hydrogen' })).toMatch(
      /Event count and heat comparison are unavailable/,
    );
  });
});
