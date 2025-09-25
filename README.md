# OpenGov-Rates v2.0.0

![OpenGov-UtilityRates Logo](OpenGov-UtilityRates.png)

**Multi-state public utilities rate analysis and cost-of-service system for Indiana, Ohio, and California ratepayer advocacy with OpenAI Agents SDK integration**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org/downloads/)
[![CI](https://github.com/llamasearchai/OpenRates/actions/workflows/ci.yml/badge.svg)](https://github.com/llamasearchai/OpenRates/actions/workflows/ci.yml)

OpenRates is a comprehensive, production-grade Python system designed to support multi-state public utilities rate analysis and cost-of-service studies for Indiana, Ohio, and California. The system integrates advanced AI/ML capabilities with OpenAI Agents SDK, regulatory compliance workflows, and state-specific analysis tools to support government agencies, ratepayer advocates, and regulatory bodies in ensuring fair and affordable utility rates.

## Key Features

### AI-Powered Analysis with OpenAI Agents SDK
- **State-Specific Agents**: Specialized AI agents for Indiana (IURC), Ohio (PUCO), and California (CPUC) regulations
- **Multi-State Comparisons**: Cross-state analysis and benchmarking capabilities
- **Custom Agent Creation**: Build specialized agents for unique analysis requirements
- **Advanced Tools**: Rate impact calculators, cost allocation analyzers, and compliance checkers

### Multi-State Regulatory Support
- **Indiana**: IURC compliance, embedded cost methodology, ratepayer advocacy focus
- **Ohio**: PUCO Electric Security Plans, market competition analysis, grid modernization
- **California**: CPUC wildfire mitigation, clean energy investments, environmental compliance

### Comprehensive Data Integration
- **Real-time Data Sources**: Live regulatory filings, utility data, and market information
- **Benchmarking**: Regional and national rate comparisons
- **Customer Impact Analysis**: Demographic and usage pattern analysis
- **Policy Tracking**: State-specific regulatory requirements and compliance monitoring

### Production-Ready Platform
- **RESTful API**: Complete FastAPI-based web service with state-specific endpoints
- **CLI Interface**: Rich command-line interface with state selection and agent commands
- **Database Integration**: Comprehensive data models with state-specific requirements
- **Testing Suite**: Complete test coverage with multi-state scenarios

## Table of Contents

- [Quick Start](#quick-start)
- [Installation](#installation)
- [Configuration](#configuration)
- [CLI Usage](#cli-usage)
- [API Reference](#api-reference)
- [State-Specific Features](#state-specific-features)
- [Multi-State Analysis](#multi-state-analysis)
- [Agent System](#agent-system)
- [Data Sources](#data-sources)
- [Examples](#examples)
- [Contributing](#contributing)
- [License](#license)

## Quick Start

### Prerequisites

- Python 3.11 or higher
- uv (recommended) or pip
- SQLite 3.8 or higher
- OpenAI API key (for AI agents)
- Optional: Ollama for local LLM support

### Installation

```bash
# Clone the repository
git clone https://github.com/llamasearchai/OpenGov-UtilityRates.git
cd OpenGov-UtilityRates

# Create virtual environment and install dependencies
uv venv
uv sync

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Set up OpenAI API key (configure in your environment; do not hardcode values)
# Example (no value provided intentionally):
# export OPENAI_API_KEY
```

### Initial Setup

1. **Initialize the database**:
   ```bash
   opengov-rates init
   opengov-rates seed
   ```

2. **Start the API server**:
   ```bash
   opengov-rates serve
   ```

3. **Run your first analysis**:
   ```bash
   opengov-rates agent "Analyze California rate case impact" --state CA --analysis-type rate_impact
   ```

### Quick Examples

```bash
# Compare rates across states
opengov-rates compare IN OH CA --analysis-type rate_comparison

# Get California-specific requirements
opengov-rates agent "What are CPUC filing requirements?" --state CA

# Analyze Ohio Electric Security Plan
opengov-rates agent "Analyze ESP compliance for Ohio utilities" --state OH

# Create custom agent for specialized analysis
opengov-rates create-custom-agent "Indiana Rate Analyst" --instructions "Specialize in IURC regulations"
```

## Configuration

### Environment Variables

```bash
# Required for OpenAI Agents
# Set OPENAI_API_KEY in your environment

# Database Configuration
DATABASE_URL="sqlite:///opengovrates.db"

# Optional: Local LLM Support
OLLAMA_BASE_URL="http://localhost:11434"

# Logging
LOG_LEVEL="INFO"

# API Configuration
API_HOST="localhost"
API_PORT="8000"
```

### State-Specific Configuration

The system automatically configures state-specific settings based on the selected state:

- **Indiana (IN)**: IURC compliance, embedded cost methodology
- **Ohio (OH)**: PUCO Electric Security Plans, market competition
- **California (CA)**: CPUC wildfire mitigation, clean energy requirements

## CLI Usage

### Basic Commands

```bash
# Initialize database
opengov-rates init

# Seed with sample data
opengov-rates seed

# Start API server
opengov-rates serve --host 0.0.0.0 --port 8000

# List available agents
opengov-rates list-agents

# Interactive chat with agent
opengov-rates chat "What are the latest rate changes in California?" --state CA
```

### State-Specific Analysis

```bash
# Indiana IURC Analysis
opengov-rates agent "Analyze Duke Energy rate case compliance" --state IN --analysis-type regulatory_compliance

# Ohio PUCO Analysis
opengov-rates agent "Review Electric Security Plan for AEP Ohio" --state OH --analysis-type cost_of_service

# California CPUC Analysis
opengov-rates agent "Assess wildfire mitigation costs in PG&E rate case" --state CA --analysis-type environmental_impact
```

### Multi-State Comparisons

```bash
# Compare residential rates across states
opengov-rates compare IN OH CA --analysis-type rate_comparison

# Benchmark against regional averages
opengov-rates compare IN OH --analysis-type market_comparison --include-benchmarks

# Policy comparison
opengov-rates compare CA OH --analysis-type policy_impact
```

## API Reference

### Authentication

The API uses JWT token-based authentication:

```bash
# Get token
curl -X POST "http://localhost:8000/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"username": "analyst", "password": "password"}'
```

### State-Specific Endpoints

```bash
# Get state requirements
GET /api/states/{state}/requirements

# Run state-specific analysis
POST /api/analysis/state-specific
{
  "prompt": "Analyze rate case impact",
  "state": "CA",
  "analysis_type": "rate_impact",
  "utility_type": "electric"
}

# Multi-state comparison
POST /api/analysis/multi-state
{
  "prompt": "Compare regulatory frameworks",
  "states": ["IN", "OH", "CA"],
  "comparison_type": "regulatory_compliance",
  "include_benchmarks": true
}
```

### Rate Case Management

```bash
# Create rate case
POST /api/rate-cases
{
  "name": "Duke Energy 2024 Rate Case",
  "description": "General rate case for 2024-2025",
  "utility_name": "Duke Energy Indiana",
  "utility_type": "electric",
  "state": "IN",
  "customer_classes": ["residential", "commercial", "industrial"]
}

# Create cost study
POST /api/cost-studies
{
  "title": "Cost of Service Study 2024",
  "methodology": "embedded_cost",
  "rate_case_id": "rate-case-1",
  "customer_class_allocations": {
    "residential": 0.45,
    "commercial": 0.35,
    "industrial": 0.20
  }
}
```

## State-Specific Features

### Indiana (IURC)

**Regulatory Focus**: Traditional cost-of-service regulation with embedded cost methodology

**Key Features**:
- IURC docket tracking and compliance
- Embedded cost allocation analysis
- Ratepayer advocacy support
- Fairness and reasonableness assessments

**Example Analysis**:
```bash
opengov-rates agent "Analyze Duke Energy embedded cost methodology" --state IN
```

### Ohio (PUCO)

**Regulatory Focus**: Electric Security Plans (ESPs) and market competition

**Key Features**:
- Electric Security Plan analysis
- Market Rate Offer (MRO) comparisons
- Grid modernization investment tracking
- Customer shopping statistics

**Example Analysis**:
```bash
opengov-rates agent "Compare MRO rates for Ohio utilities" --state OH
```

### California (CPUC)

**Regulatory Focus**: Clean energy, wildfire mitigation, and environmental compliance

**Key Features**:
- Wildfire mitigation cost analysis
- Renewable Portfolio Standard (RPS) tracking
- Clean energy investment assessment
- Environmental impact evaluation

**Example Analysis**:
```bash
opengov-rates agent "Assess PG&E wildfire mitigation plan compliance" --state CA
```

## Multi-State Analysis

### Cross-State Comparisons

```bash
# Compare rate structures
opengov-rates compare IN OH CA --analysis-type rate_comparison

# Policy benchmarking
opengov-rates compare CA OH --analysis-type policy_impact

# Market analysis
opengov-rates compare IN OH --analysis-type market_comparison
```

### Regional Benchmarking

The system provides comprehensive benchmarking against:

- Regional averages (Midwest, West Coast)
- National averages
- Best practices identification
- Policy effectiveness metrics

### Best Practices Identification

The multi-state agent identifies and recommends best practices:

```bash
opengov-rates agent "Identify best practices for customer engagement" --state CA
```

## Agent System

### Built-in Agents

1. **Indiana Utility Rate Analyst**: Specialized in IURC regulations
2. **Ohio Utility Rate Analyst**: Expert in PUCO Electric Security Plans
3. **California Utility Rate Analyst**: Focused on CPUC clean energy requirements
4. **Multi-State Analyst**: Cross-state comparison and benchmarking

### Custom Agent Creation

```bash
opengov-rates create-custom-agent "Specialized Analyst" \
  --instructions "Focus on renewable energy integration analysis" \
  --state CA
```

### Agent Tools

- **Rate Impact Calculator**: Calculate customer impacts from revenue changes
- **Cost Allocation Analyzer**: Review cost allocation methodologies
- **Compliance Checker**: Verify regulatory compliance
- **Benchmark Comparator**: Compare against industry standards

## Data Sources

### Real-Time Integration

- **Regulatory Filings**: Live data from IURC, PUCO, CPUC
- **Utility Data**: Customer counts, usage patterns, revenue data
- **Market Data**: Competitive rates, shopping statistics
- **Benchmark Data**: Regional and national comparisons

### State-Specific Data

Each state data source provides:

- Rate case information
- Regulatory filings and documents
- Customer impact data
- Benchmark comparisons
- Policy tracking

### Data Quality

- Automated data validation
- Source reliability scoring
- Update frequency monitoring
- Error handling and fallbacks

## Examples

### Indiana Rate Case Analysis

```bash
# Analyze specific rate case
opengov-rates agent "Analyze Duke Energy rate case IURC-2023-001 for fairness" --state IN

# Check IURC compliance
opengov-rates agent "Verify compliance with Indiana Code 8-1-2" --state IN
```

### Ohio ESP Analysis

```bash
# Review Electric Security Plan
opengov-rates agent "Analyze AEP Ohio ESP for 2024-2027" --state OH

# Compare market rates
opengov-rates agent "Compare MRO rates with competitive alternatives" --state OH
```

### California Wildfire Analysis

```bash
# Assess wildfire mitigation
opengov-rates agent "Review PG&E wildfire mitigation plan costs" --state CA

# Clean energy compliance
opengov-rates agent "Verify RPS compliance for California utilities" --state CA
```

### Multi-State Comparison

```bash
# Compare regulatory approaches
opengov-rates compare IN OH CA --analysis-type regulatory_compliance

# Benchmark performance
opengov-rates compare CA OH --analysis-type clean_energy_progress
   ```

## Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup

```bash
# Clone
git clone https://github.com/llamasearchai/OpenGov-UtilityRates.git
cd OpenGov-UtilityRates

# Install development dependencies
uv sync --extra dev

# Run tests
uv run pytest

# Run linters
uv run ruff check .
uv run mypy src/

# Format code
uv run black src/
uv run isort src/
```

### Adding New States

To add support for a new state:

1. Create state-specific agent in `src/opengovrates/agents/`
2. Add data source in `src/opengovrates/data_sources/`
3. Update domain models in `src/opengovrates/domain/`
4. Add tests and documentation

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Issues**: [GitHub Issues](https://github.com/llamasearchai/OpenGov-UtilityRates/issues)
- **Discussions**: [GitHub Discussions](https://github.com/llamasearchai/OpenGov-UtilityRates/discussions)
- **Email**: nikjois@llamasearch.ai

## Architecture

The system follows a modular architecture with:

- **Domain Layer**: Business entities and value objects
- **Application Layer**: Use cases and services
- **Infrastructure Layer**: External integrations and data sources
- **Presentation Layer**: CLI and API interfaces

### Technology Stack

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy
- **AI/ML**: OpenAI Agents SDK, GPT-4, Ollama
- **Database**: SQLite with migration support
- **CLI**: Typer with Rich formatting
- **Testing**: pytest with comprehensive coverage
- **Code Quality**: ruff, mypy, black, isort

---

**Author**: Nik Jois <nikjois@llamasearch.ai>
**Version**: 2.0.0
**Last Updated**: 2024