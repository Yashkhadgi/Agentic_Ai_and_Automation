"""
cli.py — Beautiful CLI client for the AI Customer Support Platform.

Uses `rich` for stunning terminal UI and `requests` to talk to the Flask API.

Usage:
    python3 cli.py

The server (run.py) must be running on http://127.0.0.1:8000
"""

import sys
import requests
from typing import List
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.markdown import Markdown
from rich.columns import Columns
from rich.text import Text
from rich.rule import Rule
from rich import box
from rich.live import Live
from rich.spinner import Spinner
import time

# ── Config ────────────────────────────────────────────────────────────────────
API_BASE = "http://127.0.0.1:8000"
console = Console()

# Session state
session = {
    "token": None,
    "user": None,
}


# ══════════════════════════════════════════════════════════════════════════════
# API HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def api(method: str, path: str, data: dict = None, params: dict = None) -> dict:
    """Make an API call. Returns parsed JSON or an error dict."""
    url = f"{API_BASE}{path}"
    headers = {"Content-Type": "application/json"}
    if session["token"]:
        headers["Authorization"] = f"Bearer {session['token']}"

    try:
        resp = getattr(requests, method)(url, json=data, params=params, headers=headers, timeout=30)
        return resp.json()
    except requests.exceptions.ConnectionError:
        return {"error": "❌ Cannot connect to server. Is `python3 run.py` running?"}
    except Exception as e:
        return {"error": str(e)}


def thinking(message: str = "AI is thinking"):
    """Show an animated spinner while waiting."""
    return console.status(f"[bold cyan]{message}...[/bold cyan]", spinner="dots")


# ══════════════════════════════════════════════════════════════════════════════
# UI COMPONENTS
# ══════════════════════════════════════════════════════════════════════════════

def clear():
    console.clear()


def banner():
    """Print the main app banner."""
    console.print()
    console.print(Panel.fit(
        "[bold cyan]🤖  AI Customer Support Platform[/bold cyan]\n"
        "[dim]Powered by Groq · Llama 3.1 8B Instant[/dim]",
        border_style="cyan",
        padding=(1, 4),
    ))
    console.print()


def role_badge(role: str) -> str:
    colors = {
        "customer": "green",
        "support_agent": "yellow",
        "admin": "red",
    }
    labels = {
        "customer": "👤 Customer",
        "support_agent": "🎧 Support Agent",
        "admin": "⚙️  Admin",
    }
    color = colors.get(role, "white")
    label = labels.get(role, role)
    return f"[bold {color}]{label}[/bold {color}]"


def status_color(status: str) -> str:
    colors = {
        "open": "bright_red",
        "in_progress": "yellow",
        "resolved": "green",
        "closed": "dim",
    }
    return f"[{colors.get(status, 'white')}]{status}[/{colors.get(status, 'white')}]"


def priority_color(priority: str) -> str:
    colors = {
        "low": "dim",
        "medium": "cyan",
        "high": "yellow",
        "urgent": "bold red",
    }
    return f"[{colors.get(priority, 'white')}]{priority}[/{colors.get(priority, 'white')}]"


def print_error(msg: str):
    console.print(f"\n[bold red]✗  {msg}[/bold red]\n")


def print_success(msg: str):
    console.print(f"\n[bold green]✓  {msg}[/bold green]\n")


def print_info(msg: str):
    console.print(f"\n[bold cyan]ℹ  {msg}[/bold cyan]\n")


def menu_choice(title: str, options: List[str]) -> str:
    """Display a numbered menu and return the chosen key."""
    console.print(Panel(title, style="bold blue", padding=(0, 2)))
    for i, opt in enumerate(options, 1):
        console.print(f"  [cyan]{i}[/cyan]  {opt}")
    console.print()

    while True:
        choice = Prompt.ask("[bold]Enter choice[/bold]", console=console)
        if choice.isdigit() and 1 <= int(choice) <= len(options):
            return options[int(choice) - 1]
        print_error(f"Enter a number between 1 and {len(options)}")


