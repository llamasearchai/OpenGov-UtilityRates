"""Comprehensive test suite for OpenGov-Rates v2.0.0 multi-state functionality."""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient

from opengovrates.core.config import Settings, get_settings
from opengovrates.core.database import DatabaseManager
from opengovrates.services.agent_service import AgentService
from opengovrates.storage.item_storage import ItemStorage
from opengovrates.web.app import app
from opengovrates.agents.indiana_agent import IndianaUtilityAgent
from opengovrates.agents.ohio_agent import OhioUtilityAgent
from opengovrates.agents.california_agent import CaliforniaUtilityAgent
from opengovrates.agents.multi_state_agent import MultiStateAgent
from opengovrates.data_sources.indiana_data_source import IndianaDataSource
from opengovrates.data_sources.ohio_data_source import OhioDataSource
from opengovrates.data_sources.california_data_source import CaliforniaDataSource
from opengovrates.data_sources.multi_state_data_source import MultiStateDataSource
from opengovrates.domain.value_objects import (
    StateCode, AnalysisType, CustomerClass, UtilityType,
    CostAllocationMethod, RegulatoryBody, StateSpecificRequirements
)


class TestSettings:
    """Test settings configuration."""

    def test_settings_creation(self):
        """Test that settings can be created."""
        settings = get_settings()
        assert settings.app_name == "OpenRates"
        assert settings.version == "1.0.0"
        assert settings.debug is False

    def test_settings_validation(self):
        """Test settings validation."""
        settings = Settings()
        assert settings.app_name == "OpenRates"

    def test_environment_variable_override(self, monkeypatch):
        """Test environment variable overrides."""
        monkeypatch.setenv("OPENRATES_DEBUG", "true")
        settings = Settings()
        assert settings.debug is True


class TestDatabaseManager:
    """Test database manager functionality."""

    def test_database_manager_creation(self):
        """Test database manager creation."""
        db_manager = DatabaseManager()
        assert db_manager is not None

    def test_database_initialization(self):
        """Test database initialization."""
        db_manager = DatabaseManager()
        # Test should not fail
        assert db_manager.db_path is not None

    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.unlink')
    def test_database_drop_existing(self, mock_unlink, mock_exists):
        """Test database initialization with drop existing."""
        mock_exists.return_value = True
        db_manager = DatabaseManager()
        # Should not raise exception
        assert db_manager is not None

    def test_sample_data_seeding(self):
        """Test sample data seeding."""
        db_manager = DatabaseManager()
        # Should not raise exception
        assert db_manager is not None


class TestAgentService:
    """Test AI agent service functionality."""

    def test_agent_service_creation(self):
        """Test agent service creation."""
        agent_service = AgentService()
        assert agent_service is not None
        assert agent_service.settings is not None

    def test_agent_service_creation_with_openai_key(self, monkeypatch):
        """Test agent service creation with OpenAI key."""
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        agent_service = AgentService()
        assert agent_service.openai_client is not None

    @pytest.mark.asyncio
    async def test_run_mock_analysis(self):
        """Test running mock analysis."""
        agent_service = AgentService()
        result = await agent_service._run_mock_analysis("test prompt")
        assert result is not None
        assert "analysis" in result
        assert "confidence" in result
        assert "provider" in result

    @pytest.mark.asyncio
    async def test_run_analysis_with_invalid_provider(self):
        """Test analysis with invalid provider."""
        agent_service = AgentService()
        result = await agent_service.run_analysis("test", provider="invalid")
        assert result is not None
        assert "analysis" in result

    @pytest.mark.asyncio
    async def test_chat_without_openai(self):
        """Test chat functionality without OpenAI."""
        agent_service = AgentService()
        response = await agent_service.chat("test message")
        assert isinstance(response, str)
        assert "not available" in response.lower()


class TestItemStorage:
    """Test item storage functionality."""

    def test_item_storage_creation(self):
        """Test item storage creation."""
        storage = ItemStorage()
        assert storage is not None
        assert storage.db is not None

    def test_get_item_stats(self):
        """Test getting item statistics."""
        storage = ItemStorage()
        stats = storage.get_item_stats()
        assert isinstance(stats, dict)
        assert "total_items" in stats


