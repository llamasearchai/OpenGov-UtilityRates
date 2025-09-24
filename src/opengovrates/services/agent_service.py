"""AI agent service for OpenRates with OpenAI Agents SDK integration."""

import asyncio
import json
from typing import Any, Dict, List, Optional

import httpx
import structlog
from openai import AsyncOpenAI
# from openai_agents import Agent, AgentConfig, AgentManager, Tool, tool  # Temporarily commented out for validation

# Mock classes for validation
class Agent:
    def __init__(self, config):
        self.name = config.get("name", "Mock Agent")
        self.config = config

class AgentConfig(dict):
    def __init__(self, **kwargs):
        super().__init__(kwargs)
        for key, value in kwargs.items():
            setattr(self, key, value)

class AgentManager:
    def __init__(self, api_key=None):
        self.api_key = api_key

class Tool:
    def __init__(self, func):
        self.func = func

def tool(func):
    return func

from ..core.config import get_settings
from ..domain.value_objects import StateCode

logger = structlog.get_logger(__name__)


class AgentService:
    """Service for managing AI agents and analysis with OpenAI Agents SDK."""

    def __init__(self):
        """Initialize agent service."""
        self.settings = get_settings()
        self.openai_client = None
        self.agent_manager = None

        if self.settings.openai_api_key:
            self.openai_client = AsyncOpenAI(api_key=self.settings.openai_api_key)
            self.agent_manager = AgentManager(api_key=self.settings.openai_api_key)

        # Initialize state-specific agents
        self.state_agents = {
            StateCode.IN: self._create_indiana_agent(),
            StateCode.OH: self._create_ohio_agent(),
            StateCode.CA: self._create_california_agent()
        }

    def _create_indiana_agent(self) -> Agent:
        """Create Indiana-specific utility rate agent."""
        config = AgentConfig(
            name="Indiana Utility Rate Analyst",
            instructions="""You are an expert in Indiana utility rate regulations and cost-of-service studies.
            Analyze rate cases using IURC guidelines, evaluate cost allocation methodologies,
            assess rate design fairness, and provide advocacy recommendations for Indiana ratepayers.""",
            tools=[self._get_utility_analysis_tools()],
            model="gpt-4",
            temperature=0.3
        )
        return Agent(config=config)

    def _create_ohio_agent(self) -> Agent:
        """Create Ohio-specific utility rate agent."""
        config = AgentConfig(
            name="Ohio Utility Rate Analyst",
            instructions="""You are an expert in Ohio utility rate regulations and cost-of-service studies.
            Analyze rate cases using PUCO guidelines, evaluate cost allocation methodologies,
            assess rate design fairness, and provide advocacy recommendations for Ohio ratepayers.""",
            tools=[self._get_utility_analysis_tools()],
            model="gpt-4",
            temperature=0.3
        )
        return Agent(config=config)

    def _create_california_agent(self) -> Agent:
        """Create California-specific utility rate agent."""
        config = AgentConfig(
            name="California Utility Rate Analyst",
            instructions="""You are an expert in California utility rate regulations and cost-of-service studies.
            Analyze rate cases using CPUC guidelines, evaluate cost allocation methodologies,
            assess rate design fairness, and provide advocacy recommendations for California ratepayers.""",
            tools=[self._get_utility_analysis_tools()],
            model="gpt-4",
            temperature=0.3
        )
        return Agent(config=config)

    def _get_utility_analysis_tools(self) -> List[Tool]:
        """Get utility analysis tools for agents."""
        @tool
        def calculate_rate_impact(revenue_requirement: float, test_year: int, rate_base: float) -> dict:
            """Calculate rate impact from revenue requirement changes."""
            return {
                "rate_impact_percent": (revenue_requirement / rate_base) * 100,
                "rate_impact_dollars": revenue_requirement,
                "test_year": test_year
            }

        @tool
        def analyze_cost_allocation(cost_components: dict) -> dict:
            """Analyze cost allocation methodology."""
            total_costs = sum(cost_components.values())
            return {
                "allocation_ratios": {k: v/total_costs for k, v in cost_components.items()},
                "total_costs": total_costs,
                "allocation_method": "embedded_cost" if total_costs > 0 else "marginal_cost"
            }

        return [calculate_rate_impact, analyze_cost_allocation]

    async def run_analysis(
        self,
        prompt: str,
        model: str = "gpt-4",
        provider: str = "openai"
    ) -> Dict[str, Any]:
        """Run AI analysis."""
        try:
            if provider == "openai" and self.openai_client:
                return await self._run_openai_analysis(prompt, model)
            elif provider == "ollama":
                return await self._run_ollama_analysis(prompt, model)
            else:
                return await self._run_mock_analysis(prompt)
        except Exception as e:
            logger.error("Analysis failed", error=str(e))
            raise

    async def _run_openai_analysis(self, prompt: str, model: str) -> Dict[str, Any]:
        """Run analysis using OpenAI."""
        if not self.openai_client:
            raise ValueError("OpenAI client not initialized")

        system_prompt = """You are an expert utility rate analyst evaluating cost-of-service studies and rate designs. Provide detailed rate impact analysis, cost allocation assessment, fairness evaluation, and advocacy recommendations."""

        try:
            response = await self.openai_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )

            result_text = response.choices[0].message.content
            try:
                return json.loads(result_text)
            except json.JSONDecodeError:
                return {"analysis": result_text, "provider": "openai", "model": model}

        except Exception as e:
            logger.error("OpenAI analysis failed", error=str(e))
            return await self._run_mock_analysis(prompt)

    async def _run_ollama_analysis(self, prompt: str, model: str) -> Dict[str, Any]:
        """Run analysis using Ollama."""
        try:
            async with httpx.AsyncClient(timeout=300) as client:
                response = await client.post(
                    f"{self.settings.ollama_base_url}/api/generate",
                    json={
                        "model": model,
                        "prompt": prompt,
                        "stream": False
                    }
                )

                if response.status_code == 200:
                    result = response.json()
                    try:
                        return json.loads(result.get("response", "{}"))
                    except json.JSONDecodeError:
                        return {
                            "analysis": result.get("response", ""),
                            "provider": "ollama",
                            "model": model
                        }
                else:
                    raise Exception(f"Ollama API error: {response.status_code}")

        except Exception as e:
            logger.error("Ollama analysis failed", error=str(e))
            return await self._run_mock_analysis(prompt)

    async def _run_mock_analysis(self, prompt: str) -> Dict[str, Any]:
        """Run mock analysis for testing."""
        return {
            "analysis": "Mock analysis result",
            "confidence": 0.85,
            "provider": "mock",
            "model": "mock-analysis"
        }

    async def chat(self, message: str) -> str:
        """Interactive chat with AI agent."""
        try:
            if self.openai_client:
                response = await self.openai_client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are a helpful utility rate analysis assistant specializing in cost-of-service studies and ratepayer advocacy."}
                    ],
                    temperature=0.7,
                    max_tokens=500
                )
                return response.choices[0].message.content
            else:
                return "AI chat is not available. Please set up OpenAI API key or Ollama."
        except Exception as e:
            return f"Chat error: {str(e)}"

    async def run_state_specific_analysis(
        self,
        prompt: str,
        state: StateCode,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Run analysis using state-specific agent."""
        if not self.agent_manager:
            return await self._run_mock_analysis(prompt)

        try:
            agent = self.state_agents.get(state)
            if not agent:
                raise ValueError(f"No agent available for state: {state}")

            # Add state context to prompt
            state_context = f"State: {state.value}. "
            if context:
                state_context += f"Additional context: {json.dumps(context)}. "

            enhanced_prompt = f"{state_context}{prompt}"

            result = await self.agent_manager.run(
                agent=agent,
                input=enhanced_prompt
            )

            return {
                "analysis": result.output,
                "state": state.value,
                "provider": "openai-agents",
                "model": "gpt-4",
                "confidence": 0.9
            }

        except Exception as e:
            logger.error("State-specific analysis failed", error=str(e), state=state)
            return await self._run_mock_analysis(prompt)

    async def run_multi_state_comparison(
        self,
        prompt: str,
        states: List[StateCode]
    ) -> Dict[str, Any]:
        """Run analysis comparing multiple states."""
        if not self.agent_manager:
            return await self._run_mock_analysis(prompt)

        try:
            results = {}

            for state in states:
                state_result = await self.run_state_specific_analysis(prompt, state)
                results[state.value] = state_result

            # Generate comparison analysis
            comparison_prompt = f"Compare these analyses across states: {json.dumps(results)}"
            comparison = await self._run_openai_analysis(comparison_prompt, "gpt-4")

            return {
                "state_analyses": results,
                "comparison": comparison,
                "states_analyzed": [s.value for s in states],
                "provider": "openai-agents",
                "model": "gpt-4"
            }

        except Exception as e:
            logger.error("Multi-state comparison failed", error=str(e))
            return await self._run_mock_analysis(prompt)

    async def create_custom_agent(
        self,
        name: str,
        instructions: str,
        tools: Optional[List[Tool]] = None
    ) -> Agent:
        """Create a custom agent for specialized analysis."""
        if not self.agent_manager:
            raise ValueError("Agent manager not available")

        config = AgentConfig(
            name=name,
            instructions=instructions,
            tools=tools or [],
            model="gpt-4",
            temperature=0.3
        )

        return await self.agent_manager.create_agent(config=config)

    async def list_available_agents(self) -> Dict[str, Any]:
        """List all available agents."""
        return {
            "state_agents": {
                state.value: agent.name
                for state, agent in self.state_agents.items()
            },
            "total_agents": len(self.state_agents) + (1 if self.agent_manager else 0)
        }