def render_ai_response(response: str, agent_type: str):
    """Render the AI response nicely."""
    agent_names = {
        "customer_support": "🤖 Customer Support Agent",
        "support_assistant": "🔧 Support Assistant",
        "admin_assistant": "⚙️  Admin Assistant",
    }
    name = agent_names.get(agent_type, "🤖 AI Agent")
    console.print()
    console.print(Panel(
        Markdown(response),
        title=f"[bold cyan]{name}[/bold cyan]",
        border_style="cyan",
        padding=(1, 2),
    ))
    console.print()


def render_tickets_table(tickets: List, title: str = "Tickets"):
    """Render a list of tickets as a rich table."""
    if not tickets:
        print_info("No tickets found.")
        return

    table = Table(
        title=title,
        box=box.ROUNDED,
        border_style="cyan",
        header_style="bold cyan",
        show_lines=True,
    )
    table.add_column("#", style="dim", width=5)
    table.add_column("Subject", style="bold white", max_width=35)
    table.add_column("Status", width=12)
    table.add_column("Priority", width=10)
    table.add_column("Category", width=12)
    table.add_column("Created", width=20)

    for t in tickets:
        table.add_row(
            str(t["id"]),
            t["subject"],
            status_color(t["status"]),
            priority_color(t["priority"]),
            t.get("category") or "—",
            t["created_at"][:10],
        )

    console.print(table)
    console.print()


def render_ticket_detail(ticket: dict):
    """Show full detail of a single ticket."""
    console.print(Panel(
        f"[bold white]Subject:[/bold white] {ticket['subject']}\n\n"
        f"[bold white]Description:[/bold white]\n{ticket['description']}\n\n"
        f"[bold white]Status:[/bold white]   {status_color(ticket['status'])}\n"
        f"[bold white]Priority:[/bold white]  {priority_color(ticket['priority'])}\n"
        f"[bold white]Category:[/bold white]  {ticket.get('category') or '—'}\n"
        f"[bold white]Created:[/bold white]   {ticket['created_at'][:19].replace('T', ' ')}\n"
        + (f"\n[bold white]AI Summary:[/bold white]\n[italic dim]{ticket['ai_summary']}[/italic dim]\n" if ticket.get("ai_summary") else "")
        + (f"\n[bold white]AI Suggested Reply:[/bold white]\n[italic dim]{ticket['ai_suggested_reply']}[/italic dim]\n" if ticket.get("ai_suggested_reply") else ""),
        title=f"[bold cyan]Ticket #{ticket['id']}[/bold cyan]",
        border_style="blue",
        padding=(1, 2),
    ))
    console.print()


# ══════════════════════════════════════════════════════════════════════════════
# AUTH SCREENS
# ══════════════════════════════════════════════════════════════════════════════

def auth_screen():
    """Login or Register screen. Sets session on success."""
    clear()
    banner()

    choice = menu_choice("Welcome! What would you like to do?", [
        "🔐  Login",
        "📝  Register new account",
        "🚪  Exit",
    ])

    if "Login" in choice:
        do_login()
    elif "Register" in choice:
        do_register()
    else:
        console.print("\n[dim]Goodbye! 👋[/dim]\n")
        sys.exit(0)


def do_login():
    console.print()
    console.print(Rule("[bold cyan]Login[/bold cyan]"))
    email = Prompt.ask("[bold]Email[/bold]")
    password = Prompt.ask("[bold]Password[/bold]", password=True)

    with thinking("Logging in"):
        result = api("post", "/api/auth/login", {"email": email, "password": password})

    if "error" in result:
        print_error(result["error"])
        Prompt.ask("[dim]Press Enter to try again[/dim]")
        return

    session["token"] = result["token"]
    session["user"] = result["user"]
    print_success(f"Welcome back, {result['user']['name']}!")
    time.sleep(0.8)


def do_register():
    console.print()
    console.print(Rule("[bold cyan]Create Account[/bold cyan]"))
    name = Prompt.ask("[bold]Full Name[/bold]")
    email = Prompt.ask("[bold]Email[/bold]")
    password = Prompt.ask("[bold]Password[/bold]", password=True)

    role_choice = menu_choice("Select your role:", [
        "👤  Customer (submit and track tickets)",
        "🎧  Support Agent (manage and resolve tickets)",
        "⚙️   Admin (full access + analytics)",
    ])
    role_map = {
        "👤  Customer (submit and track tickets)": "customer",
        "🎧  Support Agent (manage and resolve tickets)": "support_agent",
        "⚙️   Admin (full access + analytics)": "admin",
    }
    role = role_map[role_choice]

    with thinking("Creating account"):
        result = api("post", "/api/auth/register", {
            "name": name, "email": email, "password": password, "role": role
        })

    if "error" in result:
        print_error(result["error"])
        Prompt.ask("[dim]Press Enter to try again[/dim]")
        return

    session["token"] = result["token"]
    session["user"] = result["user"]
    print_success(f"Account created! Welcome, {name}!")
    time.sleep(0.8)


