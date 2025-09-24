"""Multi-state data source for cross-state comparisons."""

import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import structlog

from ..domain.value_objects import StateCode
from .indiana_data_source import IndianaDataSource
from .ohio_data_source import OhioDataSource
from .california_data_source import CaliforniaDataSource

logger = structlog.get_logger(__name__)


class MultiStateDataSource:
    """Data source for multi-state utility rate comparisons."""

    def __init__(self):
        """Initialize multi-state data source."""
        self.supported_states = [StateCode.IN, StateCode.OH, StateCode.CA]
        self.data_sources = {
            StateCode.IN: IndianaDataSource(),
            StateCode.OH: OhioDataSource(),
            StateCode.CA: CaliforniaDataSource()
        }

    async def fetch_cross_state_comparison(self, states: List[StateCode], data_type: str) -> Dict[str, Any]:
        """Fetch data for cross-state comparison."""
        try:
            results = {}

            for state in states:
                if state in self.data_sources:
                    data_source = self.data_sources[state]

                    if data_type == "rate_cases":
                        results[state.value] = await data_source.fetch_rate_cases()
                    elif data_type == "benchmarks":
                        results[state.value] = await data_source.fetch_benchmark_data()
                    elif data_type == "customer_impact":
                        results[state.value] = await data_source.fetch_customer_impact_data()
                    elif data_type == "comprehensive":
                        results[state.value] = await data_source.get_comprehensive_data()
                    else:
                        results[state.value] = {"error": f"Unsupported data type: {data_type}"}

            return {
                "comparison_type": data_type,
                "states_compared": [s.value for s in states],
                "data_retrieved_at": datetime.utcnow().isoformat(),
                "results": results
            }

        except Exception as e:
            logger.error("Failed to fetch cross-state comparison data", error=str(e), states=states)
            return {
                "error": str(e),
                "states_compared": [s.value for s in states],
                "data_retrieved_at": datetime.utcnow().isoformat()
            }

    async def fetch_regional_benchmarks(self) -> Dict[str, Any]:
        """Fetch regional benchmarking data."""
        try:
            # Mock regional benchmark data
            return {
                "midwest_average": {
                    "residential_cents_per_kwh": 12.8,
                    "commercial_cents_per_kwh": 11.2,
                    "industrial_cents_per_kwh": 8.1
                },
                "west_coast_average": {
                    "residential_cents_per_kwh": 18.5,
                    "commercial_cents_per_kwh": 14.2,
                    "industrial_cents_per_kwh": 11.8
                },
                "national_average": {
                    "residential_cents_per_kwh": 13.8,
                    "commercial_cents_per_kwh": 12.2,
                    "industrial_cents_per_kwh": 7.9
                },
                "best_practices": {
                    "lowest_residential_rate": {"state": "OH", "rate": 12.1},
                    "highest_clean_energy": {"state": "CA", "percentage": 0.37},
                    "best_customer_choice": {"state": "OH", "shopping_rate": 0.62}
                }
            }

        except Exception as e:
            logger.error("Failed to fetch regional benchmarks", error=str(e))
            return {}

    async def fetch_policy_comparison(self) -> Dict[str, Any]:
        """Fetch policy comparison across states."""
        try:
            # Mock policy comparison data
            return {
                "renewable_energy_standards": {
                    "IN": {"target": 0.10, "year": 2025, "current": 0.08},
                    "OH": {"target": 0.085, "year": 2026, "current": 0.04},
                    "CA": {"target": 0.60, "year": 2030, "current": 0.37}
                },
                "energy_efficiency_targets": {
                    "IN": {"reduction": 0.15, "year": 2025},
                    "OH": {"reduction": 0.22, "year": 2025},
                    "CA": {"reduction": 0.40, "year": 2030}
                },
                "customer_choice_policies": {
                    "IN": {"shopping_available": False, "aggregation": "limited"},
                    "OH": {"shopping_available": True, "aggregation": "municipal"},
                    "CA": {"shopping_available": True, "aggregation": "community_choice"}
                },
                "grid_modernization_investment": {
                    "IN": {"total_millions": 1200, "per_customer": 450},
                    "OH": {"total_millions": 8500, "per_customer": 2020},
                    "CA": {"total_millions": 28000, "per_customer": 1867}
                }
            }

        except Exception as e:
            logger.error("Failed to fetch policy comparison", error=str(e))
            return {}

    async def fetch_comparative_analysis_data(self) -> Dict[str, Any]:
        """Fetch comprehensive data for comparative analysis."""
        try:
            # Get data from all states concurrently
            tasks = []
            for state in self.supported_states:
                data_source = self.data_sources[state]
                tasks.append(data_source.get_comprehensive_data())

            state_results = await asyncio.gather(*tasks, return_exceptions=True)

            results = {}
            for i, state in enumerate(self.supported_states):
                if isinstance(state_results[i], Exception):
                    results[state.value] = {"error": str(state_results[i])}
                else:
                    results[state.value] = state_results[i]

            return {
                "analysis_type": "comprehensive_comparison",
                "states_included": [s.value for s in self.supported_states],
                "data_retrieved_at": datetime.utcnow().isoformat(),
                "regional_benchmarks": await self.fetch_regional_benchmarks(),
                "policy_comparison": await self.fetch_policy_comparison(),
                "state_data": results
            }

        except Exception as e:
            logger.error("Failed to fetch comparative analysis data", error=str(e))
            return {
                "error": str(e),
                "states_included": [s.value for s in self.supported_states],
                "data_retrieved_at": datetime.utcnow().isoformat()
            }

    async def get_state_ranking(self, metric: str) -> Dict[str, Any]:
        """Get state rankings for a specific metric."""
        try:
            # Mock ranking data
            rankings = {
                "customer_rates": {
                    "lowest_residential": {"state": "OH", "rate": 12.1},
                    "highest_residential": {"state": "CA", "rate": 23.5},
                    "best_value": {"state": "OH", "score": 8.5}
                },
                "clean_energy": {
                    "highest_rps": {"state": "CA", "percentage": 0.37},
                    "fastest_growth": {"state": "CA", "growth_rate": 0.12},
                    "most_investment": {"state": "CA", "investment_per_customer": 1200}
                },
                "customer_choice": {
                    "most_options": {"state": "OH", "shopping_rate": 0.62},
                    "best_aggregation": {"state": "CA", "cca_count": 20},
                    "most_competitive": {"state": "OH", "mro_spread": 1.8}
                },
                "reliability": {
                    "fewest_outages": {"state": "IN", "outage_frequency": 0.8},
                    "best_restoration": {"state": "OH", "average_duration": 2.1},
                    "highest_satisfaction": {"state": "OH", "satisfaction_score": 4.2}
                }
            }

            return rankings.get(metric, {"error": f"Unknown metric: {metric}"})

        except Exception as e:
            logger.error("Failed to get state ranking", error=str(e), metric=metric)
            return {"error": str(e)}

    async def get_best_practices(self) -> Dict[str, Any]:
        """Get best practices identified across states."""
        try:
            # Mock best practices data
            return {
                "rate_design": {
                    "best_practice": "Time-of-use rates with customer education",
                    "leading_state": "CA",
                    "description": "California's experience with TOU rates shows high customer acceptance when combined with education and incentives"
                },
                "customer_engagement": {
                    "best_practice": "Municipal aggregation programs",
                    "leading_state": "OH",
                    "description": "Ohio's municipal aggregation programs demonstrate effective customer choice and competitive pricing"
                },
                "grid_modernization": {
                    "best_practice": "Performance-based regulation",
                    "leading_state": "CA",
                    "description": "California's grid modernization framework provides model for incentive-based utility investment"
                },
                "renewable_integration": {
                    "best_practice": "Community solar programs",
                    "leading_state": "CA",
                    "description": "California's community solar initiatives show successful model for distributed renewable energy"
                },
                "wildfire_mitigation": {
                    "best_practice": "Comprehensive risk assessment and hardening",
                    "leading_state": "CA",
                    "description": "California's wildfire mitigation strategies provide framework for high-risk areas"
                }
            }

        except Exception as e:
            logger.error("Failed to get best practices", error=str(e))
            return {"error": str(e)}
