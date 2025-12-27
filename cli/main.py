#!/usr/bin/env python3
import typer
from typing import Optional
from commands import CommandHandler
from rich.console import Console

app = typer.Typer(help="Meaningless Check-in System CLI")
console = Console()
handler = CommandHandler()


@app.command()
def register(username: str):
    """Register a new user"""
    handler.cmd_register(username)


@app.command()
def login(username: str):
    """Login user"""
    handler.cmd_login(username)


@app.command()
def check():
    """Check-in (requires login)"""
    handler.cmd_check()


@app.command()
def me():
    """Show current user information (requires login)"""
    handler.cmd_me()


@app.command()
def rank():
    """Show leaderboard"""
    handler.cmd_rank()


@app.command()
def stats():
    """Show statistics"""
    handler.cmd_stats()


@app.command()
def shell():
    """Enter interactive shell mode"""
    interactive_shell()


def interactive_shell():
    """Interactive shell mode"""
    console.print("\n[bold cyan]Welcome to Meaningless Check-in System[/bold cyan]")
    console.print("Type 'help' for available commands, 'exit' or 'quit' to leave\n")

    while True:
        try:
            cmd_input = console.input("[bold green]>[/bold green] ").strip()

            if not cmd_input:
                continue

            parts = cmd_input.split()
            cmd = parts[0].lower()
            args = parts[1:] if len(parts) > 1 else []

            if cmd in ['exit', 'quit']:
                console.print("Goodbye!")
                break
            elif cmd == 'help':
                show_help()
            elif cmd == 'register':
                if len(args) < 1:
                    console.print("[red]Usage: register <username>[/red]")
                else:
                    handler.cmd_register(args[0])
            elif cmd == 'login':
                if len(args) < 1:
                    console.print("[red]Usage: login <username>[/red]")
                else:
                    handler.cmd_login(args[0])
            elif cmd == 'check':
                handler.cmd_check()
            elif cmd == 'me':
                handler.cmd_me()
            elif cmd == 'rank':
                handler.cmd_rank()
            elif cmd == 'stats':
                handler.cmd_stats()
            else:
                console.print(f"[red]Unknown command: {cmd}[/red]")
                console.print("Type 'help' for available commands")

        except KeyboardInterrupt:
            console.print("\nGoodbye!")
            break
        except Exception as e:
            console.print(f"[red]Error: {str(e)}[/red]")


def show_help():
    """Show help message"""
    console.print("\n[bold cyan]Available Commands:[/bold cyan]")
    console.print("  register <username>  - Register a new user")
    console.print("  login <token>        - Login with token")
    console.print("  check                - Check-in (requires login)")
    console.print("  me                   - Show current user information")
    console.print("  rank                 - Show leaderboard")
    console.print("  stats                - Show statistics")
    console.print("  help                 - Show this help message")
    console.print("  exit/quit            - Exit interactive mode\n")


def default_action():
    """Default action: auto login and check-in with saved token"""
    # Check if there's a saved token
    if not handler.current_token:
        console.print("[yellow]No saved token found. Please register or login first.[/yellow]")
        console.print("\nUsage:")
        console.print("  Register: python cli/main.py register <username>")
        console.print("  Login:    python cli/main.py login <token>")
        return

    # Auto check-in
    console.print("[bold cyan]Auto check-in...[/bold cyan]")
    handler.cmd_check()

    # Show today's stats
    console.print("\n[bold cyan]Today's Statistics:[/bold cyan]")
    handler.cmd_stats()


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """Main entry point - auto check-in if no command specified"""
    if ctx.invoked_subcommand is None:
        default_action()


if __name__ == "__main__":
    app()
