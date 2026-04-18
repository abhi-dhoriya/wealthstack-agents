"""
Wealthstack Multi-Agent System — CLI Entry Point

Usage:
    python main.py

The Orchestrator will greet you and route your requests to the appropriate agent.
Type 'exit' or 'quit' to end the session.
Type 'status' to see current session state.
Type 'help' to see what each agent can do.
"""

import sys
import uuid
from langchain_core.messages import HumanMessage
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table
from rich import box

from config import OPENAI_API_KEY, get_tool_capabilities, THREAD_ID
from state import WealthStackState, SiteContext, AgentArtifacts
from graph import build_graph

console = Console()

HELP_TEXT = """
## Available Agents

| Agent | Trigger keywords |
|-------|-----------------|
| 🔍 **SEO Agent** | keyword research, technical audit, competitor gap, schema, featured snippets |
| 📅 **Content Strategy Agent** | content calendar, topic clusters, pillar pages, content plan |
| ✍️ **Content Writer Agent** | write article, draft post, content brief, outline |
| ⚖️ **Compliance Agent** | compliance check, screen content, disclaimer, FINRA, SEC |
| 📊 **Analytics Agent** | traffic report, KPI, analytics, Search Console, performance |
| 🔗 **Authority Agent** | backlinks, HARO, guest post, domain rating, link building |
| 💰 **Monetization Agent** | affiliate, lead magnet, email sequence, revenue, monetize |

Type your request naturally — the Orchestrator routes automatically.
"""

BANNER = """
╔══════════════════════════════════════════════════════════╗
║     🏦  WEALTHSTACK.US — AI Growth Agent System          ║
║     Orchestrator + 7 Specialized Agents                  ║
║     Powered by LangGraph + OpenAI GPT-4o                 ║
╚══════════════════════════════════════════════════════════╝
"""


def print_banner():
    console.print(BANNER, style="bold cyan")


def print_agent_message(content: str, agent_name: str = "Orchestrator"):
    icons = {
        "Orchestrator": "🎯",
        "seo_agent": "🔍",
        "content_strategy_agent": "📅",
        "content_writer_agent": "✍️",
        "compliance_agent": "⚖️",
        "analytics_agent": "📊",
        "authority_agent": "🔗",
        "monetization_agent": "💰",
    }
    icon = icons.get(agent_name, "🤖")
    label = agent_name.replace("_", " ").title()
    console.print(
        Panel(
            Markdown(content),
            title=f"{icon} {label}",
            border_style="blue",
            padding=(1, 2),
        )
    )


def print_status(state: WealthStackState):
    table = Table(title="Session Status", box=box.ROUNDED, border_style="dim")
    table.add_column("Field", style="cyan")
    table.add_column("Value", style="white")

    table.add_row("Site", state.context.site_url)
    table.add_row("Phase", state.context.current_phase)
    table.add_row("Iterations used", f"{state.iteration_count}/10")
    table.add_row("Agents called", ", ".join(set(state.route_history)) or "none")
    table.add_row("Compliance status", state.compliance_status)
    table.add_row("Pending human review", "🔴 YES" if state.pending_human_review else "🟢 No")

    caps = state.tool_capabilities
    live_tools = [k for k, v in caps.items() if v]
    mock_tools = [k for k, v in caps.items() if not v]
    table.add_row("Live API tools", ", ".join(live_tools) or "none")
    table.add_row("Mock/stub tools", ", ".join(mock_tools))

    console.print(table)


def check_env():
    if not OPENAI_API_KEY or OPENAI_API_KEY == "sk-...":
        console.print(
            "[bold red]❌ OPENAI_API_KEY not set.[/bold red]\n"
            "Copy .env.example → .env and add your key.\n"
            "   cp .env.example .env"
        )
        sys.exit(1)


def get_last_ai_message(state_snapshot) -> str | None:
    """Extract the most recent AI message from state."""
    messages = state_snapshot.get("messages", [])
    for msg in reversed(messages):
        if hasattr(msg, "name") and msg.name in (
            "seo_agent", "content_strategy_agent", "content_writer_agent",
            "compliance_agent", "analytics_agent", "authority_agent", "monetization_agent"
        ):
            return msg.content, msg.name
        if msg.__class__.__name__ == "AIMessage" and msg.content:
            return msg.content, "Orchestrator"
    return None, None


def main():
    check_env()
    print_banner()

    console.print("Building agent graph...", style="dim")
    graph, _ = build_graph()

    # Session config — thread_id enables memory persistence across turns
    thread_id = THREAD_ID or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    # Initial state
    initial_state = WealthStackState(
        messages=[],
        context=SiteContext(),
        artifacts=AgentArtifacts(),
        tool_capabilities=get_tool_capabilities(),
    )

    console.print(
        f"\n[green]✅ System ready.[/green] Thread ID: [dim]{thread_id}[/dim]\n"
        "Type [bold]help[/bold] to see agents, [bold]status[/bold] for session info, "
        "[bold]exit[/bold] to quit.\n"
    )

    current_state = initial_state

    while True:
        try:
            user_input = console.input("[bold yellow]You → [/bold yellow]").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Session ended.[/dim]")
            break

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit", "bye"):
            console.print("\n[cyan]Session ended. Your progress has been saved.[/cyan]")
            break

        if user_input.lower() == "help":
            console.print(Markdown(HELP_TEXT))
            continue

        if user_input.lower() == "status":
            print_status(current_state)
            continue

        # Stream through the graph
        console.print("\n[dim]Processing...[/dim]")

        try:
            # Add user message to state and invoke
            result = graph.invoke(
                {"messages": [HumanMessage(content=user_input)]},
                config=config,
            )

            # Update local state reference
            current_state = WealthStackState(**{
                k: result[k] for k in WealthStackState.model_fields if k in result
            }) if result else current_state

            # Display all new AI messages
            messages = result.get("messages", [])
            displayed = set()

            for msg in messages:
                msg_id = getattr(msg, "id", None) or id(msg)
                if msg_id in displayed:
                    continue
                displayed.add(msg_id)

                if msg.__class__.__name__ == "AIMessage" and msg.content:
                    agent_name = getattr(msg, "name", "Orchestrator") or "Orchestrator"
                    print_agent_message(msg.content, agent_name)

        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            import traceback
            console.print(f"[dim]{traceback.format_exc()}[/dim]")

        console.print()  # spacing


if __name__ == "__main__":
    main()
