"""CLI interface for CodeDing."""

import click

from codeding import __version__
from codeding.agents import (
    check_agent_rules,
    configure_agent,
    create_rules_file,
    detect_agents,
    remove_agent_config,
)
from codeding.config import (
    get_config_path,
    is_muted,
    load_config,
    save_config,
    set_muted,
)
from codeding.sounds import get_available_sounds, play_sound, test_sound
from codeding.toast import is_toast_available, show_toast


@click.group(invoke_without_command=True)
@click.option("--version", is_flag=True, help="Show version")
@click.pass_context
def main(ctx: click.Context, version: bool) -> None:
    """CodeDing - Never miss when your AI agent needs you."""
    if version:
        click.echo(f"CodeDing v{__version__}")
        return
    
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@main.command()
def setup() -> None:
    """Interactive setup wizard."""
    click.echo()
    click.secho("🔔 CodeDing Setup", fg="cyan", bold=True)
    click.echo()
    
    # Step 1: Detect agents
    click.secho("Step 1/3: Detecting installed agents...", fg="yellow")
    agents = detect_agents()
    
    if not agents:
        click.secho("  ⚠ No MCP-compatible agents detected", fg="yellow")
        click.echo("  Supported agents: Cursor, Claude Code, Windsurf, Kiro, Cline")
        click.echo()
    else:
        for agent_id, info in agents.items():
            status = "✓" if info["configured"] else "○"
            color = "green" if info["configured"] else "white"
            click.secho(f"  {status} {info['name']}", fg=color)
    
    click.echo()
    
    # Step 2: Configure agents
    click.secho("Step 2/3: Configuring agents...", fg="yellow")
    
    for agent_id, info in agents.items():
        # Add MCP config
        success, message = configure_agent(agent_id)
        if success:
            click.secho(f"  ✓ {message}", fg="green")
        else:
            click.secho(f"  ✗ {message}", fg="red")
        
        # Create rules file
        success, message = create_rules_file(agent_id)
        if success:
            click.secho(f"  ✓ {message}", fg="green")
        else:
            click.secho(f"  ✗ {message}", fg="red")
    
    click.echo()
    
    # Step 3: Test notifications
    click.secho("Step 3/3: Testing...", fg="yellow")
    
    click.echo("  ▶ Playing test sound... ", nl=False)
    if play_sound("complete"):
        click.secho("✓", fg="green")
    else:
        click.secho("✗", fg="red")
    
    click.echo("  ▶ Showing test notification... ", nl=False)
    if show_toast("complete", "CodeDing is working!"):
        click.secho("✓", fg="green")
    else:
        click.secho("✗", fg="red")
    
    click.echo()
    click.secho("✓ Setup complete!", fg="green", bold=True)
    click.echo()
    click.echo("Your agents will now notify you when tasks complete.")
    click.echo("Run 'codeding test' anytime to verify it's working.")
    click.echo()


@main.command()
@click.argument("notification_type", default="complete", type=click.Choice(["complete", "approval", "error"]))
def test(notification_type: str) -> None:
    """Send a test notification."""
    config = load_config()
    
    messages = {
        "complete": "Test task completed successfully!",
        "approval": "Test approval request - please respond",
        "error": "Test error notification",
    }
    
    click.echo(f"Sending {notification_type} notification...")
    
    # Play sound
    play_sound(notification_type)
    
    # Show toast if enabled
    if config.get("showToast", True) or notification_type in ("approval", "error"):
        show_toast(notification_type, messages[notification_type])
    
    click.secho("✓ Notification sent!", fg="green")


@main.group(invoke_without_command=True)
@click.pass_context
def config(ctx: click.Context) -> None:
    """Show or modify configuration."""
    if ctx.invoked_subcommand is None:
        # Show current config
        cfg = load_config()
        config_path = get_config_path()
        
        click.echo()
        click.secho("CodeDing Configuration", fg="cyan", bold=True)
        click.echo(f"Config file: {config_path}")
        click.echo()
        
        click.echo("Sounds:")
        for notification_type, sound in cfg.get("sounds", {}).items():
            click.echo(f"  {notification_type}: {sound}")
        
        click.echo()
        click.echo(f"Volume: {cfg.get('volume', 80)}%")
        click.echo(f"Show toasts: {'on' if cfg.get('showToast', True) else 'off'}")
        click.echo(f"Muted: {'yes' if cfg.get('muted', False) else 'no'}")
        click.echo()


@config.command("sounds")
def config_sounds() -> None:
    """Interactively configure sounds."""
    cfg = load_config()
    sounds = get_available_sounds()
    
    if not sounds:
        click.secho("No system sounds found", fg="yellow")
        return
    
    click.echo()
    click.secho("Available system sounds:", fg="cyan")
    for i, sound in enumerate(sounds, 1):
        click.echo(f"  {i}. {sound}")
    click.echo()
    
    for notification_type in ["complete", "approval", "error"]:
        current = cfg["sounds"].get(notification_type, "")
        prompt = f"Sound for '{notification_type}' [{current}]"
        
        while True:
            choice = click.prompt(prompt, default="", show_default=False)
            
            if not choice:
                break  # Keep current
            
            # Try to match by number or name
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(sounds):
                    selected = sounds[idx]
                    cfg["sounds"][notification_type] = selected
                    
                    # Play preview
                    click.echo(f"  Playing {selected}... ", nl=False)
                    test_sound(selected)
                    click.secho("✓", fg="green")
                    break
            except ValueError:
                # Try matching by name
                if choice in sounds:
                    cfg["sounds"][notification_type] = choice
                    test_sound(choice)
                    break
                click.secho("Invalid choice, try again", fg="red")
    
    save_config(cfg)
    click.secho("✓ Sounds updated!", fg="green")


