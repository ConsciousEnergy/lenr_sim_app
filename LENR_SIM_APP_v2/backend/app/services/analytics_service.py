"""
Analytics Service for LENR Simulation App

Business logic for computing statistics, managing experiments,
and generating analytics data for the dashboard.

v0.2.3-beta: Initial implementation with full CRUD and aggregation support.
"""

import logging
import uuid
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any, Tuple
from collections import defaultdict

from sqlalchemy import select, func, desc, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database_models import (
    Experiment, 
    ExperimentTimeline, 
    AnalyticsSnapshot,
    ExperimentType,
    ExperimentStatus,
    MaterialType,
)
from app.services.simulation_persistence import (
    SHARED_SOURCES,
)
from app.services.experiment_association import (
    PYTHON_SORT_FIELDS,
    classify_source_class,
    enrich_experiment_dict,
    sort_enriched_rows,
    source_class_clause,
)
from app.services.scientific_outcomes import (
    OUTCOME_FAILED,
    OUTCOME_INAPPLICABLE,
    OUTCOME_NULL,
    OUTCOME_POSITIVE,
    OUTCOME_UNAVAILABLE,
    classify_experiment,
    tally_claim_tiers_from_experiment,
)
from app.services.open_question_stress import tally_open_question_counts

logger = logging.getLogger(__name__)


def _visibility_clause(session_id: Optional[str], include_baseline: bool = True):
    """Filter experiments visible on the dashboard.

    Auto-persisted and campaign rows are shared model outputs (not user-session
    private and not literature baselines). They remain visible when published
    baselines are hidden so a researcher can still see campaign N.
    """
    if not session_id:
        return None
    shared = Experiment.source.in_(list(SHARED_SOURCES))
    if not include_baseline:
        return or_(
            Experiment.session_id == session_id,
            shared,
        )
    return or_(
        Experiment.session_id == session_id,
        Experiment.is_baseline == True,  # noqa: E712
        shared,
    )


def _source_class_counts(experiments) -> Dict[str, int]:
    counts: Dict[str, int] = defaultdict(int)
    for experiment in experiments:
        counts[
            classify_source_class(
                is_baseline=bool(experiment.is_baseline),
                source=experiment.source,
            )
        ] += 1
    return dict(counts)


def _empty_stats() -> Dict[str, Any]:
    return {
        "totalSimulations": 0,
        "successRate": 0.0,
        "completionRate": 0.0,
        "scientificPositiveRate": 0.0,
        "avgEnhancement": 0.0,
        "totalEnergy": 0.0,
        "maxEnhancement": 0.0,
        "measuredExcessHeatCount": 0,
        "avgMeasuredExcessHeatWatts": None,
        "completedCount": 0,
        "failedCount": 0,
        "outcomeCounts": {
            OUTCOME_POSITIVE: 0,
            OUTCOME_NULL: 0,
            OUTCOME_INAPPLICABLE: 0,
            OUTCOME_FAILED: 0,
            OUTCOME_UNAVAILABLE: 0,
        },
        "claimTierCounts": {},
        "openQuestionCounts": {},
        "openQuestionCountsCampaign": {},
        "sourceClassCounts": {},
    }


