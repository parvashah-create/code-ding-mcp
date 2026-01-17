"""Agent detection and configuration for CodeDing."""

import json
import os
import platform
import shutil
from pathlib import Path
from typing import Any

# Agent notification instructions template
NOTIFICATION_INSTRUCTIONS = '''
## CodeDing Notifications

You have access to the `notify_user` tool via MCP. You MUST call it:

1. When you COMPLETE any task → `notify_user(type="complete")`
2. When you need APPROVAL to proceed → `notify_user(type="approval")`
3. When you encounter an ERROR → `notify_user(type="error")`

Always include a brief message describing what happened.

Example: notify_user(type="complete", message="Finished implementing login form")

IMPORTANT: Never skip this. The user may be in another window.
'''

# Agent configuration definitions
AGENTS = {
    "cursor": {
        "name": "Cursor",
        "config_path": lambda: Path.home() / ".cursor" / "mcp.json",
        "rules_path": lambda: Path.cwd() / ".cursorrules",
        "global_rules": False,
    },
    "claude_code": {
        "name": "Claude Code",
        "config_path": lambda: Path.home() / ".claude" / "claude_desktop_config.json",
        "rules_path": lambda: Path.home() / ".claude" / "CLAUDE.md",
        "global_rules": True,
    },
    "windsurf": {
        "name": "Windsurf",
        "config_path": lambda: Path.home() / ".windsurf" / "mcp.json",
        "rules_path": lambda: Path.cwd() / ".windsurfrules",
        "global_rules": False,
    },
    "cline": {
        "name": "Cline",
        "config_path": lambda: Path.home() / ".cline" / "mcp.json",
        "rules_path": None,  # Cline uses VS Code settings
        "global_rules": False,
    },
    "kiro": {
        "name": "Kiro",
        "config_path": lambda: Path.home() / ".kiro" / "mcp.json",
        "rules_path": lambda: Path.cwd() / ".kiro" / "steering" / "rules.md",
        "global_rules": False,
    },
    "roo_code": {
        "name": "Roo Code",
        "config_path": lambda: Path.home() / ".roo-code" / "mcp.json",
        "rules_path": None,  # Uses VS Code settings
        "global_rules": False,
    },
    "antigravity": {
        "name": "Antigravity",
        "config_path": lambda: Path.home() / ".gemini" / "settings.json",
        "rules_path": None,  # Uses skills configuration
        "global_rules": False,
    },
}


def get_codeding_server_command() -> list[str]:
    """Get the command to start the CodeDing server."""
    # Prefer uvx if available, otherwise fall back to the installed command
    if shutil.which("uvx"):
        return ["uvx", "codeding-server"]
    return ["codeding-server"]


def get_mcp_config_entry() -> dict[str, Any]:
    """Get the MCP configuration entry for CodeDing."""
    cmd = get_codeding_server_command()
    return {
        "command": cmd[0],
        "args": cmd[1:] if len(cmd) > 1 else [],
    }


def detect_agents() -> dict[str, dict[str, Any]]:
    """
    Detect installed MCP-compatible agents.
    
    Returns:
        Dict of agent_id -> agent info with 'installed' and 'configured' status
    """
    detected = {}
    
    for agent_id, agent_info in AGENTS.items():
        config_path = agent_info["config_path"]()
        
        # Check if agent is installed (config directory exists)
        installed = config_path.parent.exists()
        
        # Check if already configured
        configured = False
        if installed and config_path.exists():
            try:
                with open(config_path) as f:
                    config = json.load(f)
                # Look for codeding in mcpServers
                servers = config.get("mcpServers", {})
                configured = "codeding" in servers
            except (json.JSONDecodeError, OSError):
                pass
        
        if installed:
            detected[agent_id] = {
                **agent_info,
                "installed": installed,
                "configured": configured,
                "config_path": config_path,
            }
    
    return detected


def backup_file(file_path: Path) -> Path | None:
    """
    Create a backup of a file before modifying it.
    
    Returns:
        Path to backup file, or None if file doesn't exist
    """
    if not file_path.exists():
        return None
    
    # Create backups directory
    from codeding.config import get_backups_dir
    backups_dir = get_backups_dir()
    backups_dir.mkdir(parents=True, exist_ok=True)
    
    # Create backup with timestamp-like suffix
    backup_name = f"{file_path.name}.backup"
    backup_path = backups_dir / backup_name
    
    shutil.copy2(file_path, backup_path)
    return backup_path