# ══════════════════════════════════════════════════════════════════════════════
# SHARED: AI CHAT
# ══════════════════════════════════════════════════════════════════════════════

def chat_session():
    """Interactive chat loop with the AI agent for the current role."""
    clear()
    user = session["user"]
    agent_map = {
        "customer": "customer_support",
        "support_agent": "support_assistant",
        "admin": "admin_assistant",
    }
    agent_type = agent_map[user["role"]]
    agent_names = {
        "customer_support": "Customer Support Agent",
        "support_assistant": "Support Assistant",
        "admin_assistant": "Admin Assistant",
    }

    console.print(Panel(
        f"Chatting with [bold cyan]{agent_names[agent_type]}[/bold cyan]\n"
        f"[dim]Type [bold]exit[/bold] or [bold]quit[/bold] to go back to the menu[/dim]",
        border_style="cyan",
        padding=(0, 2),
    ))
    console.print()

    while True:
        try:
            user_input = Prompt.ask(f"[bold green]You[/bold green]")
        except (KeyboardInterrupt, EOFError):
            break

        if user_input.strip().lower() in ("exit", "quit", "back", ""):
            break

        with thinking("AI is thinking"):
            result = api("post", "/api/chat", {"message": user_input})

        if "error" in result:
            print_error(result["error"])
            continue

        render_ai_response(result["response"], result["agent_type"])


# ══════════════════════════════════════════════════════════════════════════════
# CUSTOMER DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

def customer_dashboard():
    while True:
        clear()
        banner()
        user = session["user"]
        console.print(f"  Logged in as: {role_badge(user['role'])}  [dim]{user['name']} · {user['email']}[/dim]")
        console.print()

        choice = menu_choice("Customer Dashboard", [
            "💬  Chat with AI Support",
            "📋  View My Tickets",
            "➕  Create New Ticket",
            "🔍  View Ticket Details",
            "🕓  Chat History",
            "🚪  Logout",
        ])

        if "Chat with AI" in choice:
            chat_session()
        elif "View My Tickets" in choice:
            customer_view_tickets()
        elif "Create New Ticket" in choice:
            customer_create_ticket()
        elif "View Ticket Details" in choice:
            customer_ticket_detail()
        elif "Chat History" in choice:
            view_chat_history()
        elif "Logout" in choice:
            do_logout()
            break


def customer_view_tickets():
    with thinking("Loading your tickets"):
        result = api("get", "/api/tickets")
    if "error" in result:
        print_error(result["error"])
    else:
        render_tickets_table(result.get("tickets", []), "My Tickets")
    Prompt.ask("[dim]Press Enter to continue[/dim]")


def customer_create_ticket():
    console.print()
    console.print(Rule("[bold cyan]Create New Ticket[/bold cyan]"))
    subject = Prompt.ask("[bold]Subject[/bold]")
    console.print("[bold]Description[/bold] (describe your issue in detail):")
    description = Prompt.ask("")

    priority = menu_choice("Priority:", ["🟢  low", "🔵  medium", "🟡  high", "🔴  urgent"])
    priority_val = priority.split("  ")[1]

    category = Prompt.ask("[bold]Category[/bold] (billing/technical/account/other)", default="general")

    with thinking("Creating ticket"):
        result = api("post", "/api/tickets", {
            "subject": subject,
            "description": description,
            "priority": priority_val,
            "category": category,
        })

    if "error" in result:
        print_error(result["error"])
    else:
        print_success(f"Ticket #{result['ticket']['id']} created successfully!")
        render_ticket_detail(result["ticket"])

    Prompt.ask("[dim]Press Enter to continue[/dim]")