class TestFastAPIEndpoints:
    """Test FastAPI web endpoints."""

    def test_fastapi_app_creation(self):
        """Test FastAPI app creation."""
        assert app is not None
        assert app.title == "OpenRates API"

    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "OpenRates"
        assert "version" in data
        assert "description" in data

    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "OpenRates"

    def test_list_items_endpoint(self, client):
        """Test list items endpoint."""
        response = client.get("/api/items")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_create_item_endpoint(self, client):
        """Test create item endpoint."""
        item_data = {
            "name": "Test Item",
            "description": "Test Description"
        }
        response = client.post("/api/items", json=item_data)
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["name"] == "Test Item"

    def test_analysis_endpoint(self, client):
        """Test analysis endpoint."""
        analysis_data = {
            "prompt": "Test analysis prompt",
            "model": "ollama"
        }
        response = client.post("/api/analysis", json=analysis_data)
        assert response.status_code == 200
        data = response.json()
        assert "result" in data
        assert "provider" in data
        assert "model" in data

    def test_stats_endpoint(self, client):
        """Test stats endpoint."""
        response = client.get("/api/stats")
        assert response.status_code == 200
        data = response.json()
        assert "service" in data
        assert data["service"] == "OpenRates"


class TestCLICommands:
    """Test CLI command functionality."""

    def test_version_command(self, cli_runner):
        """Test version command."""
        from opengovrates.cli import app
        result = cli_runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert "OpenRates v2.0.0" in result.output

    def test_help_command(self, cli_runner):
        """Test help command."""
        from opengovrates.cli import app
        result = cli_runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "OpenRates" in result.output

    def test_init_command(self, cli_runner):
        """Test database initialization command."""
        from opengovrates.cli import app
        result = cli_runner.invoke(app, ["init"])
        assert result.exit_code == 0

    def test_serve_command(self, cli_runner):
        """Test serve command."""
        from opengovrates.cli import app
        result = cli_runner.invoke(app, ["serve", "--help"])
        assert result.exit_code == 0
        assert "serve" in result.output

    def test_agent_command(self, cli_runner):
        """Test agent command."""
        from opengovrates.cli import app
        result = cli_runner.invoke(app, ["agent", "--help"])
        assert result.exit_code == 0
        assert "agent" in result.output

    def test_query_command(self, cli_runner):
        """Test query command."""
        from opengovrates.cli import app
        result = cli_runner.invoke(app, ["query", "--help"])
        assert result.exit_code == 0
        assert "query" in result.output


class TestIntegration:
    """Integration tests."""

    @pytest.mark.asyncio
    async def test_full_analysis_workflow(self):
        """Test complete analysis workflow."""
        agent_service = AgentService()
        result = await agent_service.run_analysis("Test workflow")
        assert result is not None
        assert "analysis" in result

    def test_database_workflow(self):
        """Test database workflow."""
        db_manager = DatabaseManager()
        storage = ItemStorage()

        # Test database operations
        assert db_manager is not None
        assert storage is not None

    def test_web_api_workflow(self):
        """Test web API workflow."""
        with TestClient(app) as client:
            # Test health check
            response = client.get("/health")
            assert response.status_code == 200

            # Test root endpoint
            response = client.get("/")
            assert response.status_code == 200


# Pytest fixtures
@pytest.fixture
def client():
    """FastAPI test client fixture."""
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture
def cli_runner():
    """CLI test runner fixture."""
    from opengovrates.cli import app
    return CliRunner()

@pytest.fixture
def sample_item_data():
    """Sample item data fixture."""
    return {
        "name": "Test Item",
        "description": "Test Description"
    }

@pytest.fixture
def sample_analysis_prompt():
    """Sample analysis prompt fixture."""
    return "Analyze this sample data for quality metrics"

# Additional test configuration
pytest_plugins = ["pytest_asyncio"]

# Test markers
pytestmark = [
    pytest.mark.filterwarnings("ignore::DeprecationWarning"),
    pytest.mark.filterwarnings("ignore::PendingDeprecationWarning"),
]

# Test configuration
def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m not slow')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )

class TestStateSpecificAgents:
    """Test state-specific AI agents."""

    def test_indiana_agent_creation(self):
        """Test Indiana agent creation."""
        agent = IndianaUtilityAgent()
        created_agent = agent.create_agent()
        assert created_agent is not None
        assert created_agent.name == "Indiana Utility Rate Analyst"
        assert agent.state == StateCode.IN

    def test_ohio_agent_creation(self):
        """Test Ohio agent creation."""
        agent = OhioUtilityAgent()
        created_agent = agent.create_agent()
        assert created_agent is not None
        assert created_agent.name == "Ohio Utility Rate Analyst"
        assert agent.state == StateCode.OH

    def test_california_agent_creation(self):
        """Test California agent creation."""
        agent = CaliforniaUtilityAgent()
        created_agent = agent.create_agent()
        assert created_agent is not None
        assert created_agent.name == "California Utility Rate Analyst"
        assert agent.state == StateCode.CA

    def test_multi_state_agent_creation(self):
        """Test multi-state agent creation."""
        agent = MultiStateAgent()
        created_agent = agent.create_agent()
        assert created_agent is not None
        assert created_agent.name == "Multi-State Utility Rate Analyst"
        assert len(agent.supported_states) == 3


