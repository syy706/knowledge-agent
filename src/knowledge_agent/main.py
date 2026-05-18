import logging
import sys
from pathlib import Path

from dotenv import load_dotenv

# Load .env before importing config
load_dotenv(override=True)

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from knowledge_agent.agents.graph import build_graph
from knowledge_agent.agents.state import AgentState
from knowledge_agent.config import KNOWLEDGE_BASE_PATH
from knowledge_agent.llm.factory import create_provider
from knowledge_agent.storage.database import Database
from knowledge_agent.storage.markdown import MarkdownStore

app = typer.Typer(help="Knowledge Agent - CLI knowledge management")
console = Console()
logger = logging.getLogger("knowledge_agent")


def setup_logging(verbose: bool = False):
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
        handlers=[
            logging.StreamHandler(sys.stderr),
            logging.FileHandler("knowledge-agent.log", encoding="utf-8"),
        ],
    )


@app.command()
def chat(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable debug logging"),
):
    """Start interactive chat session."""
    setup_logging(verbose)

    try:
        llm = create_provider()
    except Exception as e:
        logger.error(f"Failed to create LLM provider: {e}")
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)

    db_path = str(Path(KNOWLEDGE_BASE_PATH) / "knowledge.db")
    Path(KNOWLEDGE_BASE_PATH).mkdir(parents=True, exist_ok=True)
    db = Database(db_path)
    store = MarkdownStore(KNOWLEDGE_BASE_PATH)
    graph = build_graph(llm, db, store)

    console.print(Panel("Knowledge Agent started", style="bold green"))
    console.print("Enter learning goals, questions, or 'quit' to exit.\n")

    messages = []
    while True:
        try:
            user_input = console.input("[bold blue]> [/bold blue]")
        except (EOFError, KeyboardInterrupt):
            break

        if not user_input.strip():
            continue
        if user_input.strip() in ("exit", "quit"):
            break

        messages.append({"role": "user", "content": user_input})
        logger.info(f"User input: {user_input[:100]}")

        try:
            with console.status("Thinking..."):
                result = graph.invoke(AgentState(messages=list(messages)))
        except Exception as e:
            logger.error(f"Error during processing: {e}", exc_info=True)
            console.print(f"\n[red]Error: {e}[/red]\n")
            continue

        messages.append({"role": "assistant", "content": result["response"]})
        console.print()
        console.print(Markdown(result["response"]))
        console.print()

    console.print("\nGoodbye!", style="bold yellow")
    db.close()


@app.command()
def plan(
    goal: str = typer.Argument(help="Learning goal"),
):
    """Create a learning plan."""
    llm = create_provider()
    db_path = str(Path(KNOWLEDGE_BASE_PATH) / "knowledge.db")
    Path(KNOWLEDGE_BASE_PATH).mkdir(parents=True, exist_ok=True)
    db = Database(db_path)
    store = MarkdownStore(KNOWLEDGE_BASE_PATH)

    from knowledge_agent.agents.planner import generate_plan

    with console.status("Generating plan..."):
        plan_id = generate_plan(llm, db, store, goal)

    console.print(f"[bold green]Plan created![/bold green] Plan #{plan_id}")
    plan_obj = db.get_plan(plan_id)
    steps = db.get_steps(plan_id)

    md = f"# {plan_obj.goal}\n\n"
    for i, step in enumerate(steps, 1):
        md += f"{i}. **{step.title}** - {step.description}\n"

    console.print(Markdown(md))
    db.close()


@app.command()
def progress():
    """Show learning progress."""
    db_path = str(Path(KNOWLEDGE_BASE_PATH) / "knowledge.db")
    if not Path(db_path).exists():
        console.print("[yellow]No learning records yet.[/yellow]")
        return

    db = Database(db_path)
    from knowledge_agent.agents.query import build_progress_report

    report = build_progress_report(db)
    console.print(Markdown(report))
    db.close()


if __name__ == "__main__":
    app()
