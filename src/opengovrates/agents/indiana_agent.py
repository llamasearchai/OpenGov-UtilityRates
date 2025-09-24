"""Indiana-specific utility rate analysis agent."""

from typing import Dict, List, Any, Optional
from openai_agents import Agent, AgentConfig, Tool, tool

from ..domain.value_objects import StateCode


class IndianaUtilityAgent:
    """Specialized agent for Indiana utility rate analysis."""

    def __init__(self):
        """Initialize Indiana utility agent."""
        self.state = StateCode.IN
        self.regulatory_body = "Indiana Utility Regulatory Commission (IURC)"
        self.key_statutes = [
            "IC 8-1-2 (Public Utilities)",
            "IC 8-1-2.5 (Alternative Regulation)",
            "IC 8-1-2.6 (Competition in Utility Services)"
        ]

    def create_agent(self) -> Agent:
        """Create Indiana-specific agent with specialized tools and knowledge."""
        config = AgentConfig(
            name="Indiana Utility Rate Analyst",
            instructions=self._get_indiana_instructions(),
            tools=self._get_indiana_tools(),
            model="gpt-4",
            temperature=0.3,
            metadata={
                "state": self.state.value,
                "regulatory_body": self.regulatory_body,
                "specialization": "Indiana utility regulations"
            }
        )
        return Agent(config=config)

    def _get_indiana_instructions(self) -> str:
        """Get Indiana-specific instructions for the agent."""
        return """
        You are an expert Indiana utility rate analyst specializing in IURC regulations and cost-of-service studies.

        Key Knowledge Areas:
        1. Indiana Utility Regulatory Commission (IURC) guidelines and procedures
        2. Indiana Code Title 8 (Public Utilities) compliance
        3. Cost-of-service methodologies for Indiana utilities
        4. Rate design principles under Indiana law
        5. Alternative regulation mechanisms (IC 8-1-2.5)
        6. Competition in utility services (IC 8-1-2.6)

        Analysis Requirements:
        - Evaluate rate cases for compliance with IURC standards
        - Assess cost allocation using embedded cost methodology
        - Review rate design for fairness and reasonableness
        - Provide advocacy recommendations for Indiana ratepayers
        - Identify potential regulatory concerns or issues
        - Compare proposed rates with industry benchmarks

        Always include:
        - IURC docket number references when applicable
        - Specific Indiana Code citations
        - Cost allocation analysis by functional class
        - Rate impact assessment for different customer classes
        - Recommendations for ratepayer advocacy positions
        """

    def _get_indiana_tools(self) -> List[Tool]:
        """Get Indiana-specific analysis tools."""
        @tool
        def iurc_compliance_check(rate_case_data: dict) -> dict:
            """Check compliance with IURC filing requirements."""
            return {
                "compliance_status": "compliant" if rate_case_data.get("iurc_docket") else "missing_docket",
                "required_elements": [
                    "test_year_data",
                    "cost_of_service_study",
                    "rate_design_analysis",
                    "customer_impact_study"
                ],
                "missing_elements": [
                    element for element in [
                        "test_year_data",
                        "cost_of_service_study",
                        "rate_design_analysis",
                        "customer_impact_study"
                    ] if not rate_case_data.get(element)
                ]
            }

        @tool
        def indiana_rate_impact_analysis(
            revenue_requirement: float,
            customer_classes: dict,
            proposed_rates: dict
        ) -> dict:
            """Analyze rate impacts for Indiana customer classes."""
            total_customers = sum(customer_classes.values())
            average_impact = (revenue_requirement / sum(customer_classes.values())) * 100

            class_impacts = {}
            for class_name, customer_count in customer_classes.items():
                if class_name in proposed_rates:
                    class_impact = (proposed_rates[class_name] / customer_count) * 100
                    class_impacts[class_name] = {
                        "impact_percent": class_impact,
                        "customer_count": customer_count,
                        "impact_category": "high" if class_impact > average_impact * 1.2 else "normal"
                    }

            return {
                "average_impact": average_impact,
                "class_impacts": class_impacts,
                "total_customers": total_customers,
                "regulatory_threshold": "exceeds_5_percent" if average_impact > 5 else "within_limits"
            }

        @tool
        def indiana_cost_allocation_review(cost_study: dict) -> dict:
            """Review cost allocation methodology for Indiana compliance."""
            # Indiana typically uses embedded cost methodology
            allocation_methods = cost_study.get("allocation_methods", {})
            embedded_cost_check = "embedded_cost" in str(allocation_methods).lower()

            return {
                "allocation_compliant": embedded_cost_check,
                "recommended_method": "embedded_cost",
                "alternative_methods": ["marginal_cost", "peak_responsibility"],
                "iurc_preference": "embedded_cost_for_base_rates"
            }

        return [iurc_compliance_check, indiana_rate_impact_analysis, indiana_cost_allocation_review]