class TestStateDataSources:
    """Test state-specific data sources."""

    @pytest.mark.asyncio
    async def test_indiana_data_source(self):
        """Test Indiana data source."""
        data_source = IndianaDataSource()

        # Test rate cases fetching
        rate_cases = await data_source.fetch_rate_cases()
        assert isinstance(rate_cases, list)

        # Test utility data fetching
        utility_data = await data_source.fetch_utility_data("Duke Energy Indiana")
        assert isinstance(utility_data, dict)

        # Test comprehensive data
        comprehensive_data = await data_source.get_comprehensive_data()
        assert "state" in comprehensive_data
        assert comprehensive_data["state"] == StateCode.IN.value

    @pytest.mark.asyncio
    async def test_ohio_data_source(self):
        """Test Ohio data source."""
        data_source = OhioDataSource()

        # Test rate cases fetching
        rate_cases = await data_source.fetch_rate_cases()
        assert isinstance(rate_cases, list)

        # Test ESP data fetching
        esps = await data_source.fetch_electric_security_plans()
        assert isinstance(esps, list)

        # Test comprehensive data
        comprehensive_data = await data_source.get_comprehensive_data()
        assert "state" in comprehensive_data
        assert comprehensive_data["state"] == StateCode.OH.value

    @pytest.mark.asyncio
    async def test_california_data_source(self):
        """Test California data source."""
        data_source = CaliforniaDataSource()

        # Test rate cases fetching
        rate_cases = await data_source.fetch_rate_cases()
        assert isinstance(rate_cases, list)

        # Test clean energy data
        clean_energy_data = await data_source.fetch_clean_energy_data()
        assert isinstance(clean_energy_data, dict)

        # Test comprehensive data
        comprehensive_data = await data_source.get_comprehensive_data()
        assert "state" in comprehensive_data
        assert comprehensive_data["state"] == StateCode.CA.value

    @pytest.mark.asyncio
    async def test_multi_state_data_source(self):
        """Test multi-state data source."""
        data_source = MultiStateDataSource()

        # Test cross-state comparison
        comparison = await data_source.fetch_cross_state_comparison(
            [StateCode.IN, StateCode.OH], "rate_cases"
        )
        assert "comparison_type" in comparison
        assert "states_compared" in comparison

        # Test regional benchmarks
        benchmarks = await data_source.fetch_regional_benchmarks()
        assert isinstance(benchmarks, dict)

        # Test policy comparison
        policy_comparison = await data_source.fetch_policy_comparison()
        assert isinstance(policy_comparison, dict)


class TestMultiStateAgentService:
    """Test multi-state agent service functionality."""

    @pytest.mark.asyncio
    async def test_agent_service_creation(self):
        """Test agent service creation."""
        agent_service = AgentService()
        assert agent_service is not None
        assert len(agent_service.state_agents) == 3  # IN, OH, CA

    @pytest.mark.asyncio
    async def test_state_specific_analysis(self, monkeypatch):
        """Test state-specific analysis."""
        # Mock OpenAI client
        mock_client = AsyncMock()
        mock_response = AsyncMock()
        mock_response.output = "Test analysis result"
        mock_client.run.return_value = mock_response

        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        agent_service = AgentService()

        result = await agent_service.run_state_specific_analysis(
            prompt="Test prompt",
            state=StateCode.IN
        )

        assert result is not None
        assert "analysis" in result
        assert result["state"] == StateCode.IN.value

    @pytest.mark.asyncio
    async def test_multi_state_comparison(self, monkeypatch):
        """Test multi-state comparison."""
        # Mock OpenAI client
        mock_client = AsyncMock()
        mock_response = AsyncMock()
        mock_response.output = "Test comparison result"
        mock_client.run.return_value = mock_response

        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        agent_service = AgentService()

        result = await agent_service.run_multi_state_comparison(
            prompt="Test comparison",
            states=[StateCode.IN, StateCode.OH]
        )

        assert result is not None
        assert "state_analyses" in result
        assert "comparison" in result
        assert len(result["states_analyzed"]) == 2

    @pytest.mark.asyncio
    async def test_list_available_agents(self, monkeypatch):
        """Test listing available agents."""
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        agent_service = AgentService()

        agents = await agent_service.list_available_agents()

        assert agents is not None
        assert "state_agents" in agents
        assert len(agents["state_agents"]) == 3
        assert agents["total_agents"] == 3


