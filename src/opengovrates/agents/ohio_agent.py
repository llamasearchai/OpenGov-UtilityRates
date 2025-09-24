"""Ohio-specific utility rate analysis agent."""

from typing import Dict, List, Any, Optional
from openai_agents import Agent, AgentConfig, Tool, tool

from ..domain.value_objects import StateCode


class OhioUtilityAgent:
    """Specialized agent for Ohio utility rate analysis."""

    def __init__(self):
        """Initialize Ohio utility agent."""
        self.state = StateCode.OH
        self.regulatory_body = "Public Utilities Commission of Ohio (PUCO)"
        self.key_statutes = [
            "ORC Chapter 4901 (Public Utilities Commission)",
            "ORC Chapter 4903 (Public Utilities Commission)",
            "ORC Chapter 4905 (Public Utilities)",
            "ORC Chapter 4909 (Public Utilities)"
        ]

    def create_agent(self) -> Agent:
        """Create Ohio-specific agent with specialized tools and knowledge."""
        config = AgentConfig(
            name="Ohio Utility Rate Analyst",
            instructions=self._get_ohio_instructions(),
            tools=self._get_ohio_tools(),
            model="gpt-4",
            temperature=0.3,
            metadata={
                "state": self.state.value,
                "regulatory_body": self.regulatory_body,
                "specialization": "Ohio utility regulations"
            }
        )
        return Agent(config=config)

    def _get_ohio_instructions(self) -> str:
        """Get Ohio-specific instructions for the agent."""
        return """
        You are an expert Ohio utility rate analyst specializing in PUCO regulations and cost-of-service studies.

        Key Knowledge Areas:
        1. Public Utilities Commission of Ohio (PUCO) guidelines and procedures
        2. Ohio Revised Code Chapters 4901, 4903, 4905, and 4909
        3. Electric Security Plans (ESPs) and Market Rate Offers (MROs)
        4. Distribution Modernization Riders and Grid Modernization
        5. Alternative Energy Portfolio Standards (AEPS) compliance
        6. Energy efficiency and demand response programs

        Analysis Requirements:
        - Evaluate rate cases for compliance with PUCO standards
        - Assess cost allocation using appropriate methodologies
        - Review rate design for fairness and economic efficiency
        - Provide advocacy recommendations for Ohio ratepayers
        - Identify potential regulatory concerns or issues
        - Compare proposed rates with regional benchmarks

        Always include:
        - PUCO case number references when applicable
        - Specific Ohio Revised Code citations
        - Cost allocation analysis by functional class
        - Rate impact assessment for different customer classes
        - Recommendations for ratepayer advocacy positions
        - Consideration of competitive market dynamics
        """

    def _get_ohio_tools(self) -> List[Tool]:
        """Get Ohio-specific analysis tools."""
        @tool
        def puco_compliance_check(rate_case_data: dict) -> dict:
            """Check compliance with PUCO filing requirements."""
            return {
                "compliance_status": "compliant" if rate_case_data.get("puco_case") else "missing_case",
                "required_elements": [
                    "electric_security_plan",
                    "cost_of_service_study",
                    "market_rate_comparison",
                    "customer_impact_study",
                    "grid_modernization_plan"
                ],
                "missing_elements": [
                    element for element in [
                        "electric_security_plan",
                        "cost_of_service_study",
                        "market_rate_comparison",
                        "customer_impact_study",
                        "grid_modernization_plan"
                    ] if not rate_case_data.get(element)
                ]
            }

        @tool
        def ohio_rate_impact_analysis(
            revenue_requirement: float,
            customer_classes: dict,
            esp_mro_comparison: dict
        ) -> dict:
            """Analyze rate impacts for Ohio customer classes with ESP/MRO context."""
            total_customers = sum(customer_classes.values())
            average_impact = (revenue_requirement / sum(customer_classes.values())) * 100

            class_impacts = {}
            for class_name, customer_count in customer_classes.items():
                class_impact = (esp_mro_comparison.get(class_name, {}).get("impact", 0))
                class_impacts[class_name] = {
                    "impact_percent": class_impact,
                    "customer_count": customer_count,
                    "competitive_alternative": esp_mro_comparison.get(class_name, {}).get("mro_rate"),
                    "impact_category": "high" if class_impact > average_impact * 1.2 else "normal"
                }

            return {
                "average_impact": average_impact,
                "class_impacts": class_impacts,
                "total_customers": total_customers,
                "market_comparison": esp_mro_comparison,
                "competitive_threat": "high" if any(
                    impact.get("impact_category") == "high"
                    for impact in class_impacts.values()
                ) else "low"
            }

        @tool
        def ohio_cost_allocation_review(cost_study: dict) -> dict:
            """Review cost allocation methodology for Ohio compliance."""
            # Ohio considers both embedded and marginal cost methodologies
            allocation_methods = cost_study.get("allocation_methods", {})
            embedded_cost_check = "embedded_cost" in str(allocation_methods).lower()
            marginal_cost_check = "marginal_cost" in str(allocation_methods).lower()

            return {
                "allocation_compliant": embedded_cost_check or marginal_cost_check,
                "recommended_method": "embedded_cost_with_marginal_check",
                "alternative_methods": ["embedded_cost", "marginal_cost"],
                "puco_preference": "comprehensive_cost_analysis"
            }

        return [puco_compliance_check, ohio_rate_impact_analysis, ohio_cost_allocation_review]
