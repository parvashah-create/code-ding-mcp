# CodeDing 🔔

**Never miss when your AI agent needs you**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

CodeDing is a lightweight MCP (Model Context Protocol) server that AI coding agents call to trigger system sounds and desktop notifications. Simple, universal, just works.

## The Problem

AI coding agents run long tasks but provide no alert when complete or when user input is needed. Developers constantly context-switch to check progress, breaking flow.

## The Solution

A lightweight MCP server that agents call to trigger system sounds and notifications. Install once, and your AI agents will automatically notify you when they need attention.

![CodeDing Demo](https://github.com/user/codeding/assets/demo.gif)

## Features

- 🔔 **Three notification types** - complete, approval, error
- 🔊 **System sounds** - uses native OS sound libraries
- 💬 **Desktop toasts** - native notifications on all platforms
- 🚀 **One-command setup** - automatically configures your agents
- 🌍 **Cross-platform** - macOS, Windows, Linux
- 🔌 **Works with all MCP agents** - Cursor, Claude Code, Windsurf, and more

## Quick Start

### Installation

```bash
# Using UV (recommended)
uv pip install codeding

# Using pip
pip install codeding
```

### Setup

```bash
codeding setup
```

That's it! The setup wizard will:
1. Detect your installed AI agents
2. Configure MCP settings for each agent
3. Add notification instructions to agent rules
4. Test that sounds and notifications work

## Usage

### CLI Commands

| Command | Description |
|---------|-------------|
| `codeding setup` | Interactive setup wizard |
| `codeding test [type]` | Send test notification (complete/approval/error) |
| `codeding config` | Show current configuration |
| `codeding config sounds` | Change notification sounds |
| `codeding config volume <0-100>` | Set volume level |
| `codeding config toast <on\|off>` | Toggle toast notifications |
| `codeding mute` | Mute until manually unmuted |
| `codeding unmute` | Unmute notifications |
| `codeding status` | Show current status |
| `codeding doctor` | Diagnose common issues |
| `codeding uninstall` | Remove configs |

### Example

```bash
# Quick setup
codeding setup

# Test it works
codeding test
codeding test approval

# Adjust settings
codeding config volume 60
codeding config toast off

# Temporarily mute
codeding mute
codeding unmute

# Something not working?
codeding doctor
```

## How It Works

CodeDing runs as an MCP server. When configured, AI agents can call the `notify_user` tool:

```python
# When task completes
notify_user(type="complete", message="Finished building login page")

# When approval needed
notify_user(type="approval", message="Ready to deploy to production")

# When error occurs
notify_user(type="error", message="Build failed: missing dependency")
```

The tool plays a system sound and shows a desktop notification, so you know when your agent needs attention—even if you're in another window.

## Supported Agents

| Agent | Auto-Setup | Notes |
|-------|------------|-------|
| Cursor | ✅ | Configures `.cursorrules` |
| Claude Code | ✅ | Configures `CLAUDE.md` |
| Windsurf | ✅ | Configures `.windsurfrules` |
| Cline | ✅ | Manual instruction setup |
| Kiro | ✅ | Configures `.kiro/steering/rules.md` |
| Roo Code | ✅ | Manual instruction setup |
| Antigravity | ✅ | Manual instruction setup |

## Configuration

Config file: `~/.config/codeding/config.json`

```json
{
  "sounds": {
    "complete": "Tink",
    "approval": "Glass",
    "error": "Basso"
  },
  "volume": 80,
  "showToast": true
}
```

### System Sounds

CodeDing uses native OS sounds—no bundled audio files.

| OS | Complete | Approval | Error |
|----|----------|----------|-------|
| macOS | Tink | Glass | Basso |
| Windows | Asterisk | Exclamation | Hand |
| Linux | complete.oga | dialog-warning.oga | dialog-error.oga |

## Platform Support

| OS | Sound | Toast | Status |
|----|-------|-------|--------|
| macOS 12+ | ✅ `afplay` | ✅ `osascript` | Full support |
| Windows 10/11 | ✅ PowerShell | ✅ PowerShell Toast | Full support |
| Ubuntu/Debian | ✅ `paplay` | ✅ `notify-send` | Full support |
| Other Linux | ✅ `aplay` fallback | ✅ `notify-send` | Supported |
| WSL | ✅ via PowerShell | ✅ via PowerShell | Supported |

## Troubleshooting

### Sound not playing?

```bash
codeding doctor
```

This will diagnose common issues.

### Agent not calling notify_user?

Make sure your agent's rules file contains the CodeDing instructions. Run `codeding setup` to auto-configure.

### Notifications not showing?

On macOS, ensure Terminal/your IDE has notification permissions in System Preferences → Notifications.

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Security & Privacy

- **No telemetry** - Zero data collection
- **Local only** - Nothing leaves your machine
- **No network** - Works fully offline
- **Minimal permissions** - Only plays sounds and shows notifications
- **Open source** - Fully auditable

---

Made with ❤️ for developers who multitask while their AI agents work.