def customer_ticket_detail():
    ticket_id = Prompt.ask("[bold]Enter Ticket ID[/bold]")
    if not ticket_id.isdigit():
        print_error("Invalid ticket ID.")
        return

    with thinking("Fetching ticket"):
        result = api("get", f"/api/tickets/{ticket_id}")

    if "error" in result:
        print_error(result["error"])
    else:
        render_ticket_detail(result["ticket"])

    Prompt.ask("[dim]Press Enter to continue[/dim]")


# ══════════════════════════════════════════════════════════════════════════════
# SUPPORT AGENT DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

def agent_dashboard():
    while True:
        clear()
        banner()
        user = session["user"]
        console.print(f"  Logged in as: {role_badge(user['role'])}  [dim]{user['name']} · {user['email']}[/dim]")
        console.print()

        choice = menu_choice("Support Agent Dashboard", [
            "💬  Chat with Support Assistant AI",
            "📋  View All Tickets",
            "🔍  View Ticket Details",
            "✏️   Update Ticket Status",
            "🧠  AI — Summarize a Ticket",
            "✉️   AI — Generate Reply for Ticket",
            "🕓  Chat History",
            "🚪  Logout",
        ])

        if "Chat with Support" in choice:
            chat_session()
        elif "View All Tickets" in choice:
            agent_view_tickets()
        elif "View Ticket Details" in choice:
            view_ticket_detail_any()
        elif "Update Ticket Status" in choice:
            agent_update_status()
        elif "Summarize" in choice:
            agent_summarize_ticket()
        elif "Generate Reply" in choice:
            agent_generate_reply()
        elif "Chat History" in choice:
            view_chat_history()
        elif "Logout" in choice:
            do_logout()
            break


def agent_view_tickets():
    console.print()
    status_filter = Prompt.ask(
        "[bold]Filter by status[/bold]",
        default="all",
        choices=["all", "open", "in_progress", "resolved", "closed"],
    )
    params = {} if status_filter == "all" else {"status": status_filter}

    with thinking("Loading tickets"):
        result = api("get", "/api/tickets", params=params)

    if "error" in result:
        print_error(result["error"])
    else:
        render_tickets_table(result.get("tickets", []), f"All Tickets ({result.get('count', 0)} total)")

    Prompt.ask("[dim]Press Enter to continue[/dim]")


def agent_update_status():
    ticket_id = Prompt.ask("[bold]Enter Ticket ID to update[/bold]")
    if not ticket_id.isdigit():
        print_error("Invalid ID.")
        return

    status = menu_choice("New Status:", [
        "open", "in_progress", "resolved", "closed"
    ])

    with thinking("Updating ticket"):
        result = api("put", f"/api/tickets/{ticket_id}", {"status": status})

    if "error" in result:
        print_error(result["error"])
    else:
        print_success(f"Ticket #{ticket_id} status updated to: {status}")
        render_ticket_detail(result["ticket"])

    Prompt.ask("[dim]Press Enter to continue[/dim]")


