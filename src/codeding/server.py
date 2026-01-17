"""MCP server for CodeDing notifications."""

import asyncio
import logging
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from codeding.config import is_muted, load_config
from codeding.sounds import play_sound
from codeding.toast import show_toast

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("codeding")

# Create the MCP server
server = Server("codeding")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="notify_user",
            description=(
                "Alert the user with a sound and/or desktop notification. "
                "Use this to notify when tasks complete, approval is needed, or errors occur."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "type": {
                        "type": "string",
                        "enum": ["complete", "approval", "error"],
                        "description": (
                            "The type of notification: "
                            "'complete' for finished tasks, "
                            "'approval' for user input needed, "
                            "'error' for failures"
                        ),
                    },
                    "message": {
                        "type": "string",
                        "description": (
                            "Optional context message for the notification "
                            "(e.g., 'Finished building login page')"
                        ),
                    },
                },
                "required": ["type"],
            },
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool calls."""
    if name != "notify_user":
        return [TextContent(type="text", text=f"Unknown tool: {name}")]
    
    # Get notification type, defaulting to 'complete' for invalid types
    notification_type = arguments.get("type", "complete")
    if notification_type not in ("complete", "approval", "error"):
        notification_type = "complete"
    
    message = arguments.get("message", "")
    
    # Check if muted
    muted = is_muted()
    
    if not muted:
        # Load config for toast preference
        config = load_config()
        
        # Play sound
        play_sound(notification_type)
        
        # Show toast if enabled (always show for approval/error)
        if config.get("showToast", True) or notification_type in ("approval", "error"):
            show_toast(notification_type, message)
    
    # Return result
    result = {
        "success": True,
        "muted": muted,
    }
    
    logger.info(f"Notification sent: type={notification_type}, muted={muted}")
    
    return [TextContent(type="text", text=str(result))]


def main() -> None:
    """Run the MCP server."""
    async def run():
        async with stdio_server() as (read_stream, write_stream):
            await server.run(read_stream, write_stream, server.create_initialization_options())
    
    asyncio.run(run())


if __name__ == "__main__":
    main()