@config.command("volume")
@click.argument("level", type=click.IntRange(0, 100))
def config_volume(level: int) -> None:
    """Set volume level (0-100)."""
    cfg = load_config()
    cfg["volume"] = level
    save_config(cfg)
    
    # Play preview
    play_sound("complete")
    click.secho(f"✓ Volume set to {level}%", fg="green")


@config.command("toast")
@click.argument("state", type=click.Choice(["on", "off"]))
def config_toast(state: str) -> None:
    """Toggle toast notifications (on/off)."""
    cfg = load_config()
    cfg["showToast"] = state == "on"
    save_config(cfg)
    click.secho(f"✓ Toast notifications {'enabled' if state == 'on' else 'disabled'}", fg="green")


@main.command()
def mute() -> None:
    """Mute all notifications."""
    set_muted(True)
    click.secho("🔇 Notifications muted", fg="yellow")
    click.echo("Run 'codeding unmute' to re-enable")


@main.command()
def unmute() -> None:
    """Unmute notifications."""
    set_muted(False)
    click.secho("🔔 Notifications unmuted", fg="green")


@main.command()
def status() -> None:
    """Show current status."""
    cfg = load_config()
    agents = detect_agents()
    
    click.echo()
    click.secho("CodeDing Status", fg="cyan", bold=True)
    click.echo()
    
    # Mute status
    if cfg.get("muted", False):
        click.secho("  🔇 MUTED", fg="yellow", bold=True)
    else:
        click.secho("  🔔 Active", fg="green")
    
    click.echo()
    click.echo(f"  Volume: {cfg.get('volume', 80)}%")
    click.echo(f"  Toasts: {'on' if cfg.get('showToast', True) else 'off'}")
    
    click.echo()
    click.echo("  Configured agents:")
    for agent_id, info in agents.items():
        if info["configured"]:
            click.secho(f"    ✓ {info['name']}", fg="green")
    
    if not any(info["configured"] for info in agents.values()):
        click.secho("    (none)", fg="yellow")
    
    click.echo()


@main.command()
def doctor() -> None:
    """Diagnose common issues."""
    click.echo()
    click.secho("🔍 CodeDing Doctor", fg="cyan", bold=True)
    click.echo()
    
    all_passed = True
    
    # Check system
    click.secho("Checking system...", fg="yellow")
    
    # Sound check
    click.echo("  Sound playback: ", nl=False)
    if play_sound("complete"):
        click.secho("✓ works", fg="green")
    else:
        click.secho("✗ failed", fg="red")
        all_passed = False
    
    # Toast check
    click.echo("  Notifications: ", nl=False)
    if is_toast_available():
        click.secho("✓ available", fg="green")
    else:
        click.secho("✗ not available", fg="red")
        all_passed = False
    
    click.echo()
    
    # Check agents
    click.secho("Checking agents...", fg="yellow")
    agents = detect_agents()
    
    for agent_id, info in agents.items():
        click.echo(f"  {info['name']}: ", nl=False)
        if info["configured"]:
            click.secho("✓ MCP configured", fg="green")
        else:
            click.secho("○ not configured", fg="yellow")
    
    if not agents:
        click.secho("  ⚠ No agents detected", fg="yellow")
    
    click.echo()
    
    # Check rules files
    click.secho("Checking rules...", fg="yellow")
    for agent_id, info in agents.items():
        if info.get("rules_path"):
            click.echo(f"  {info['name']} rules: ", nl=False)
            if check_agent_rules(agent_id):
                click.secho("✓ contains CodeDing instructions", fg="green")
            else:
                click.secho("○ missing instructions", fg="yellow")
    
    click.echo()
    
    if all_passed:
        click.secho("All checks passed! CodeDing is ready.", fg="green", bold=True)
    else:
        click.secho("Some checks failed. Run 'codeding setup' to fix.", fg="yellow")
    
    click.echo()


@main.command()
@click.confirmation_option(prompt="This will remove CodeDing configuration. Continue?")
def uninstall() -> None:
    """Remove CodeDing configuration."""
    click.echo()
    click.secho("Removing CodeDing configuration...", fg="yellow")
    
    # Remove from agents
    agents = detect_agents()
    for agent_id, info in agents.items():
        if info["configured"]:
            success, message = remove_agent_config(agent_id)
            if success:
                click.secho(f"  ✓ {message}", fg="green")
            else:
                click.secho(f"  ✗ {message}", fg="red")
    
    # Note about config file
    config_path = get_config_path()
    if config_path.exists():
        click.echo()
        click.echo(f"Config file preserved: {config_path}")
        click.echo("Delete manually if desired.")
    
    click.echo()
    click.secho("✓ CodeDing uninstalled", fg="green")
    click.echo("Note: Rules files were not modified. Remove manually if desired.")
    click.echo()


if __name__ == "__main__":
    main()
