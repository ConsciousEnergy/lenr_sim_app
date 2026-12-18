/**
 * Shared physical-clock selection across scene, inspector, charts, and export.
 */
import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from 'react';
import PropTypes from 'prop-types';
import {
  PHYSICAL_CLOCK_ANCHORS,
  resolvePhysicalClock,
} from '../utils/physicalClockSelector';

const PhysicalClockContext = createContext(null);

export function PhysicalClockProvider({
  simulationData,
  parameters,
  registerSelectionRef,
  children,
}) {
  const [selection, setSelection] = useState({
    anchor: PHYSICAL_CLOCK_ANCHORS.fitted_minimum,
    sampleIndex: 0,
  });

  useEffect(() => {
    setSelection({
      anchor: PHYSICAL_CLOCK_ANCHORS.fitted_minimum,
      sampleIndex: 0,
    });
  }, [simulationData]);

  useEffect(() => {
    if (registerSelectionRef) {
      registerSelectionRef.current = selection;
    }
  }, [selection, registerSelectionRef]);

  const resolved = useMemo(
    () => resolvePhysicalClock({ simulationData, parameters, selection }),
    [simulationData, parameters, selection],
  );

  const selectFittedMinimum = useCallback(() => {
    setSelection({ anchor: PHYSICAL_CLOCK_ANCHORS.fitted_minimum, sampleIndex: 0 });
  }, []);

  const selectSummaryMinimum = useCallback(() => {
    setSelection({ anchor: PHYSICAL_CLOCK_ANCHORS.summary_minimum, sampleIndex: 0 });
  }, []);

  const selectSampleIndex = useCallback((sampleIndex) => {
    setSelection({
      anchor: PHYSICAL_CLOCK_ANCHORS.sample_index,
      sampleIndex: Math.max(0, Number(sampleIndex) || 0),
    });
  }, []);

  const value = useMemo(() => ({
    selection,
    resolved,
    selectFittedMinimum,
    selectSummaryMinimum,
    selectSampleIndex,
    setSelection,
  }), [
    selection,
    resolved,
    selectFittedMinimum,
    selectSummaryMinimum,
    selectSampleIndex,
  ]);

  return (
    <PhysicalClockContext.Provider value={value}>
      {children}
    </PhysicalClockContext.Provider>
  );
}

PhysicalClockProvider.propTypes = {
  simulationData: PropTypes.object,
  parameters: PropTypes.object,
  registerSelectionRef: PropTypes.shape({ current: PropTypes.object }),
  children: PropTypes.node.isRequired,
};

export function usePhysicalClock() {
  const context = useContext(PhysicalClockContext);
  if (!context) {
    throw new Error('usePhysicalClock must be used within PhysicalClockProvider');
  }
  return context;
}

export function usePhysicalClockOptional() {
  return useContext(PhysicalClockContext);
}