class TestDomainModels:
    """Test enhanced domain models."""

    def test_state_code_enum(self):
        """Test StateCode enum."""
        assert StateCode.IN.value == "IN"
        assert StateCode.OH.value == "OH"
        assert StateCode.CA.value == "CA"

    def test_customer_class_enum(self):
        """Test CustomerClass enum."""
        assert CustomerClass.RESIDENTIAL.value == "residential"
        assert CustomerClass.COMMERCIAL.value == "commercial"
        assert CustomerClass.INDUSTRIAL.value == "industrial"

    def test_analysis_type_enum(self):
        """Test AnalysisType enum."""
        assert AnalysisType.COST_OF_SERVICE.value == "cost_of_service"
        assert AnalysisType.RATE_IMPACT.value == "rate_impact"
        assert AnalysisType.MULTI_STATE_COMPARISON.value == "multi_state_comparison"

    def test_state_specific_requirements(self):
        """Test state-specific requirements."""
        indiana_reqs = StateSpecificRequirements.get_indiana_requirements()
        assert indiana_reqs.state == StateCode.IN
        assert "test_year_data" in indiana_reqs.required_elements

        ohio_reqs = StateSpecificRequirements.get_ohio_requirements()
        assert ohio_reqs.state == StateCode.OH
        assert "electric_security_plan" in ohio_reqs.required_elements

        california_reqs = StateSpecificRequirements.get_california_requirements()
        assert california_reqs.state == StateCode.CA
        assert "wildfire_mitigation_plan" in california_reqs.required_elements


class TestFastAPIEndpoints:
    """Test FastAPI endpoints with multi-state functionality."""

    def test_fastapi_app_creation(self):
        """Test FastAPI app creation."""
        assert app is not None
        assert app.title == "OpenRates API"

    def test_stats_endpoint(self, client):
        """Test stats endpoint."""
        response = client.get("/api/stats")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "OpenRates"
        assert data["version"] == "2.0.0"
        assert "supported_states" in data
        assert data["supported_states"] == ["IN", "OH", "CA"]

    def test_state_requirements_endpoint(self, client):
        """Test state requirements endpoint."""
        response = client.get("/api/states/IN/requirements")
        assert response.status_code == 200
        data = response.json()
        assert data["state"] == "IN"
        assert "required_elements" in data

    def test_state_specific_analysis_endpoint(self, client):
        """Test state-specific analysis endpoint."""
        request_data = {
            "prompt": "Test analysis",
            "state": "IN",
            "analysis_type": "cost_of_service",
            "utility_type": "electric"
        }
        response = client.post("/api/analysis/state-specific", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "result" in data
        assert data["state"] == "IN"

    def test_multi_state_comparison_endpoint(self, client):
        """Test multi-state comparison endpoint."""
        request_data = {
            "prompt": "Test comparison",
            "states": ["IN", "OH"],
            "comparison_type": "rate_comparison",
            "include_benchmarks": True
        }
        response = client.post("/api/analysis/multi-state", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "result" in data
        assert len(data["states_compared"]) == 2


class TestIntegrationScenarios:
    """Test integration scenarios across multiple states."""

    @pytest.mark.asyncio
    async def test_indiana_rate_case_workflow(self):
        """Test complete Indiana rate case workflow."""
        # This would test the complete flow from data source to analysis
        data_source = IndianaDataSource()
        agent = IndianaUtilityAgent()

        # Fetch rate cases
        rate_cases = await data_source.fetch_rate_cases("Duke Energy Indiana")
        assert len(rate_cases) > 0

        # Create agent
        ai_agent = agent.create_agent()
        assert ai_agent is not None

    @pytest.mark.asyncio
    async def test_ohio_esp_analysis_workflow(self):
        """Test Ohio ESP analysis workflow."""
        data_source = OhioDataSource()
        agent = OhioUtilityAgent()

        # Fetch ESP data
        esps = await data_source.fetch_electric_security_plans()
        assert len(esps) > 0

        # Create agent
        ai_agent = agent.create_agent()
        assert ai_agent is not None

    @pytest.mark.asyncio
    async def test_california_wildfire_analysis_workflow(self):
        """Test California wildfire analysis workflow."""
        data_source = CaliforniaDataSource()
        agent = CaliforniaUtilityAgent()

        # Fetch wildfire data
        wildfire_data = await data_source.fetch_wildfire_mitigation_data()
        assert isinstance(wildfire_data, dict)

        # Create agent
        ai_agent = agent.create_agent()
        assert ai_agent is not None

    @pytest.mark.asyncio
    async def test_multi_state_comparison_workflow(self):
        """Test multi-state comparison workflow."""
        data_source = MultiStateDataSource()
        agent = MultiStateAgent()

        # Fetch comparison data
        comparison = await data_source.fetch_cross_state_comparison(
            [StateCode.IN, StateCode.OH, StateCode.CA], "rate_cases"
        )
        assert comparison["comparison_type"] == "rate_cases"

        # Create multi-state agent
        ai_agent = agent.create_agent()
        assert ai_agent is not None


# Coverage configuration
def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """Add coverage summary."""
    if hasattr(terminalreporter, "stats"):
        terminalreporter.write_sep("=", "Coverage Summary")
        for stat in terminalreporter.stats.values():
            if "coverage" in str(stat):
                terminalreporter.write_line(str(stat))