class AnalyticsService:
    """
    Service for analytics operations on experiment data.
    
    Provides methods for:
    - Dashboard statistics computation
    - Experiment CRUD operations
    - Timeline data for charts
    - Type and material distributions
    - Data export
    """
    
    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.session = session
    
    # ==================
    # Statistics Methods
    # ==================
    
    async def get_statistics(
        self,
        session_id: Optional[str] = None,
        include_baseline: bool = True,
    ) -> Dict[str, Any]:
        """
        Compute aggregate statistics for the dashboard.
        
        Args:
            session_id: If provided, filter to user's experiments
            include_baseline: Whether to include baseline data in stats
            
        Returns:
            Dictionary with totalSimulations, successRate, avgEnhancement, totalEnergy
        """
        # Build base query
        query = select(Experiment)
        
        filters = []
        visibility = _visibility_clause(session_id, include_baseline)
        if visibility is not None:
            filters.append(visibility)
        
        if filters:
            query = query.where(and_(*filters))
        
        result = await self.session.execute(query)
        experiments = result.scalars().all()
        
        if not experiments:
            return _empty_stats()
        
        total = len(experiments)
        completed = sum(1 for e in experiments if e.status == ExperimentStatus.COMPLETED.value)
        failed = sum(1 for e in experiments if e.status == ExperimentStatus.FAILED.value)
        
        enhancement_values = [
            e.enhancement_factor for e in experiments 
            if e.enhancement_factor is not None
        ]
        energy_values = [
            e.energy_output_kev for e in experiments 
            if e.energy_output_kev is not None
        ]
        
        avg_enhancement = sum(enhancement_values) / len(enhancement_values) if enhancement_values else 0.0
        max_enhancement = max(enhancement_values) if enhancement_values else 0.0
        total_energy = sum(energy_values) if energy_values else 0.0

        # R2-03: measured heat aggregates exclude typed not_measured / synthetic nulls.
        from app.data.observation_typing import measured_excess_heat_values

        measured_heat_bags = []
        for e in experiments:
            results = e.results_json or {}
            bag = {
                "excess_heat_watts": e.excess_heat_watts,
                "results": results,
                "parameters": e.parameters_json or {},
            }
            # Only stamp optional honesty keys when present (None must not coerce to False).
            if results.get("record_kind") is not None:
                bag["record_kind"] = results.get("record_kind")
            if "usable_for_empirical_likelihood" in results:
                bag["usable_for_empirical_likelihood"] = results[
                    "usable_for_empirical_likelihood"
                ]
            if results.get("observation") is not None:
                bag["observation"] = results.get("observation")
            if results.get("model_expectation") is not None:
                bag["model_expectation"] = results.get("model_expectation")
            measured_heat_bags.append(bag)
        measured_heat_values = measured_excess_heat_values(measured_heat_bags)
        avg_measured_heat = (
            sum(measured_heat_values) / len(measured_heat_values)
            if measured_heat_values
            else None
        )

        completion_rate = (completed / total * 100) if total > 0 else 0.0

        outcome_counts = {
            OUTCOME_POSITIVE: 0,
            OUTCOME_NULL: 0,
            OUTCOME_INAPPLICABLE: 0,
            OUTCOME_FAILED: 0,
            OUTCOME_UNAVAILABLE: 0,
        }
        claim_tier_counts: Dict[str, int] = {}
        for experiment in experiments:
            outcome = classify_experiment(experiment)
            outcome_counts[outcome] = outcome_counts.get(outcome, 0) + 1
            for tier, count in tally_claim_tiers_from_experiment(experiment).items():
                claim_tier_counts[tier] = claim_tier_counts.get(tier, 0) + count
        open_question_counts = tally_open_question_counts(experiments)
        campaign_rows = [
            experiment
            for experiment in experiments
            if classify_source_class(
                is_baseline=bool(experiment.is_baseline),
                source=experiment.source,
            )
            == "Campaign"
        ]
        open_question_counts_campaign = tally_open_question_counts(campaign_rows)
        source_class_counts = _source_class_counts(experiments)

        scientific_positive_rate = (
            (outcome_counts[OUTCOME_POSITIVE] / total * 100) if total > 0 else 0.0
        )
        
        return {
            "totalSimulations": total,
            # successRate is a historical alias for completion — not LENR validation.
            "successRate": round(completion_rate, 1),
            "completionRate": round(completion_rate, 1),
            "scientificPositiveRate": round(scientific_positive_rate, 1),
            "avgEnhancement": round(avg_enhancement, 2),
            "totalEnergy": round(total_energy, 2),
            "maxEnhancement": round(max_enhancement, 2),
            "measuredExcessHeatCount": len(measured_heat_values),
            "avgMeasuredExcessHeatWatts": (
                round(avg_measured_heat, 6) if avg_measured_heat is not None else None
            ),
            "completedCount": completed,
            "failedCount": failed,
            "outcomeCounts": outcome_counts,
            "claimTierCounts": claim_tier_counts,
            "openQuestionCounts": open_question_counts,
            "openQuestionCountsCampaign": open_question_counts_campaign,
            "sourceClassCounts": source_class_counts,
        }
    
    async def get_type_distribution(
        self,
        session_id: Optional[str] = None,
        include_baseline: bool = True,
    ) -> List[Dict[str, Any]]:
        """
        Get distribution of experiment types for pie chart.
        
        Returns:
            List of {name, value, percentage} for each type
        """
        query = select(
            Experiment.experiment_type,
            func.count(Experiment.id).label('count')
        ).group_by(Experiment.experiment_type)

        visibility = _visibility_clause(session_id, include_baseline)
        if visibility is not None:
            query = query.where(visibility)
        
        result = await self.session.execute(query)
        rows = result.all()
        
        total = sum(row.count for row in rows)
        
        # Map experiment types to display names
        type_names = {
            'quantum_tunneling': 'Quantum Tunneling',
            'fusion': 'Fusion',
            'lenr': 'LENR',
            'bubble_fusion': 'Bubble Fusion',
            'unified_theory': 'Unified Theory',
            'custom': 'Custom',
        }
        
        distribution = []
        for row in rows:
            display_name = type_names.get(row.experiment_type, row.experiment_type.title())
            percentage = (row.count / total * 100) if total > 0 else 0
            distribution.append({
                "name": display_name,
                "value": row.count,
                "percentage": round(percentage, 1),
            })
        
        return sorted(distribution, key=lambda x: x['value'], reverse=True)
    
    async def get_material_distribution(
        self,
        session_id: Optional[str] = None,
        include_baseline: bool = True,
    ) -> List[Dict[str, Any]]:
        """Get distribution of materials used."""
        query = select(
            Experiment.material,
            func.count(Experiment.id).label('count')
        ).group_by(Experiment.material)
        
        visibility = _visibility_clause(session_id, include_baseline)
        if visibility is not None:
            query = query.where(visibility)
        
        result = await self.session.execute(query)
        rows = result.all()
        
        total = sum(row.count for row in rows)
        
        return [
            {
                "name": row.material.title(),
                "value": row.count,
                "percentage": round((row.count / total * 100) if total > 0 else 0, 1),
            }
            for row in sorted(rows, key=lambda x: x.count, reverse=True)
        ]
    
    # ==================
    # Timeline Methods
    # ==================
    
    async def get_timeline_data(
        self,
        session_id: Optional[str] = None,
        limit: int = 30,
        include_baseline: bool = True,
    ) -> List[Dict[str, Any]]:
        """
        Get time-series data for enhancement factor over time chart.
        
        Returns experiments sorted by date with enhancement and energy values.
        """
        query = select(Experiment).order_by(desc(Experiment.created_at)).limit(limit)
        visibility = _visibility_clause(session_id, include_baseline)
        if visibility is not None:
            query = query.where(visibility)
        
        result = await self.session.execute(query)
        experiments = result.scalars().all()
        
        # Reverse to show oldest first for time series
        experiments = list(reversed(experiments))
        
        return [
            {
                "date": e.created_at.strftime("%Y-%m-%d") if e.created_at else "Unknown",
                "name": e.name,
                "enhancementFactor": e.enhancement_factor or 0,
                "energyOutput": e.energy_output_kev or 0,
                "type": e.experiment_type,
                "status": e.status,
                "is_baseline": bool(e.is_baseline),
                "source": e.source,
                "sourceClass": classify_source_class(
                    is_baseline=bool(e.is_baseline),
                    source=e.source,
                ),
            }
            for e in experiments
        ]

    async def get_source_distribution(
        self,
        session_id: Optional[str] = None,
        include_baseline: bool = True,
    ) -> List[Dict[str, Any]]:
        """Pie of Baseline / Campaign / Auto / User from SQL source flags."""
        query = select(Experiment)
        visibility = _visibility_clause(session_id, include_baseline)
        if visibility is not None:
            query = query.where(visibility)

        result = await self.session.execute(query)
        experiments = result.scalars().all()
        counts: Dict[str, int] = defaultdict(int)
        for experiment in experiments:
            counts[
                classify_source_class(
                    is_baseline=bool(experiment.is_baseline),
                    source=experiment.source,
                )
            ] += 1
        total = sum(counts.values())
        return sorted(
            [
                {
                    "name": name,
                    "value": value,
                    "percentage": round((value / total * 100) if total else 0.0, 1),
                }
                for name, value in counts.items()
            ],
            key=lambda row: row["value"],
            reverse=True,
        )
    
    async def get_temperature_distribution(
        self,
        session_id: Optional[str] = None,
        bins: int = 10,
        include_baseline: bool = True,
    ) -> List[Dict[str, Any]]:
        """
        Get temperature distribution for bar chart.
        
        Bins temperatures into ranges.
        """
        query = select(Experiment.temperature_k)
        visibility = _visibility_clause(session_id, include_baseline)
        if visibility is not None:
            query = query.where(visibility)
        
        result = await self.session.execute(query)
        temperatures = [row[0] for row in result.all() if row[0] is not None]
        
        if not temperatures:
            return []
        
        min_temp = min(temperatures)
        max_temp = max(temperatures)
        bin_width = (max_temp - min_temp) / bins if max_temp > min_temp else 100
        
        distribution = defaultdict(int)
        for temp in temperatures:
            bin_index = int((temp - min_temp) / bin_width) if bin_width > 0 else 0
            bin_index = min(bin_index, bins - 1)  # Cap at last bin
            bin_start = min_temp + bin_index * bin_width
            distribution[f"{int(bin_start)}-{int(bin_start + bin_width)}K"] += 1
        
        return [
            {"range": k, "count": v}
            for k, v in sorted(distribution.items(), key=lambda x: int(x[0].split('-')[0]))
        ]
    
    # ==================
    # CRUD Operations
    # ==================
    
    async def get_experiments(
        self,
        session_id: Optional[str] = None,
        include_baseline: bool = True,
        experiment_type: Optional[str] = None,
        status: Optional[str] = None,
        material: Optional[str] = None,
        source_class: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Get paginated list of experiments with filtering.
        
        Returns:
            Tuple of (experiments list, total count)
        """
        # Build filters
        filters = []
        visibility = _visibility_clause(session_id, include_baseline)
        if visibility is not None:
            filters.append(visibility)
        
        if experiment_type:
            filters.append(Experiment.experiment_type == experiment_type)
        if status:
            filters.append(Experiment.status == status)
        if material:
            filters.append(Experiment.material == material)
        class_clause = source_class_clause(source_class)
        if class_clause is not None:
            filters.append(class_clause)
        
        # Count query
        count_query = select(func.count(Experiment.id))
        if filters:
            count_query = count_query.where(and_(*filters))
        
        count_result = await self.session.execute(count_query)
        total = count_result.scalar() or 0
        
        query = select(Experiment)
        if filters:
            query = query.where(and_(*filters))

        use_python_sort = (sort_by or "") in PYTHON_SORT_FIELDS
        if not use_python_sort:
            sort_column = getattr(Experiment, sort_by, Experiment.created_at)
            if sort_order == "desc":
                query = query.order_by(desc(sort_column))
            else:
                query = query.order_by(sort_column)
            query = query.offset(offset).limit(limit)
            result = await self.session.execute(query)
            experiments = result.scalars().all()
            return [enrich_experiment_dict(e.to_dict()) for e in experiments], total

        result = await self.session.execute(query)
        rows = [enrich_experiment_dict(e.to_dict()) for e in result.scalars().all()]
        rows = sort_enriched_rows(rows, sort_by=sort_by, sort_order=sort_order)
        return rows[offset:offset + limit], total
    
    async def get_experiment(self, experiment_id: str) -> Optional[Dict[str, Any]]:
        """Get a single experiment by ID."""
        query = select(Experiment).where(Experiment.id == experiment_id)
        result = await self.session.execute(query)
        experiment = result.scalar_one_or_none()
        
        if experiment:
            return enrich_experiment_dict(experiment.to_dict())
        return None
    
    async def create_experiment(
        self,
        name: str,
        experiment_type: str,
        session_id: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Create a new experiment record.
        
        Args:
            name: Experiment name
            experiment_type: Type of experiment
            session_id: User session ID
            **kwargs: Additional experiment fields
            
        Returns:
            Created experiment as dictionary
        """
        from app.services.scientific_outcomes import (
            classify_scientific_outcome,
            tally_claim_tiers,
        )

        status = kwargs.get('status', ExperimentStatus.COMPLETED.value)
        results = dict(kwargs.get('results') or {})
        if not results.get("pipeline_scores"):
            from app.services.simulation_persistence import _scores_from_pipeline

            attached = results.get("theory_result") or results
            derived = _scores_from_pipeline(attached)
            if derived:
                results["pipeline_scores"] = derived
        if results.get("pipeline_scores"):
            records = [
                record
                for record in results["pipeline_scores"].values()
                if isinstance(record, dict)
            ]
            needs_final = any(
                record.get("final_score") is None
                and (
                    "score" in record
                    or "enhancement" in record
                    or "confidence" in record
                )
                for record in records
            )
            if needs_final:
                from app.services.simulation_persistence import _enrich_with_final_scores

                results["pipeline_scores"] = _enrich_with_final_scores(
                    results["pipeline_scores"],
                    {
                        "temperature": kwargs.get("temperature_k"),
                        "loading_ratio": kwargs.get("loading_ratio"),
                    },
                )
        results.setdefault(
            "scientific_outcome",
            classify_scientific_outcome(
                status=status,
                excess_heat_watts=kwargs.get('excess_heat_watts'),
                pipeline_scores=results.get("pipeline_scores"),
                results=results,
            ),
        )
        results.setdefault(
            "claim_tier_histogram",
            tally_claim_tiers(results.get("pipeline_scores")),
        )
        results.setdefault("is_model_output", True)

        from app.services.literature_moe_persistence import (
            literature_moe_columns_from_record,
            merge_bayesian_into_results,
        )

        # Prefer parameters for MoE when top-level kwargs are absent; do not
        # inject explicit None (that used to block parameter fallbacks).
        moe_record: Dict[str, Any] = {
            "excess_heat_watts": kwargs.get("excess_heat_watts"),
            "parameters": kwargs.get("parameters") or {},
            "results": results,
        }
        for key in (
            "literature_id",
            "claim_tag",
            "citation_key",
            "doi",
            "open_question_ids",
            "moe_provenance",
            "moe_citation_keys",
            "moe_notes",
            "moe_sigma_q_pairing_verified",
            "literature_peak_excess_power_W",
            "measured_excess_power_W",
            "excess_heat_watts_reported",
        ):
            if key in kwargs and kwargs[key] is not None:
                moe_record[key] = kwargs[key]
        for key, alt in (
            ("sigma_Q_W", "sigma_q_w"),
            ("sigma_Q_statistical_W", None),
            ("sigma_Q_systematic_W", None),
            ("sigma_Q_instrument_floor_W", None),
            ("sigma_Q_relative_fraction", None),
        ):
            value = kwargs.get(key)
            if value is None and alt:
                value = kwargs.get(alt)
            if value is not None:
                moe_record[key] = value
        moe_columns = literature_moe_columns_from_record(moe_record)
        # User / sim creates never claim discovery of LENR via this path.
        if not kwargs.get("is_baseline"):
            from app.physics_engine.discovery_grade_gap import (
                attach_discovery_grade_envelopes,
            )

            moe_columns = dict(moe_columns)
            moe_columns["discovery_grade_eligible"] = False
            summary = dict(moe_columns.get("bayesian_summary") or {})
            summary["discovery_grade_eligible"] = False
            summary["lenr_proved"] = False
            # Rebuild gap/closure so a prior "met" envelope cannot persist.
            summary = attach_discovery_grade_envelopes(summary)
            moe_columns["bayesian_summary"] = summary
            moe_columns["discovery_grade_gap"] = summary.get(
                "discovery_grade_gap"
            )
            moe_columns["honest_closure"] = summary.get("honest_closure")
        results = merge_bayesian_into_results(results, moe_columns)
        results["lenr_proved"] = False

        experiment = Experiment(
            id=str(uuid.uuid4()),
            name=name,
            experiment_type=experiment_type,
            session_id=session_id,
            status=status,
            is_baseline=kwargs.get('is_baseline', False),
            source=kwargs.get('source', 'User Simulation'),
            material=kwargs.get('material', MaterialType.PALLADIUM.value),
            temperature_k=kwargs.get('temperature_k', 300.0),
            pressure_bar=kwargs.get('pressure_bar', 1.0),
            loading_ratio=kwargs.get('loading_ratio'),
            defect_density=kwargs.get('defect_density'),
            driving_frequency_khz=kwargs.get('driving_frequency_khz'),
            parameters_json=kwargs.get('parameters', {}),
            enhancement_factor=kwargs.get('enhancement_factor'),
            fusion_rate=kwargs.get('fusion_rate'),
            energy_output_kev=kwargs.get('energy_output_kev'),
            excess_heat_watts=kwargs.get('excess_heat_watts'),
            duration_seconds=kwargs.get('duration_seconds'),
            results_json=results,
            literature_id=moe_columns.get("literature_id"),
            claim_tag=moe_columns.get("claim_tag"),
            citation_key=moe_columns.get("citation_key"),
            doi=moe_columns.get("doi"),
            open_question_ids=moe_columns.get("open_question_ids"),
            sigma_q_w=moe_columns.get("sigma_q_w"),
            sigma_q_statistical_w=moe_columns.get("sigma_q_statistical_w"),
            sigma_q_systematic_w=moe_columns.get("sigma_q_systematic_w"),
            sigma_q_instrument_floor_w=moe_columns.get(
                "sigma_q_instrument_floor_w"
            ),
            sigma_q_relative_fraction=moe_columns.get(
                "sigma_q_relative_fraction"
            ),
            moe_provenance=moe_columns.get("moe_provenance"),
            moe_citation_keys=moe_columns.get("moe_citation_keys"),
            moe_notes=moe_columns.get("moe_notes"),
            moe_sigma_q_pairing_verified=moe_columns.get(
                "moe_sigma_q_pairing_verified"
            ),
            s_heat=moe_columns.get("s_heat"),
            discovery_grade_eligible=bool(
                moe_columns.get("discovery_grade_eligible")
            ),
            bayesian_summary=moe_columns.get("bayesian_summary"),
        )
        
        self.session.add(experiment)
        await self.session.commit()
        await self.session.refresh(experiment)
        
        logger.info(f"Created experiment: {experiment.id} - {experiment.name}")
        
        return enrich_experiment_dict(experiment.to_dict())
    
    async def update_experiment(
        self,
        experiment_id: str,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        """Update an existing experiment."""
        query = select(Experiment).where(Experiment.id == experiment_id)
        result = await self.session.execute(query)
        experiment = result.scalar_one_or_none()
        
        if not experiment:
            return None
        
        # Update fields
        for key, value in kwargs.items():
            if hasattr(experiment, key) and value is not None:
                setattr(experiment, key, value)
        
        experiment.updated_at = datetime.utcnow()
        
        await self.session.commit()
        await self.session.refresh(experiment)
        
        return experiment.to_dict()
    
    async def delete_experiment(self, experiment_id: str) -> bool:
        """Delete an experiment (and associated timeline data via cascade)."""
        query = select(Experiment).where(Experiment.id == experiment_id)
        result = await self.session.execute(query)
        experiment = result.scalar_one_or_none()
        
        if not experiment:
            return False
        
        await self.session.delete(experiment)
        await self.session.commit()
        
        logger.info(f"Deleted experiment: {experiment_id}")
        
        return True
    
    # ==================
    # Timeline CRUD
    # ==================
    
    async def add_timeline_points(
        self,
        experiment_id: str,
        points: List[Dict[str, Any]]
    ) -> int:
        """
        Add timeline data points to an experiment.
        
        Args:
            experiment_id: ID of the experiment
            points: List of {timestamp_ms, enhancement_factor, temperature_k, energy_output, ...}
            
        Returns:
            Number of points added
        """
        timeline_points = [
            ExperimentTimeline(
                id=str(uuid.uuid4()),
                experiment_id=experiment_id,
                timestamp_ms=point.get('timestamp_ms', 0),
                enhancement_factor=point.get('enhancement_factor'),
                temperature_k=point.get('temperature_k'),
                pressure_bar=point.get('pressure_bar'),
                energy_output=point.get('energy_output'),
                data_json=point.get('data', {}),
            )
            for point in points
        ]
        
        self.session.add_all(timeline_points)
        await self.session.commit()
        
        return len(timeline_points)
    
    async def get_experiment_timeline(
        self,
        experiment_id: str
    ) -> List[Dict[str, Any]]:
        """Get timeline data for a specific experiment."""
        query = (
            select(ExperimentTimeline)
            .where(ExperimentTimeline.experiment_id == experiment_id)
            .order_by(ExperimentTimeline.timestamp_ms)
        )
        
        result = await self.session.execute(query)
        points = result.scalars().all()
        
        return [p.to_dict() for p in points]
    
    # ==================
    # Export Methods
    # ==================
    
    async def export_experiments_csv(
        self,
        session_id: Optional[str] = None,
        include_baseline: bool = True,
    ) -> str:
        """
        Export experiments to CSV format.
        
        Returns:
            CSV string with headers and data
        """
        experiments, _ = await self.get_experiments(
            session_id=session_id,
            include_baseline=include_baseline,
            limit=10000,  # Large limit for export
        )
        
        if not experiments:
            return "No data to export"
        
        # Define CSV columns (R2-03: excess_heat + observation status for typed nulls)
        columns = [
            'id', 'name', 'type', 'status', 'material',
            'temperature_k', 'pressure_bar', 'loading_ratio',
            'enhancement_factor', 'energy_output_kev', 'excess_heat_watts',
            'observation_status', 'usable_for_empirical_likelihood',
            'duration_seconds',
            'fusion_rate', 'fusion_rate_status', 'fusion_rate_unit',
            'fusion_rate_model_id', 'execution_id',
            'source', 'is_baseline', 'created_at'
        ]
        
        def _csv_cell(value: Any) -> str:
            return "" if value is None else str(value)

        # Build CSV
        lines = [','.join(columns)]
        
        for exp in experiments:
            results = exp.get('results') or {}
            observation = results.get('observation') or exp.get('observation') or {}
            heat = exp.get('excess_heat_watts')
            heat_cell = _csv_cell(heat)
            obs_status = observation.get('status') or ''
            usable = results.get('usable_for_empirical_likelihood')
            if usable is None:
                usable = exp.get('usable_for_empirical_likelihood')
            usable_cell = '' if usable is None else str(bool(usable)).lower()
            typed_rate = (
                ((results.get("quantity_results") or {}).get("quantities") or {}).get(
                    "reaction_rate"
                )
                or {}
            )
            fusion_value = typed_rate.get("value") if typed_rate else exp.get("fusion_rate")
            fusion_cell = _csv_cell(fusion_value)
            quantity_block = results.get("quantity_results") or {}
            row = [
                str(exp.get('id', '')),
                f'"{exp.get("name", "")}"',
                exp.get('type', ''),
                exp.get('status', ''),
                exp.get('material', ''),
                _csv_cell(exp.get('temperature_k')),
                _csv_cell(exp.get('pressure_bar')),
                _csv_cell(exp.get('loading_ratio')),
                _csv_cell(exp.get('enhancement_factor')),
                _csv_cell(exp.get('energy_output_kev')),
                heat_cell,
                str(obs_status),
                usable_cell,
                _csv_cell(exp.get('duration_seconds')),
                fusion_cell,
                str(typed_rate.get("status") or results.get("fusion_rate_status") or ""),
                str(typed_rate.get("unit") or results.get("fusion_rate_unit") or ""),
                str(typed_rate.get("model_id") or results.get("fusion_rate_model_id") or ""),
                str(
                    quantity_block.get("execution_id")
                    or results.get("execution_id")
                    or ""
                ),
                f'"{exp.get("source", "")}"',
                str(exp.get('is_baseline', False)),
                exp.get('created_at', ''),
            ]
            lines.append(','.join(row))
        
        return '\n'.join(lines)
    
    async def export_experiments_json(
        self,
        session_id: Optional[str] = None,
        include_baseline: bool = True,
    ) -> List[Dict[str, Any]]:
        """Export experiments to JSON format."""
        experiments, _ = await self.get_experiments(
            session_id=session_id,
            include_baseline=include_baseline,
            limit=10000,
        )
        
        return experiments
    
    # ==================
    # Comparison Methods
    # ==================
    
    async def compare_experiments(
        self,
        experiment_ids: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Get multiple experiments for side-by-side comparison.
        
        Args:
            experiment_ids: List of experiment IDs to compare
            
        Returns:
            List of experiment dictionaries
        """
        query = select(Experiment).where(Experiment.id.in_(experiment_ids))
        result = await self.session.execute(query)
        experiments = result.scalars().all()
        
        return [enrich_experiment_dict(e.to_dict()) for e in experiments]


# Factory function for dependency injection
def get_analytics_service(session: AsyncSession) -> AnalyticsService:
    """Create an AnalyticsService instance with the given session."""
    return AnalyticsService(session)
