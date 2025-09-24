"""Multi-state utility rate analysis agent."""

from typing import Dict, List, Any, Optional
from openai_agents import Agent, AgentConfig, Tool, tool

from ..domain.value_objects import StateCode


class MultiStateAgent:
    """Agent for comparing utility rates across multiple states."""

    def __init__(self):
        """Initialize multi-state agent."""
        self.supported_states = [StateCode.IN, StateCode.OH, StateCode.CA]
        self.state_regulatory_bodies = {
            StateCode.IN: "Indiana Utility Regulatory Commission (IURC)",
            StateCode.OH: "Public Utilities Commission of Ohio (PUCO)",
            StateCode.CA: "California Public Utilities Commission (CPUC)"
        }

    def create_agent(self) -> Agent:
        """Create multi-state comparison agent."""
        config = AgentConfig(
            name="Multi-State Utility Rate Analyst",
            instructions=self._get_multi_state_instructions(),
            tools=self._get_multi_state_tools(),
            model="gpt-4",
            temperature=0.2,
            metadata={
                "type": "multi_state",
                "supported_states": [s.value for s in self.supported_states],
                "specialization": "cross-state comparison"
            }
        )
        return Agent(config=config)

    def _get_multi_state_instructions(self) -> str:
        """Get multi-state comparison instructions."""
        return """
        You are an expert multi-state utility rate analyst specializing in cross-state comparisons and regulatory analysis.

        Key Knowledge Areas:
        1. Comparative regulatory frameworks across states
        2. Benchmarking methodologies for utility rates
        3. Regional market dynamics and differences
        4. Best practices identification across jurisdictions
        5. Policy impact assessment across state lines

        Analysis Requirements:
        - Compare rate structures and methodologies across states
        - Identify regulatory differences and their impacts
        - Benchmark rates against regional and national averages
        - Assess competitive positioning of utilities
        - Provide recommendations for regulatory harmonization
        - Evaluate policy effectiveness across jurisdictions

        Always include:
        - Comparative analysis of regulatory approaches
        - Benchmarking against industry standards
        - Identification of best practices
        - Policy recommendations for improvement
        - Consideration of regional market differences
        - Assessment of ratepayer impacts across states
        """

    def _get_multi_state_tools(self) -> List[Tool]:
        """Get multi-state comparison tools."""
        @tool
        def cross_state_rate_comparison(state_rates: dict) -> dict:
            """Compare rates across multiple states."""
            states = list(state_rates.keys())
            rate_types = set()

            for state_data in state_rates.values():
                rate_types.update(state_data.keys())

            comparisons = {}
            for rate_type in rate_types:
                state_values = {}
                for state in states:
                    if rate_type in state_rates[state]:
                        state_values[state] = state_rates[state][rate_type]

                if state_values:
                    values = list(state_values.values())
                    min_rate = min(values)
                    max_rate = max(values)
                    avg_rate = sum(values) / len(values)

                    comparisons[rate_type] = {
                        "states": state_values,
                        "minimum": min_rate,
                        "maximum": max_rate,
                        "average": avg_rate,
                        "variance": max_rate - min_rate,
                        "lowest_state": min(state_values.keys(), key=lambda x: state_values[x]),
                        "highest_state": max(state_values.keys(), key=lambda x: state_values[x])
                    }

            return {
                "comparisons": comparisons,
                "states_analyzed": states,
                "rate_types_compared": list(rate_types),
                "analysis_type": "cross_state_benchmarking"
            }

        @tool
        def regulatory_framework_comparison(state_frameworks: dict) -> dict:
            """Compare regulatory frameworks across states."""
            framework_elements = [
                "rate_case_process",
                "cost_allocation_methodology",
                "rate_design_standards",
                "clean_energy_requirements",
                "consumer_protection_measures",
                "competitive_market_structure"
            ]

            comparisons = {}
            for element in framework_elements:
                element_data = {}
                for state, framework in state_frameworks.items():
                    if element in framework:
                        element_data[state] = framework[element]

                if element_data:
                    comparisons[element] = {
                        "state_approaches": element_data,
                        "consistency_level": "high" if len(set(str(v) for v in element_data.values())) == 1 else "variable",
                        "best_practice": max(element_data.keys(), key=lambda x: element_data[x].get("effectiveness", 0))
                    }

            return {
                "framework_comparisons": comparisons,
                "states_compared": list(state_frameworks.keys()),
                "elements_analyzed": framework_elements,
                "harmonization_potential": "high" if len(set(str(v) for v in comparisons.values())) < len(framework_elements) else "low"
            }

        @tool
        def benchmark_analysis(state_data: dict, benchmark_data: dict) -> dict:
            """Benchmark state performance against industry standards."""
            benchmarks = {}
            for state, data in state_data.items():
                state_benchmarks = {}
                for metric, value in data.items():
                    if metric in benchmark_data:
                        benchmark = benchmark_data[metric]
                        if isinstance(benchmark, dict) and "target" in benchmark:
                            state_benchmarks[metric] = {
                                "value": value,
                                "benchmark": benchmark["target"],
                                "performance": "above" if value > benchmark["target"] else "below",
                                "variance": abs(value - benchmark["target"])
                            }
                        elif isinstance(benchmark, (int, float)):
                            state_benchmarks[metric] = {
                                "value": value,
                                "benchmark": benchmark,
                                "performance": "above" if value > benchmark else "below",
                                "variance": abs(value - benchmark)
                            }

                benchmarks[state] = state_benchmarks

            return {
                "benchmark_results": benchmarks,
                "benchmark_source": "industry_standards",
                "analysis_date": "current",
                "performance_summary": {
                    state: {
                        "above_benchmark": len([v for v in data.values() if v.get("performance") == "above"]),
                        "below_benchmark": len([v for v in data.values() if v.get("performance") == "below"]),
                        "total_metrics": len(data)
                    }
                    for state, data in benchmarks.items()
                }
            }

        return [cross_state_rate_comparison, regulatory_framework_comparison, benchmark_analysis]