def configure_agent(agent_id: str) -> tuple[bool, str]:
    """
    Add CodeDing MCP configuration to an agent.
    
    Returns:
        (success, message) tuple
    """
    if agent_id not in AGENTS:
        return False, f"Unknown agent: {agent_id}"
    
    agent_info = AGENTS[agent_id]
    config_path = agent_info["config_path"]()
    
    # Ensure config directory exists
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Backup existing config
    backup_file(config_path)
    
    # Load or create config
    if config_path.exists():
        try:
            with open(config_path) as f:
                config = json.load(f)
        except (json.JSONDecodeError, OSError):
            config = {}
    else:
        config = {}
    
    # Add or update mcpServers
    if "mcpServers" not in config:
        config["mcpServers"] = {}
    
    config["mcpServers"]["codeding"] = get_mcp_config_entry()
    
    # Save config
    try:
        with open(config_path, "w") as f:
            json.dump(config, f, indent=2)
        return True, f"Added MCP config to {agent_info['name']}"
    except OSError as e:
        return False, f"Failed to write config: {e}"


def create_rules_file(agent_id: str, force: bool = False) -> tuple[bool, str]:
    """
    Create or update agent rules file with notification instructions.
    
    Args:
        agent_id: Agent identifier
        force: If True, overwrite existing content
    
    Returns:
        (success, message) tuple
    """
    if agent_id not in AGENTS:
        return False, f"Unknown agent: {agent_id}"
    
    agent_info = AGENTS[agent_id]
    rules_path_fn = agent_info.get("rules_path")
    
    if rules_path_fn is None:
        return True, f"{agent_info['name']} uses custom settings (manual setup required)"
    
    rules_path = rules_path_fn()
    
    # Ensure parent directory exists
    rules_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Check if instructions already exist
    if rules_path.exists():
        try:
            content = rules_path.read_text()
            if "CodeDing" in content and not force:
                return True, f"{rules_path.name} already contains CodeDing instructions"
        except OSError:
            pass
        
        # Backup existing file
        backup_file(rules_path)
        
        # Append instructions
        try:
            with open(rules_path, "a") as f:
                f.write(f"\n{NOTIFICATION_INSTRUCTIONS}")
            return True, f"Added CodeDing instructions to {rules_path.name}"
        except OSError as e:
            return False, f"Failed to write rules file: {e}"
    else:
        # Create new file
        try:
            rules_path.write_text(NOTIFICATION_INSTRUCTIONS.strip())
            return True, f"Created {rules_path.name} with CodeDing instructions"
        except OSError as e:
            return False, f"Failed to create rules file: {e}"


def check_agent_rules(agent_id: str) -> bool:
    """Check if agent rules file contains CodeDing instructions."""
    if agent_id not in AGENTS:
        return False
    
    agent_info = AGENTS[agent_id]
    rules_path_fn = agent_info.get("rules_path")
    
    if rules_path_fn is None:
        return True  # No rules file to check
    
    rules_path = rules_path_fn()
    if not rules_path.exists():
        return False
    
    try:
        content = rules_path.read_text()
        return "CodeDing" in content
    except OSError:
        return False


def remove_agent_config(agent_id: str) -> tuple[bool, str]:
    """Remove CodeDing configuration from an agent."""
    if agent_id not in AGENTS:
        return False, f"Unknown agent: {agent_id}"
    
    agent_info = AGENTS[agent_id]
    config_path = agent_info["config_path"]()
    
    if not config_path.exists():
        return True, f"No config found for {agent_info['name']}"
    
    try:
        with open(config_path) as f:
            config = json.load(f)
        
        if "mcpServers" in config and "codeding" in config["mcpServers"]:
            del config["mcpServers"]["codeding"]
            
            with open(config_path, "w") as f:
                json.dump(config, f, indent=2)
            
            return True, f"Removed CodeDing from {agent_info['name']}"
        else:
            return True, f"CodeDing not configured in {agent_info['name']}"
    
    except (json.JSONDecodeError, OSError) as e:
        return False, f"Failed to update config: {e}"
