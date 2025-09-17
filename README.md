# 🧠 Agentic Loop - Terminal-Based AI Agent

A powerful agentic loop implementation that runs in your terminal, inspired by the Reddit tutorial "Let's build our own Agentic Loop, running in our own terminal, from scratch (Baby Manus)". This project demonstrates how to build an AI agent from scratch using Claude and Docker for safe code execution.

**Original Reddit Post**: https://www.reddit.com/r/AI_Agents/comments/1js1xjz/lets_build_our_own_agentic_loop_running_in_our/ by u/JimZerChapirov

> **Why this repository exists**: This repository provides the complete, working code implementation alongside the tutorial, making it much easier to understand and experiment with the concepts. The full tutorial content is preserved in [`POST.md`](POST.md), and you can clone this repo and immediately start building your own AI agent!

## What is an Agentic Loop?

An agentic loop is the core mechanism that allows AI agents to perform complex tasks through iterative reasoning and action. Unlike simple input-output exchanges, an agentic loop enables the agent to:

- **Analyze** problems and break them down into smaller steps
- **Take actions** using tools (like running code or creating files)
- **Observe** the results of those actions
- **Refine** its approach based on observations
- **Iterate** until the task is completed

This looping process is what separates basic AI models from truly capable AI agents.

## Features

✨ **Multi-step reasoning**: Breaks down complex tasks into manageable steps
🔧 **Tool execution**: Can run commands, create files, and interact with users
🐳 **Docker isolation**: Safe code execution in isolated containers
🎨 **Rich terminal UI**: Beautiful colored output with real-time feedback
🔄 **Iterative refinement**: Improves solutions based on test results
💬 **User interaction**: Can ask clarifying questions when needed

## Example Use Cases

The agent built with this approach can handle complex, multi-step tasks such as:

1. **Web Development**: Create a 3D web game using Three.js with a Python server
2. **API Development**: Build a FastAPI server with SQLite database and CRUD operations
3. **Data Science**: Download datasets, train ML models, and display accuracy metrics
4. **General Coding**: Implement algorithms, write tests, and debug code

## Project Architecture

The project consists of four main components:

- **`agent.py`**: Core Agent class that orchestrates the agentic loop
- **`tools.py`**: Tool definitions for running commands, creating files, and user interaction
- **`clients.py`**: Client initialization for Anthropic API and Docker
- **`simple_ui.py`**: Terminal-based user interface with rich formatting

## Quick Start

### Prerequisites

- Python 3.11+
- Docker Desktop installed and running
- Anthropic API key

### Installation

1. **Clone and setup the project:**
   ```bash
   cd agentic-loop
   uv sync
   ```

2. **Set up your environment:**
   ```bash
   cp .env.example .env
   # Edit .env and add your ANTHROPIC_API_KEY
   ```

3. **Export your API key:**
   ```bash
   export ANTHROPIC_API_KEY=your_api_key_here
   ```

4. **Run the agent:**
   ```bash
   uv run python simple_ui.py
   ```

### First Steps

When you run the agent, it will:
1. Start a Python 3.12 development container
2. Present a terminal interface
3. Wait for your requests

Try asking it to:
- "Create a simple Flask web app that serves Hello World"
- "Write a function to calculate fibonacci numbers with tests"
- "Build a data analysis script for CSV files"

## How It Works

### The Agentic Loop

The core `agentic_loop` method in `agent.py` implements the iterative reasoning process:

1. **Stream with Language Model**: Sends conversation history and available tools to Claude
2. **Process Events**: Handles text output and tool calls in real-time
3. **Execute Tools**: Runs commands, creates files, or interacts with users
4. **Update Memory**: Adds tool results to conversation history
5. **Recurse if Needed**: Continues the loop if more actions are required

### Available Tools

- **`ToolRunCommandInDevContainer`**: Execute bash commands in the Docker container
- **`ToolUpsertFile`**: Create or update files in the container
- **`ToolInteractWithUser`**: Ask clarifying questions to the user

### System Prompt Design

The agent follows a structured approach:
1. **Request Analysis**: Understand what the user wants
2. **Clarification**: Ask questions if needed
3. **Test Design**: Write tests before implementation
4. **Implementation**: Build the solution step by step
5. **Execution**: Run and verify the code

## Advanced Usage

### Adding Custom Tools

Create new tools by extending the base `Tool` class:

```python
class ToolCustomAction(Tool):
    \"\"\"Description of what this tool does.\"\"\"

    parameter: str = Field(description="Parameter description")

    async def __call__(self) -> str:
        # Your tool implementation
        return "Tool result"
```

### Long-Running Processes

The agent automatically handles long-running processes using tmux:

```python
# The agent will automatically run servers in background
# Example: "Start a web server on port 8888"
```

### Container Management

The development container:
- Runs Python 3.12
- Exposes port 8888 for web servers
- Has persistent storage in `.scratchpad/`
- Automatically restarts when needed

## Development

### Project Structure

```
agentic-loop/
├── agent.py           # Core agent implementation
├── tools.py           # Tool definitions
├── clients.py         # API client setup
├── simple_ui.py       # Terminal interface
├── pyproject.toml     # Dependencies and config
├── .env.example       # Environment template
├── POST.md           # Original Reddit tutorial
├── CLAUDE.md         # Claude Code instructions
└── README.md         # This file
```

### Running Tests

```bash
# Install dev dependencies
uv sync --extra dev

# Run tests
uv run pytest

# Format code
uv run black .
uv run isort .

# Type checking
uv run mypy .
```

## Understanding the Tutorial

This implementation is based on a comprehensive Reddit tutorial that explains:

- Why build your own agentic loop vs using frameworks
- The architecture and design decisions
- How tools work and interact with the agent
- Building a terminal UI with rich formatting
- Crafting effective system prompts
- Handling errors and retries

The full tutorial content is available in `POST.md`.

## Extending the Agent

### Ideas for Enhancement

- **Web Browsing**: Add tools for scraping and research
- **API Integration**: Connect to external services
- **Better UI**: Upgrade to Textual for advanced terminal interfaces
- **Memory Management**: Implement summarization for long conversations
- **Multi-Modal**: Add image processing capabilities

### Example Extensions

```python
# Add a web browsing tool
class ToolBrowseWebsite(Tool):
    \"\"\"Browse a website and extract content.\"\"\"
    url: str

    async def __call__(self) -> str:
        # Implementation using requests/beautifulsoup
        pass
```

## Troubleshooting

### Common Issues

1. **Docker not running**: Make sure Docker Desktop is started
2. **API key issues**: Verify your ANTHROPIC_API_KEY is set correctly
3. **Container errors**: The agent will restart containers automatically
4. **Port conflicts**: Port 8888 is mapped for web servers

### Getting Help

- Check the `POST.md` file for detailed explanations
- Review the system prompt in `simple_ui.py`
- Look at tool implementations in `tools.py`

## Contributing

Feel free to:
- Add new tools and capabilities
- Improve the UI and user experience
- Enhance error handling and reliability
- Share your interesting use cases

## License

This project is for educational purposes based on the open tutorial methodology.

---

🚀 **Ready to build your own AI agent?** Start with `uv run python simple_ui.py` and watch the magic happen!