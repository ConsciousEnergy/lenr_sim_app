/**
 * Live corpus MoE coverage with SPA freeze fallback.
 * Honesty locks stay false. Never invents σ_Q.
 */
import { useEffect, useState } from 'react';
import { CORPUS_MOE_COVERAGE } from '../config/unifiedTheoryScienceEvidence';
import { fetchLiteratureCorpusMoeCoverage } from '../components/analytics/fetchLiteratureCorpusMoeCoverage';

export function freezeCorpusCoverage() {
  return CORPUS_MOE_COVERAGE;
}

export default function useLiteratureCorpusMoeCoverage() {
  const [coverage, setCoverage] = useState(freezeCorpusCoverage);
  const [source, setSource] = useState('spa_freeze');

  useEffect(() => {
    const controller = new AbortController();
    let cancelled = false;
    fetchLiteratureCorpusMoeCoverage({ signal: controller.signal }).then((live) => {
      if (cancelled || !live) return;
      setCoverage({
        ...freezeCorpusCoverage(),
        ...live,
        locked_s_heat: freezeCorpusCoverage().locked_s_heat,
        closes_eq_open: false,
        lenr_proved: false,
      });
      setSource('live_api');
    });
    return () => {
      cancelled = true;
      controller.abort();
    };
  }, []);

  return { coverage, source };
}
