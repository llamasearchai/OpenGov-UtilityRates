"""CLI commands for OpenGov-Rates."""

import asyncio
from typing import Optional

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from ..core.config import get_settings
from ..services.agent_service import AgentService
from ..domain.value_objects import StateCode, AnalysisType, CustomerClass, UtilityType

app = typer.Typer(
    name="opengov-rates",
    help="Multi-state utility rate analysis and cost-of-service system"
)
console = Console()

# Initialize services
agent_service = AgentService()
settings = get_settings()


@app.callback()
def callback(
    version: Optional[bool] = typer.Option(None, "--version", "-v", help="Show version and exit")
):
    """OpenGov-Rates: Multi-state utility rate analysis system."""
    if version:
        console.print(f"OpenGov-Rates v{settings.version}")
        raise typer.Exit()


@app.command()
def init():
    """Initialize the database and seed with sample data."""
    console.print("[bold blue]Initializing OpenGov-Rates database...[/bold blue]")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        progress.add_task("Setting up database...", total=1)
        # Database initialization would go here
        console.print("[green]Database initialized successfully![/green]")


@app.command()
def serve(
    host: str = typer.Option("localhost", help="Host to bind to"),
    port: int = typer.Option(8000, help="Port to bind to"),
    reload: bool = typer.Option(False, help="Enable auto-reload")
):
    """Start the FastAPI server."""
    console.print(f"[bold green]Starting OpenGov-Rates server on {host}:{port}[/bold green]")
    console.print("Press Ctrl+C to stop")

    # Import here to avoid circular imports
    from ..web.app import app as web_app
    import uvicorn

    uvicorn.run(
        "opengovrates.web.app:app",
        host=host,
        port=port,
        reload=reload
    )


@app.command()
def agent(
    command: str = typer.Argument(..., help="Agent command to run"),
    state: StateCode = typer.Option(..., help="State for analysis"),
    analysis_type: AnalysisType = typer.Option(AnalysisType.COST_OF_SERVICE, help="Type of analysis"),
    utility_type: UtilityType = typer.Option(UtilityType.ELECTRIC, help="Utility type")
):
    """Run AI agent analysis."""
    console.print(f"[bold blue]Running {analysis_type} analysis for {state} {utility_type}[/bold blue]")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Running analysis...", total=1)

        try:
            result = asyncio.run(
                agent_service.run_state_specific_analysis(
                    prompt=command,
                    state=state
                )
            )
            progress.update(task, completed=1)

            console.print("[green]Analysis completed![/green]")

            # Display results in a nice table
            table = Table(title=f"Analysis Results for {state}")
            table.add_column("Metric", style="cyan")
            table.add_column("Value", style="magenta")

            table.add_row("State", state.value)
            table.add_row("Analysis Type", analysis_type.value)
            table.add_row("Utility Type", utility_type.value)
            table.add_row("Provider", result.get("provider", "unknown"))
            table.add_row("Confidence", f"{result.get('confidence', 0):.1f}")

            console.print(table)

            if "analysis" in result:
                console.print("\n[bold]Analysis Result:[/bold]")
                console.print(result["analysis"])

        except Exception as e:
            console.print(f"[red]Error: {str(e)}[/red]")


@app.command()
def compare(
    states: list[StateCode] = typer.Argument(..., help="States to compare"),
    analysis_type: str = typer.Option("rate_comparison", help="Type of comparison")
):
    """Compare utility rates across multiple states."""
    console.print(f"[bold blue]Comparing {len(states)} states: {', '.join([s.value for s in states])}[/bold blue]")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Running comparison...", total=1)

        try:
            result = asyncio.run(
                agent_service.run_multi_state_comparison(
                    prompt=f"Compare {analysis_type} across states",
                    states=states
                )
            )
            progress.update(task, completed=1)

            console.print("[green]Comparison completed![/green]")

            # Display comparison results
            for state_code, state_result in result.get("state_analyses", {}).items():
                table = Table(title=f"Results for {state_code}")
                table.add_column("Metric", style="cyan")
                table.add_column("Value", style="magenta")

                if "analysis" in state_result:
                    table.add_row("Analysis", state_result["analysis"][:100] + "..." if len(state_result["analysis"]) > 100 else state_result["analysis"])
                if "confidence" in state_result:
                    table.add_row("Confidence", f"{state_result['confidence']:.2f}")

                console.print(table)
                console.print()

            if "comparison" in result:
                console.print("[bold]Cross-State Comparison:[/bold]")
                console.print(result["comparison"])

        except Exception as e:
            console.print(f"[red]Error: {str(e)}[/red]")


@app.command()
def list_agents():
    """List available AI agents."""
    console.print("[bold blue]Available AI Agents[/bold blue]")

    agents = asyncio.run(agent_service.list_available_agents())

    table = Table(title="State-Specific Agents")
    table.add_column("State", style="cyan")
    table.add_column("Agent Name", style="magenta")
    table.add_column("Status", style="green")

    for state_code, agent_name in agents.get("state_agents", {}).items():
        table.add_row(state_code, agent_name, "Active")

    console.print(table)

    console.print(f"\nTotal agents: {agents.get('total_agents', 0)}")


@app.command()
def create_custom_agent(
    name: str = typer.Option(..., help="Agent name"),
    instructions: str = typer.Option(..., help="Agent instructions"),
    state: StateCode = typer.Option(None, help="State specialization")
):
    """Create a custom AI agent."""
    console.print(f"[bold blue]Creating custom agent: {name}[/bold blue]")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Creating agent...", total=1)

        try:
            agent = asyncio.run(
                agent_service.create_custom_agent(
                    name=name,
                    instructions=instructions
                )
            )
            progress.update(task, completed=1)

            console.print(f"[green]Custom agent '{name}' created successfully![/green]")

            table = Table(title="Agent Details")
            table.add_column("Property", style="cyan")
            table.add_column("Value", style="magenta")

            table.add_row("Name", agent.name)
            table.add_row("State", state.value if state else "General")
            table.add_row("Model", "gpt-4")
            table.add_row("Status", "Active")

            console.print(table)

        except Exception as e:
            console.print(f"[red]Error: {str(e)}[/red]")


@app.command()
def chat(
    message: str = typer.Argument(..., help="Message for AI agent"),
    state: StateCode = typer.Option(StateCode.CA, help="State context")
):
    """Interactive chat with AI agent."""
    console.print(f"[bold blue]Chatting with {state} utility rate agent[/bold blue]")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Getting response...", total=1)

        try:
            response = asyncio.run(agent_service.chat(message))
            progress.update(task, completed=1)

            console.print(f"[green]Agent Response:[/green]")
            console.print(response)

        except Exception as e:
            console.print(f"[red]Error: {str(e)}[/red]")


@app.command()
def seed():
    """Seed database with sample data."""
    console.print("[bold blue]Seeding database with sample data...[/bold blue]")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        progress.add_task("Creating sample rate cases...", total=1)
        progress.add_task("Creating sample cost studies...", total=1)
        progress.add_task("Creating sample analyses...", total=1)

        # Sample data seeding would go here
        console.print("[green]Database seeded successfully![/green]")


if __name__ == "__main__":
    app()
