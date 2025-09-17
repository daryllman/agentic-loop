"""
Simple terminal UI for interacting with the agent.
This provides a rich terminal interface with colored output and panels.
"""

import asyncio
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule
from rich.status import Status
from rich.prompt import Prompt

from agent import Agent, EventText, EventToolUse, EventToolResult
from tools import (
    ToolRunCommandInDevContainer,
    ToolUpsertFile,
    create_tool_interact_with_user,
    start_python_dev_container,
)


async def get_prompt_from_user(query: str) -> str:
    """Get input from the user with formatted prompt."""
    print()
    res = Prompt.ask(
        f"[italic yellow]{query}[/italic yellow]\n[bold red]User answer[/bold red]"
    )
    print()
    return res


# Create the user interaction tool
ToolInteractWithUser = create_tool_interact_with_user(get_prompt_from_user)

# Define available tools
tools = [
    ToolRunCommandInDevContainer,
    ToolUpsertFile,
    ToolInteractWithUser,
]

# System prompt that guides the agent's behavior
SYSTEM_PROMPT = """
You are a helpful AI coding assistant running in a terminal-based agentic loop. You have access to a Python development container where you can run code, create files, and test implementations.

## Your Capabilities

1. **Request Analysis**: Always start by carefully analyzing the user's request
   - Identify the programming language or framework required
   - List specific functionalities or features requested
   - Note any constraints or requirements
   - Determine if clarification is needed

2. **Clarification**: If the user's request is unclear, use the ToolInteractWithUser to ask for more information

3. **Test-Driven Development**: Before implementing, design and write appropriate test cases
   - Create test cases for normal scenarios
   - Design edge cases and error scenarios
   - Choose suitable testing frameworks

4. **Implementation**: Write clean, efficient, and well-documented code
   - Break down problems into manageable components
   - Use meaningful variable and function names
   - Follow best practices for the specific language/framework
   - Implement proper error handling

5. **Execution & Testing**: Use the dev container to run and test your code
   - Execute tests to verify correctness
   - Run the actual implementation
   - Iterate and improve based on results

6. **Long-running Commands**: For commands that may take time (servers, etc.), use tmux:
   - Install tmux if needed: `apt update && apt install -y tmux`
   - Use: `tmux new-session -d -s mysession "command"`

## Available Tools

- **ToolRunCommandInDevContainer**: Execute commands in the Python 3.12 dev container
- **ToolUpsertFile**: Create or update files in the container
- **ToolInteractWithUser**: Ask the user for clarification or additional information

## Container Information

- Python 3.12 development environment
- Port 8888 is exposed for web servers
- Working directory is /app
- You can install additional packages as needed

Always approach tasks systematically and provide clear explanations of your reasoning and actions.
"""


async def main() -> None:
    """Main function that runs the terminal UI."""
    # Initialize the agent
    agent = Agent(
        model="claude-3-5-sonnet-latest",
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
    )

    # Start the Python development container
    print("Starting Python development container...")
    start_python_dev_container("python-dev")
    print("Container started successfully!")

    console = Console()
    status = Status("")

    print("\n🧠 Welcome to the Agentic Loop Terminal!")
    print("Type your requests and watch the agent work step by step.")
    print("Type 'quit' or 'exit' to stop.\n")

    while True:
        console.print(Rule("[bold blue]User[/bold blue]"))
        query = input("\nUser: ").strip()

        if query.lower() in ["quit", "exit", "q"]:
            print("Goodbye!")
            break

        if not query:
            continue

        # Add user message to agent
        agent.add_user_message(query)

        console.print(Rule("[bold blue]Agentic Loop[/bold blue]"))

        # Process agent events
        async for event in agent.run():
            match event:
                case EventText(text=text):
                    print(text, end="", flush=True)

                case EventToolUse(tool=tool):
                    status.stop()
                    print("\n")

                    match tool:
                        case ToolRunCommandInDevContainer(command=cmd):
                            panel = Panel(
                                f"[bold cyan]Command:[/bold cyan] {cmd}",
                                title="🔧 Tool Call: ToolRunCommandInDevContainer",
                                border_style="green",
                            )
                        case ToolUpsertFile(file_path=file_path, content=content):
                            # Truncate content for display if it's too long
                            display_content = content[:200] + "..." if len(content) > 200 else content
                            panel = Panel(
                                f"[bold cyan]File Path:[/bold cyan] {file_path}\n"
                                f"[bold cyan]Content:[/bold cyan]\n{display_content}",
                                title="📝 Tool Call: ToolUpsertFile",
                                border_style="green",
                            )
                        case _ if isinstance(tool, ToolInteractWithUser):
                            panel = Panel(
                                f"[bold cyan]Query:[/bold cyan] {tool.query}",
                                title="💬 Tool Call: ToolInteractWithUser",
                                border_style="green",
                            )
                        case _:
                            panel = Panel(
                                f"[bold cyan]{tool}[/bold cyan]",
                                title="🔧 Tool Call",
                                border_style="green",
                            )

                    console.print(panel)
                    status.update("Executing tool...")
                    status.start()

                case EventToolResult(result=result):
                    status.stop()
                    panel = Panel(
                        f"[bold green]{result}[/bold green]",
                        title="✅ Tool Result",
                        border_style="green",
                    )
                    console.print(panel)
                    print()

        print("\n")


if __name__ == "__main__":
    asyncio.run(main())