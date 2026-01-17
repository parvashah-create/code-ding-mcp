# Contributing to CodeDing

Thank you for your interest in contributing to CodeDing! This document provides guidelines and instructions for contributing.

## Code of Conduct

Please be respectful and constructive in all interactions. We're all here to make development better.

## How to Contribute

### Reporting Bugs

1. Check existing issues to avoid duplicates
2. Use the bug report template
3. Include:
   - OS and version
   - Python version
   - Steps to reproduce
   - Expected vs actual behavior
   - `codeding doctor` output

### Suggesting Features

1. Check existing issues and discussions
2. Open a feature request with:
   - Clear description of the feature
   - Use case / problem it solves
   - Potential implementation approach

### Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Run tests: `uv run pytest`
5. Commit with clear messages
6. Push and open a PR

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/codeding.git
cd codeding

# Install with dev dependencies
uv sync --all-extras

# Run tests
uv run pytest

# Run the CLI
uv run codeding --help
```

## Project Structure

```
codeding/
├── __init__.py     # Package version
├── __main__.py     # Entry point
├── cli.py          # CLI commands (Click)
├── config.py       # Configuration management
├── sounds.py       # Cross-platform sound playback
├── toast.py        # Desktop notifications
├── server.py       # MCP server
├── agents.py       # Agent detection & configuration
└── tests/          # Test suite
```

## Code Style

- Use Python 3.10+ features
- Follow PEP 8
- Add type hints
- Write docstrings for public functions
- Keep functions focused and small

## Testing

- Write tests for new features
- Ensure existing tests pass
- Test on your platform before submitting

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=.
```

## Adding New Agent Support

To add support for a new MCP-compatible agent:

1. Add agent config to `agents.py` in the `AGENTS` dict:
   ```python
   "new_agent": {
       "name": "New Agent",
       "config_path": lambda: Path.home() / ".new-agent" / "mcp.json",
       "rules_path": lambda: Path.cwd() / ".newagent-rules",
       "global_rules": False,
   }
   ```

2. Test detection and configuration
3. Update README with new agent
4. Submit PR

## Adding Platform Support

Sound and notification implementations are in `sounds.py` and `toast.py`. Each platform has separate functions:

- `_play_macos()` / `_show_macos()`
- `_play_windows()` / `_show_windows()`  
- `_play_linux()` / `_show_linux()`

To add a new platform, add corresponding functions and update the main `play_sound()` / `show_toast()` dispatchers.

## Release Process

Maintainers only:

1. Update version in `__init__.py` and `pyproject.toml`
2. Update CHANGELOG.md
3. Create git tag: `git tag v1.x.x`
4. Push tag: `git push origin v1.x.x`
5. GitHub Actions will publish to PyPI

## Questions?

Open a discussion or issue. We're happy to help!