def agent_summarize_ticket():
    ticket_id = Prompt.ask("[bold]Enter Ticket ID to summarize[/bold]")
    if not ticket_id.isdigit():
        print_error("Invalid ID.")
        return

    with thinking("AI is summarizing ticket"):
        result = api("post", f"/api/chat/summarize/{ticket_id}")

    if "error" in result:
        print_error(result["error"])
    else:
        console.print()
        console.print(Panel(
            Markdown(result["summary"]),
            title=f"[bold cyan]🧠 AI Summary — Ticket #{result['ticket_id']}[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        ))

    Prompt.ask("[dim]Press Enter to continue[/dim]")


def agent_generate_reply():
    ticket_id = Prompt.ask("[bold]Enter Ticket ID[/bold]")
    if not ticket_id.isdigit():
        print_error("Invalid ID.")
        return

    with thinking("AI is drafting a reply"):
        result = api("post", f"/api/chat/reply/{ticket_id}")

    if "error" in result:
        print_error(result["error"])
    else:
        console.print()
        console.print(Panel(
            Markdown(result["suggested_reply"]),
            title=f"[bold cyan]✉️  AI Suggested Reply — Ticket #{result['ticket_id']}[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        ))

    Prompt.ask("[dim]Press Enter to continue[/dim]")


# ══════════════════════════════════════════════════════════════════════════════
# ADMIN DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

def admin_dashboard():
    while True:
        clear()
        banner()
        user = session["user"]
        console.print(f"  Logged in as: {role_badge(user['role'])}  [dim]{user['name']} · {user['email']}[/dim]")
        console.print()

        choice = menu_choice("Admin Dashboard", [
            "💬  Chat with Admin Assistant AI",
            "📊  View Full Analytics",
            "🎫  View All Tickets",
            "🔍  View Ticket Details",
            "✏️   Update Ticket Status",
            "🗑️   Delete a Ticket",
            "👥  View All Users",
            "🧠  AI — Summarize a Ticket",
            "✉️   AI — Generate Reply for Ticket",
            "🕓  Chat History",
            "🚪  Logout",
        ])

        if "Chat with Admin" in choice:
            chat_session()
        elif "Full Analytics" in choice:
            admin_analytics()
        elif "View All Tickets" in choice:
            agent_view_tickets()
        elif "View Ticket Details" in choice:
            view_ticket_detail_any()
        elif "Update Ticket Status" in choice:
            agent_update_status()
        elif "Delete a Ticket" in choice:
            admin_delete_ticket()
        elif "View All Users" in choice:
            admin_view_users()
        elif "Summarize" in choice:
            agent_summarize_ticket()
        elif "Generate Reply" in choice:
            agent_generate_reply()
        elif "Chat History" in choice:
            view_chat_history()
        elif "Logout" in choice:
            do_logout()
            break


def admin_analytics():
    with thinking("Loading analytics"):
        result = api("get", "/api/admin/analytics")

    if "error" in result:
        print_error(result["error"])
        Prompt.ask("[dim]Press Enter[/dim]")
        return

    clear()
    console.print(Panel("[bold cyan]📊 Platform Analytics[/bold cyan]", border_style="cyan"))
    console.print()

    # Ticket stats
    ticket_stats = result.get("tickets", {})
    ticket_table = Table(title="Tickets by Status", box=box.SIMPLE_HEAVY, header_style="bold cyan")
    ticket_table.add_column("Status", style="bold")
    ticket_table.add_column("Count", justify="right")
    for status, count in ticket_stats.get("by_status", {}).items():
        ticket_table.add_row(status_color(status), str(count))
    ticket_table.add_row("[bold]TOTAL[/bold]", f"[bold]{ticket_stats.get('total_tickets', 0)}[/bold]")

    priority_table = Table(title="Tickets by Priority", box=box.SIMPLE_HEAVY, header_style="bold cyan")
    priority_table.add_column("Priority", style="bold")
    priority_table.add_column("Count", justify="right")
    for priority, count in ticket_stats.get("by_priority", {}).items():
        priority_table.add_row(priority_color(priority), str(count))

    console.print(Columns([ticket_table, priority_table], equal=True))
    console.print()

    # User stats
    user_stats = result.get("users", {})
    user_table = Table(title="Users by Role", box=box.SIMPLE_HEAVY, header_style="bold yellow")
    user_table.add_column("Role", style="bold")
    user_table.add_column("Count", justify="right")
    for role, count in user_stats.get("by_role", {}).items():
        user_table.add_row(role_badge(role), str(count))
    user_table.add_row("[bold]TOTAL[/bold]", f"[bold]{user_stats.get('total_users', 0)}[/bold]")

    # AI usage stats
    ai_stats = result.get("ai_agents", {})
    ai_table = Table(title="AI Agent Usage", box=box.SIMPLE_HEAVY, header_style="bold green")
    ai_table.add_column("Agent", style="bold")
    ai_table.add_column("Messages", justify="right")
    for agent, count in ai_stats.get("by_agent", {}).items():
        ai_table.add_row(agent.replace("_", " ").title(), str(count))
    ai_table.add_row("[bold]TOTAL[/bold]", f"[bold]{ai_stats.get('total_messages', 0)}[/bold]")

    console.print(Columns([user_table, ai_table], equal=True))
    console.print()

    # Recent tickets
    recent = result.get("recent_tickets", [])
    if recent:
        render_tickets_table(recent[:5], "🕐 5 Most Recent Tickets")

    Prompt.ask("[dim]Press Enter to go back[/dim]")


def admin_view_users():
    console.print()
    role_filter = Prompt.ask(
        "[bold]Filter by role[/bold]",
        default="all",
        choices=["all", "customer", "support_agent", "admin"],
    )
    params = {} if role_filter == "all" else {"role": role_filter}

    with thinking("Loading users"):
        result = api("get", "/api/admin/users", params=params)

    if "error" in result:
        print_error(result["error"])
        Prompt.ask("[dim]Press Enter[/dim]")
        return

    users = result.get("users", [])
    table = Table(
        title=f"All Users ({result.get('count', 0)} total)",
        box=box.ROUNDED,
        border_style="yellow",
        header_style="bold yellow",
    )
    table.add_column("ID", width=5)
    table.add_column("Name", style="bold white")
    table.add_column("Email", style="dim")
    table.add_column("Role", width=18)
    table.add_column("Joined", width=12)

    for u in users:
        table.add_row(
            str(u["id"]),
            u["name"],
            u["email"],
            role_badge(u["role"]),
            u["created_at"][:10],
        )

    console.print(table)
    console.print()
    Prompt.ask("[dim]Press Enter to continue[/dim]")


def admin_delete_ticket():
    ticket_id = Prompt.ask("[bold]Enter Ticket ID to delete[/bold]")
    if not ticket_id.isdigit():
        print_error("Invalid ID.")
        return

    if not Confirm.ask(f"[bold red]⚠️  Are you sure you want to delete Ticket #{ticket_id}?[/bold red]"):
        print_info("Cancelled.")
        return

    with thinking("Deleting ticket"):
        result = api("delete", f"/api/tickets/{ticket_id}")

    if "error" in result:
        print_error(result["error"])
    else:
        print_success(result.get("message", "Ticket deleted."))

    Prompt.ask("[dim]Press Enter to continue[/dim]")


# ══════════════════════════════════════════════════════════════════════════════
# SHARED HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def view_ticket_detail_any():
    ticket_id = Prompt.ask("[bold]Enter Ticket ID[/bold]")
    if not ticket_id.isdigit():
        print_error("Invalid ID.")
        return

    with thinking("Fetching ticket"):
        result = api("get", f"/api/tickets/{ticket_id}")

    if "error" in result:
        print_error(result["error"])
    else:
        render_ticket_detail(result["ticket"])

    Prompt.ask("[dim]Press Enter to continue[/dim]")


def view_chat_history():
    with thinking("Loading chat history"):
        result = api("get", "/api/chat/history")

    if "error" in result:
        print_error(result["error"])
        Prompt.ask("[dim]Press Enter[/dim]")
        return

    messages = result.get("history", [])
    if not messages:
        print_info("No chat history yet.")
        Prompt.ask("[dim]Press Enter[/dim]")
        return

    console.print()
    console.print(Panel(
        f"[bold cyan]Chat History[/bold cyan]  [dim]({len(messages)} messages)[/dim]",
        border_style="cyan"
    ))
    console.print()

    for msg in messages:
        if msg["role"] == "user":
            console.print(f"  [bold green]You:[/bold green] {msg['content']}")
        else:
            console.print(Panel(
                msg["content"],
                title="[cyan]🤖 AI[/cyan]",
                border_style="dim",
                padding=(0, 1),
            ))
        console.print()

    if Confirm.ask("[bold red]Clear chat history?[/bold red]", default=False):
        api("delete", "/api/chat/history")
        print_success("Chat history cleared.")

    Prompt.ask("[dim]Press Enter to continue[/dim]")


def do_logout():
    session["token"] = None
    session["user"] = None
    print_success("Logged out successfully.")
    time.sleep(0.5)


# ══════════════════════════════════════════════════════════════════════════════
# MAIN LOOP
# ══════════════════════════════════════════════════════════════════════════════

def main():
    try:
        while True:
            # Not logged in → show auth screen
            if not session["token"]:
                auth_screen()
                if not session["token"]:
                    continue

            # Logged in → route to correct dashboard
            role = session["user"]["role"]
            if role == "customer":
                customer_dashboard()
            elif role == "support_agent":
                agent_dashboard()
            elif role == "admin":
                admin_dashboard()
            else:
                print_error(f"Unknown role: {role}")
                do_logout()

    except KeyboardInterrupt:
        console.print("\n\n[dim]Goodbye! 👋[/dim]\n")
        sys.exit(0)


if __name__ == "__main__":
    main()
