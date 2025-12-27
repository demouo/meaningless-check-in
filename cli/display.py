from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from typing import Dict, Any, List
from datetime import datetime

console = Console()


def format_datetime(dt_str: str) -> str:
    """Format datetime string"""
    if not dt_str or dt_str == "Never":
        return "Never"
    try:
        dt = datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
        return dt.strftime("%Y-%m-%d %H:%M")
    except:
        return dt_str


def display_success(message: str):
    """Display success message"""
    console.print(f"✓ {message}", style="bold green")


def display_error(message: str):
    """Display error message"""
    console.print(f"✗ {message}", style="bold red")


def display_info(message: str):
    """Display info message"""
    console.print(f"  {message}", style="cyan")


def display_checkin_result(result: Dict[Any, Any]):
    """Display check-in result"""
    if result.get("success"):
        display_success("Check-in successful!")
        display_info(f"Score earned: +{result.get('score_earned', 0)}")
        display_info(f"Total score: {result.get('total_score', 0)}")
        display_info(f"Time: {format_datetime(result.get('checkin_time', ''))}")
    else:
        display_error(result.get("message", "Check-in failed"))
        if result.get("next_checkin_available"):
            display_info(f"Next check-in available: {format_datetime(result.get('next_checkin_available'))}")


def display_user_info(user: Dict[Any, Any]):
    """Display user information"""
    console.print("\n[bold cyan]User Information[/bold cyan]")
    display_info(f"Username: {user.get('username', 'N/A')}")
    display_info(f"Total Score: {user.get('total_score', 0)}")
    display_info(f"Last Check-in: {format_datetime(user.get('last_checkin_time', 'Never'))}")
    display_info(f"Created At: {format_datetime(user.get('created_at', 'N/A'))}")


def display_stats(stats: Dict[Any, Any]):
    """Display statistics"""
    console.print("\n[bold cyan]=== Check-in Statistics ===[/bold cyan]\n")

    today_checkins = stats.get('today_checkins', {})
    recent_checkins = stats.get('recent_checkins', {})

    display_info(f"Today's Check-ins:     {today_checkins.get('count', 0)} people")
    display_info(f"Recent Activity:       {recent_checkins.get('count', 0)} people (last 1 minute)")

    if stats.get('timestamp'):
        console.print(f"\nUpdated at: {format_datetime(stats.get('timestamp'))}", style="dim")


def display_leaderboard(leaderboard: Dict[Any, Any]):
    """Display leaderboard"""
    top_50 = leaderboard.get('top_50', [])
    current_user = leaderboard.get('current_user')
    around_user = leaderboard.get('around_user', [])

    # Display Top 50
    if top_50:
        console.print("\n[bold cyan]=== Leaderboard (Top 50) ===[/bold cyan]")
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Rank", style="dim", width=6)
        table.add_column("Username", style="cyan", width=20)
        table.add_column("Score", justify="right", width=10)
        table.add_column("Last Check-in", width=20)

        for entry in top_50:
            table.add_row(
                str(entry.get('rank', 'N/A')),
                entry.get('username', 'N/A'),
                str(entry.get('total_score', 0)),
                format_datetime(entry.get('last_checkin_time', 'Never'))
            )

        console.print(table)

    # Display user's ranking if not in top 50
    if current_user and around_user:
        console.print("\n[bold cyan]=== Your Ranking ===[/bold cyan]")
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Rank", style="dim", width=6)
        table.add_column("Username", style="cyan", width=20)
        table.add_column("Score", justify="right", width=10)
        table.add_column("Last Check-in", width=20)

        for entry in around_user:
            username = entry.get('username', 'N/A')
            # Highlight current user
            if username == current_user.get('username'):
                username = f"[bold green]{username} ← You are here[/bold green]"

            table.add_row(
                str(entry.get('rank', 'N/A')),
                username,
                str(entry.get('total_score', 0)),
                format_datetime(entry.get('last_checkin_time', 'Never'))
            )

        console.print(table)

