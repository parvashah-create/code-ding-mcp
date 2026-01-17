# Changelog

All notable changes to CodeDing will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-01-17

### Added

- Initial release
- Three notification types: `complete`, `approval`, `error`
- Cross-platform sound playback (macOS, Windows, Linux)
- Desktop toast notifications
- CLI commands: `setup`, `test`, `config`, `mute`, `unmute`, `status`, `doctor`, `uninstall`
- MCP server with `notify_user` tool
- Auto-detection and configuration for 7 AI agents:
  - Cursor
  - Claude Code
  - Windsurf
  - Cline
  - Kiro
  - Roo Code
  - Antigravity
- Configuration management with JSON persistence
- Backup system for agent config files
- Doctor command for diagnostics
