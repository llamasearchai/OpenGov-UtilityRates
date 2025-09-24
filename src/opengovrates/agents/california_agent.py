"""California-specific utility rate analysis agent."""

from typing import Dict, List, Any, Optional
from openai_agents import Agent, AgentConfig, Tool, tool

from ..domain.value_objects import StateCode


class CaliforniaUtilityAgent:
    """Specialized agent for California utility rate analysis."""

    def __init__(self):
        """Initialize California utility agent."""
        self.state = StateCode.CA
        self.regulatory_body = "California Public Utilities Commission (CPUC)"
        self.key_statutes = [
            "California Public Utilities Code",
            "Assembly Bill 1890 (Electric Restructuring)",
            "Senate Bill 100 (Clean Energy)",
            "Assembly Bill 32 (Global Warming Solutions Act)"
        ]

    def create_agent(self) -> Agent:
        """Create California-specific agent with specialized tools and knowledge."""
        config = AgentConfig(
            name="California Utility Rate Analyst",
            instructions=self._get_california_instructions(),
            tools=self._get_california_tools(),
            model="gpt-4",
            temperature=0.3,
            metadata={
                "state": self.state.value,
                "regulatory_body": self.regulatory_body,
                "specialization": "California utility regulations"
            }
        )
        return Agent(config=config)

    def _get_california_instructions(self) -> str:
        """Get California-specific instructions for the agent."""
        return """
        You are an expert California utility rate analyst specializing in CPUC regulations and cost-of-service studies.

        Key Knowledge Areas:
        1. California Public Utilities Commission (CPUC) guidelines and procedures
        2. California Public Utilities Code compliance
        3. Renewable Portfolio Standards (RPS) and clean energy requirements
        4. Wildfire mitigation and safety regulations
        5. Distribution Resource Planning (DRP) requirements
        6. Transportation electrification programs
        7. Energy storage and distributed energy resources
        8. Climate adaptation and resilience planning

        Analysis Requirements:
        - Evaluate rate cases for compliance with CPUC standards
        - Assess cost allocation with consideration for clean energy investments
        - Review rate design for fairness and support of policy objectives
        - Provide advocacy recommendations for California ratepayers
        - Identify potential regulatory concerns or issues
        - Consider environmental and climate impacts

        Always include:
        - CPUC proceeding number references when applicable
        - Specific California Public Utilities Code citations
        - Cost allocation analysis by functional class
        - Rate impact assessment for different customer classes
        - Climate and environmental impact considerations
        - Recommendations for ratepayer advocacy positions
        - Assessment of clean energy investment recovery
        """

    def _get_california_tools(self) -> List[Tool]:
        """Get California-specific analysis tools."""
        @tool
        def cpuc_compliance_check(rate_case_data: dict) -> dict:
            """Check compliance with CPUC filing requirements."""
            return {
                "compliance_status": "compliant" if rate_case_data.get("cpuc_proceeding") else "missing_proceeding",
                "required_elements": [
                    "general_rate_case",
                    "cost_of_service_study",
                    "wildfire_mitigation_plan",
                    "clean_energy_investments",
                    "distribution_resource_plan",
                    "transportation_electrification",
                    "environmental_impact_assessment"
                ],
                "missing_elements": [
                    element for element in [
                        "general_rate_case",
                        "cost_of_service_study",
                        "wildfire_mitigation_plan",
                        "clean_energy_investments",
                        "distribution_resource_plan",
                        "transportation_electrification",
                        "environmental_impact_assessment"
                    ] if not rate_case_data.get(element)
                ]
            }

        @tool
        def california_rate_impact_analysis(
            revenue_requirement: float,
            customer_classes: dict,
            clean_energy_investment: dict,
            wildfire_costs: dict
        ) -> dict:
            """Analyze rate impacts for California customer classes with clean energy context."""
            total_customers = sum(customer_classes.values())
            average_impact = (revenue_requirement / sum(customer_classes.values())) * 100

            class_impacts = {}
            for class_name, customer_count in customer_classes.items():
                base_impact = average_impact
                clean_energy_surcharge = clean_energy_investment.get(class_name, {}).get("surcharge", 0)
                wildfire_surcharge = wildfire_costs.get(class_name, {}).get("surcharge", 0)

                total_impact = base_impact + clean_energy_surcharge + wildfire_surcharge
                class_impacts[class_name] = {
                    "impact_percent": total_impact,
                    "customer_count": customer_count,
                    "clean_energy_surcharge": clean_energy_surcharge,
                    "wildfire_surcharge": wildfire_surcharge,
                    "impact_category": "high" if total_impact > average_impact * 1.5 else "normal"
                }

            return {
                "average_impact": average_impact,
                "class_impacts": class_impacts,
                "total_customers": total_customers,
                "clean_energy_total": sum(clean_energy_investment.values()),
                "wildfire_costs_total": sum(wildfire_costs.values()),
                "policy_objectives": "renewable_energy_compliance"
            }

        @tool
        def california_cost_allocation_review(cost_study: dict) -> dict:
            """Review cost allocation methodology for California compliance."""
            # California uses comprehensive cost allocation considering clean energy
            allocation_methods = cost_study.get("allocation_methods", {})
            embedded_cost_check = "embedded_cost" in str(allocation_methods).lower()
            clean_energy_allocation = cost_study.get("clean_energy_allocation", {})

            return {
                "allocation_compliant": embedded_cost_check and bool(clean_energy_allocation),
                "recommended_method": "embedded_cost_with_clean_energy",
                "alternative_methods": ["embedded_cost", "marginal_cost", "policy_based"],
                "cpuc_preference": "comprehensive_allocation_including_clean_energy"
            }

        return [cpuc_compliance_check, california_rate_impact_analysis, california_cost_allocation_review]
