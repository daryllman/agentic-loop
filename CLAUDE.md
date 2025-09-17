# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an agentic loop implementation - a terminal-based AI agent that can perform complex tasks through iterative reasoning and action. The agent uses Claude via the Anthropic API and Docker containers for safe code execution.

## Development Commands

```bash
# Install dependencies
uv sync

# Install with dev dependencies
uv sync --extra dev

# Run the agent
uv run python simple_ui.py

# Run tests
uv run pytest

# Format code
uv run black .
uv run isort .

# Type checking
uv run mypy .
```

## Architecture

The project follows a modular architecture with four main components:

### Core Components

- **`agent.py`**: Contains the `Agent` class and event system. The `agentic_loop` method is the heart of the iterative reasoning process.
- **`tools.py`**: Defines the `Tool` base class and specific tool implementations (`ToolRunCommandInDevContainer`, `ToolUpsertFile`, `ToolInteractWithUser`).
- **`clients.py`**: Initializes Anthropic API client and Docker client.
- **`simple_ui.py`**: Terminal UI using the `rich` library for formatted output and real-time event processing.

### Key Patterns

- **Event-Driven Architecture**: The agent emits events (`EventText`, `EventToolUse`, `EventToolResult`) that the UI processes in real-time.
- **Tool System**: Tools inherit from `Tool` base class and use Pydantic for validation. They must implement the `__call__` method.
- **Docker Isolation**: All code execution happens in a Python 3.12 container named "python-dev" with port 8888 exposed.
- **Async/Await**: The entire system is built on asyncio for handling streaming responses and tool execution.

### Agent Memory

The agent maintains conversation history in `self.messages` which includes:
- User inputs
- Assistant responses
- Tool calls and results
- This enables multi-step reasoning and context retention

## Important Implementation Details

- Tools use `asyncio.to_thread()` to wrap synchronous Docker operations
- The system prompt in `simple_ui.py` guides agent behavior with structured sections
- Error handling includes retry logic with tenacity (3 attempts, 3-second wait)
- Long-running processes should use tmux in the container to prevent blocking

## Environment Setup

- Requires `ANTHROPIC_API_KEY` environment variable
- Docker Desktop must be running
- Python 3.11+ required
- The `.scratchpad` directory is mounted as a volume in the container

## Testing and Debugging

- Use the interactive terminal to test agent capabilities
- Check Docker container logs if tool execution fails
- The agent will automatically restart containers if needed
- Tool results are displayed in formatted panels for easy debugging