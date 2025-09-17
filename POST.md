# 🧠 Let's build our own Agentic Loop, running in our own terminal, from scratch (Baby Manus)

**Tutorial**

**Original Reddit Post**: https://www.reddit.com/r/AI_Agents/comments/1js1xjz/lets_build_our_own_agentic_loop_running_in_our/ by u/JimZerChapirov

Hi guys, today I'd like to share with you an in depth tutorial about creating your own agentic loop from scratch. By the end of this tutorial, you'll have a working "Baby Manus" that runs on your terminal.

I wrote a tutorial about MCP 2 weeks ago that seems to be appreciated on this sub-reddit, I had quite interesting discussions in the comment and so I wanted to keep posting here tutorials about AI and Agents.

Be ready for a long post as we dive deep into how agents work. The code is entirely available on GitHub, I will use many snippets extracted from the code in this post to make it self-contained, but you can clone the code and refer to it for completeness. (Link to the full code in comments)

If you prefer a visual walkthrough of this implementation, I also have a video tutorial covering this project that you might find helpful. Note that it's just a bonus, the Reddit post + GitHub are understand and reproduce. (Link in comments)

**Let's Go!**

## Diving Deep: Why Build Your Own AI Agent From Scratch?

In essence, an agentic loop is the core mechanism that allows AI agents to perform complex tasks through iterative reasoning and action. Instead of just a single input-output exchange, an agentic loop enables the agent to analyze a problem, break it down into smaller steps, take actions (like calling tools), observe the results, and then refine its approach based on those observations. It's this looping process that separates basic AI models from truly capable AI agents.

Why should you consider building your own agentic loop? While there are many great agent SDKs out there, crafting your own from scratch gives you deep insight into how these systems really work. You gain a much deeper understanding of the challenges and trade-offs involved in agent design, plus you get complete control over customization and extension.

In this article, we'll explore the process of building a terminal-based agent capable of achieving complex coding tasks. It as a simplified, more accessible version of advanced agents like Manus, running right in your terminal.

This agent will showcase some important capabilities:

- **Multi-step reasoning**: Breaking down complex tasks into manageable steps.
- **File creation and manipulation**: Writing and modifying code files.
- **Code execution**: Running code within a controlled environment.
- **Docker isolation**: Ensuring safe code execution within a Docker container.
- **Automated testing**: Verifying code correctness through test execution.
- **Iterative refinement**: Improving code based on test results and feedback.

While this implementation uses Claude via the Anthropic SDK for its language model, the underlying principles and architectural patterns are applicable to a wide range of models and tools.

Next, let's dive into the architecture of our agentic loop and the key components involved.

## Example Use Cases

Let's explore some practical examples of what the agent built with this approach can achieve, highlighting its ability to handle complex, multi-step tasks.

### 1. Creating a Web-Based 3D Game

In this example, I use the agent to generate a web game using ThreeJS and serving it using a python server via port mapped to the host. Then I iterate on the game changing colors and adding objects.

All AI actions happen in a dev docker container (file creation, code execution, ...)

(Link to the demo video in comments)

### 2. Building a FastAPI Server with SQLite

In this example, I use the agent to generate a FastAPI server with a SQLite database to persist state. I ask the model to generate CRUD routes and run the server so I can interact with the API.

All AI actions happen in a dev docker container (file creation, code execution, ...)

(Link to the demo video in comments)

### 3. Data Science Workflow

In this example, I use the agent to download a dataset, train a machine learning model and display accuracy metrics, the I follow up asking to add cross-validation.

All AI actions happen in a dev docker container (file creation, code execution, ...)

(Link to the demo video in comments)

Hopefully, these examples give you a better idea of what you can build by creating your own agentic loop, and you're hyped for the tutorial :).

## Project Architecture Overview

Before we dive into the code, let's take a bird's-eye view of the agent's architecture. This project is structured into four main components:

- **agent.py**: This file defines the core Agent class, which orchestrates the entire agentic loop. It's responsible for managing the agent's state, interacting with the language model, and executing tools.
- **tools.py**: This module defines the tools that the agent can use, such as running commands in a Docker container or creating/updating files. Each tool is implemented as a class inheriting from a base Tool class.
- **clients.py**: This file initializes and exposes the clients used for interacting with external services, specifically the Anthropic API and the Docker daemon.
- **simple_ui.py**: This script provides a simple terminal-based user interface for interacting with the agent. It handles user input, displays agent output, and manages the execution of the agentic loop.

The flow of information through the system can be summarized as follows:

1. User sends a message to the agent through the simple_ui.py interface.
2. The Agent class in agent.py passes this message to the Claude model using the Anthropic client in clients.py.
3. The model decides whether to perform a tool action (e.g., run a command, create a file) or provide a text output.
4. If the model chooses a tool action, the Agent class executes the corresponding tool defined in tools.py, potentially interacting with the Docker daemon via the Docker client in clients.py. The tool result is then fed back to the model.
5. Steps 2-4 loop until the model provides a text output, which is then displayed to the user through simple_ui.py.

This architecture differs significantly from simpler, one-step agents. Instead of just a single prompt -> response cycle, this agent can reason, plan, and execute multiple steps to achieve a complex goal. It can use tools, get feedback, and iterate until the task is completed, making it much more powerful and versatile.

The key to this iterative process is the agentic_loop method within the Agent class:

```python
async def agentic_loop(
    self,
) -> AsyncGenerator[AgentEvent, None]:
    async for attempt in AsyncRetrying(
        stop=stop_after_attempt(3), wait=wait_fixed(3)
    ):
        with attempt:
            async with anthropic_client.messages.stream(
                max_tokens=8000,
                messages=self.messages,
                model=self.model,
                tools=self.avaialble_tools,
                system=self.system_prompt,
            ) as stream:
                async for event in stream:
                    if event.type == "text":
                        event.text
                        yield EventText(text=event.text)
                    if event.type == "input_json":
                        yield EventInputJson(partial_json=event.partial_json)
                        event.partial_json
                        event.snapshot
                    if event.type == "thinking":
                        ...
                    elif event.type == "content_block_stop":
                        ...
                accumulated = await stream.get_final_message()
```

This function continuously interacts with the language model, executing tool calls as needed, until the model produces a final text completion. The AsyncRetrying decorator handles potential API errors, making the agent more resilient.

## The Core Agent Implementation

At the heart of any AI agent is the mechanism that allows it to reason, plan, and execute tasks. In this implementation, that's handled by the Agent class and its central agentic_loop method. Let's break down how it works.

The Agent class encapsulates the agent's state and behavior. Here's the class definition:

```python
@dataclass
class Agent:
    system_prompt: str
    model: ModelParam
    tools: list[Tool]
    messages: list[MessageParam] = field(default_factory=list)
    avaialble_tools: list[ToolUnionParam] = field(default_factory=list)

    def __post_init__(self):
        self.avaialble_tools = [
            {
                "name": tool.__name__,
                "description": tool.__doc__ or "",
                "input_schema": tool.model_json_schema(),
            }
            for tool in self.tools
        ]
```

- **system_prompt**: This is the guiding set of instructions that shapes the agent's behavior. It dictates how the agent should approach tasks, use tools, and interact with the user.
- **model**: Specifies the AI model to be used (e.g., Claude 3 Sonnet).
- **tools**: A list of Tool objects that the agent can use to interact with the environment.
- **messages**: This is a crucial attribute that maintains the agent's memory. It stores the entire conversation history, including user inputs, agent responses, tool calls, and tool results. This allows the agent to reason about past interactions and maintain context over multiple steps.
- **available_tools**: A formatted list of tools that the model can understand and use.

The __post_init__ method formats the tools into a structure that the language model can understand, extracting the name, description, and input schema from each tool. This is how the agent knows what tools are available and how to use them.

To add messages to the conversation history, the add_user_message method is used:

```python
def add_user_message(self, message: str):
    self.messages.append(MessageParam(role="user", content=message))
```

This simple method appends a new user message to the messages list, ensuring that the agent remembers what the user has said.

The real magic happens in the agentic_loop method. This is the core of the agent's reasoning process:

```python
async def agentic_loop(
    self,
) -> AsyncGenerator[AgentEvent, None]:
    async for attempt in AsyncRetrying(
        stop=stop_after_attempt(3), wait=wait_fixed(3)
    ):
        with attempt:
            async with anthropic_client.messages.stream(
                max_tokens=8000,
                messages=self.messages,
                model=self.model,
                tools=self.avaialble_tools,
                system=self.system_prompt,
            ) as stream:
```

The AsyncRetrying decorator from the tenacity library implements a retry mechanism. If the API call to the language model fails (e.g., due to a network error or rate limiting), it will retry the call up to 3 times, waiting 3 seconds between each attempt. This makes the agent more resilient to temporary API issues.

The anthropic_client.messages.stream method sends the current conversation history (messages), the available tools (avaialble_tools), and the system prompt (system_prompt) to the language model. It uses streaming to provide real-time feedback.

The loop then processes events from the stream:

```python
async for event in stream:
    if event.type == "text":
        event.text
        yield EventText(text=event.text)
    if event.type == "input_json":
        yield EventInputJson(partial_json=event.partial_json)
        event.partial_json
        event.snapshot
    if event.type == "thinking":
        ...
    elif event.type == "content_block_stop":
        ...
accumulated = await stream.get_final_message()
```

This part of the loop handles different types of events received from the Anthropic API:

- **text**: Represents a chunk of text generated by the model. The yield EventText(text=event.text) line streams this text to the user interface, providing real-time feedback as the agent is "thinking".
- **input_json**: Represents structured input for a tool call.

The accumulated = await stream.get_final_message() retrieves the complete message from the stream after all events have been processed.

If the model decides to use a tool, the code handles the tool call:

```python
        for content in accumulated.content:
            if content.type == "tool_use":
                tool_name = content.name
                tool_args = content.input

                for tool in self.tools:
                    if tool.__name__ == tool_name:
                        t = tool.model_validate(tool_args)
                        yield EventToolUse(tool=t)
                        result = await t()
                        yield EventToolResult(tool=t, result=result)
                        self.messages.append(
                            MessageParam(
                                role="user",
                                content=[
                                    ToolResultBlockParam(
                                        type="tool_result",
                                        tool_use_id=content.id,
                                        content=result,
                                    )
                                ],
                            )
                        )
```

1. The code iterates through the content of the accumulated message, looking for tool_use blocks.
2. When a tool_use block is found, it extracts the tool name and arguments.
3. It then finds the corresponding Tool object from the tools list.
4. The model_validate method from Pydantic validates the arguments against the tool's input schema.
5. The yield EventToolUse(tool=t) emits an event to the UI indicating that a tool is being used.
6. The result = await t() line actually calls the tool and gets the result.
7. The yield EventToolResult(tool=t, result=result) emits an event to the UI with the tool's result.
8. Finally, the tool's result is appended to the messages list as a user message with the tool_result role. This is how the agent "remembers" the result of the tool call and can use it in subsequent reasoning steps.

The agentic loop is designed to handle multi-step reasoning, and it does so through a recursive call:

```python
if accumulated.stop_reason == "tool_use":
    async for e in self.agentic_loop():
        yield e
```

If the model's stop_reason is tool_use, it means that the model wants to use another tool. In this case, the agentic_loop calls itself recursively. This allows the agent to chain together multiple tool calls in order to achieve a complex goal. Each recursive call adds to the messages history, allowing the agent to maintain context across multiple steps.

By combining these elements, the Agent class and the agentic_loop method create a powerful mechanism for building AI agents that can reason, plan, and execute tasks in a dynamic and interactive way.

## Defining Tools for the Agent

A crucial aspect of building an effective AI agent lies in defining the tools it can use. These tools provide the agent with the ability to interact with its environment and perform specific tasks. Here's how the tools are structured and implemented in this particular agent setup:

First, we define a base Tool class:

```python
class Tool(BaseModel):
    async def __call__(self) -> str:
        raise NotImplementedError
```

This base class uses pydantic.BaseModel for structure and validation. The __call__ method is defined as an abstract method, ensuring that all derived tool classes implement their own execution logic.

Each specific tool extends this base class to provide different functionalities. It's important to provide good docstrings, because they are used to describe the tool's functionality to the AI model.

For instance, here's a tool for running commands inside a Docker development container:

```python
class ToolRunCommandInDevContainer(Tool):
    """Run a command in the dev container you have at your disposal to test and run code.
    The command will run in the container and the output will be returned.
    The container is a Python development container with Python 3.12 installed.
    It has the port 8888 exposed to the host in case the user asks you to run an http server.
    """

    command: str

    def _run(self) -> str:
        container = docker_client.containers.get("python-dev")
        exec_command = f"bash -c '{self.command}'"

        try:
            res = container.exec_run(exec_command)
            output = res.output.decode("utf-8")
        except Exception as e:
            output = f"""Error: {e}
 here is how I run your command: {exec_command}"""

        return output

    async def __call__(self) -> str:
        return await asyncio.to_thread(self._run)
```

This ToolRunCommandInDevContainer allows the agent to execute arbitrary commands within a pre-configured Docker container named python-dev. This is useful for running code, installing dependencies, or performing other system-level operations. The _run method contains the synchronous logic for interacting with the Docker API, and asyncio.to_thread makes it compatible with the asynchronous agent loop. Error handling is also included, providing informative error messages back to the agent if a command fails.

Another essential tool is the ability to create or update files:

```python
class ToolUpsertFile(Tool):
    """Create a file in the dev container you have at your disposal to test and run code.
    If the file exsits, it will be updated, otherwise it will be created.
    """

    file_path: str = Field(description="The path to the file to create or update")
    content: str = Field(description="The content of the file")

    def _run(self) -> str:
        container = docker_client.containers.get("python-dev")

        # Command to write the file using cat and stdin
        cmd = f'sh -c "cat > {self.file_path}"'

        # Execute the command with stdin enabled
        _, socket = container.exec_run(
            cmd, stdin=True, stdout=True, stderr=True, stream=False, socket=True
        )
        socket._sock.sendall((self.content + "\n").encode("utf-8"))
        socket._sock.close()

        return "File written successfully"

    async def __call__(self) -> str:
        return await asyncio.to_thread(self._run)
```

The ToolUpsertFile tool enables the agent to write or modify files within the Docker container. This is a fundamental capability for any agent that needs to generate or alter code. It uses a cat command streamed via a socket to handle file content with potentially special characters. Again, the synchronous Docker API calls are wrapped using asyncio.to_thread for asynchronous compatibility.

To facilitate user interaction, a tool is created dynamically:

```python
def create_tool_interact_with_user(
    prompter: Callable[[str], Awaitable[str]],
) -> Type[Tool]:
    class ToolInteractWithUser(Tool):
        """This tool will ask the user to clarify their request, provide your query and it will be asked to the user
        you'll get the answer. Make sure that the content in display is properly markdowned, for instance if you display code, use the triple backticks to display it properly with the language specified for highlighting.
        """

        query: str = Field(description="The query to ask the user")
        display: str = Field(
            description="The interface has a pannel on the right to diaplay artifacts why you asks your query, use this field to display the artifacts, for instance code or file content, you must give the entire content to dispplay, or use an empty string if you don't want to display anything."
        )

        async def __call__(self) -> str:
            res = await prompter(self.query)
            return res

    return ToolInteractWithUser
```

This create_tool_interact_with_user function dynamically generates a tool that allows the agent to ask clarifying questions to the user. It takes a prompter function as input, which handles the actual interaction with the user (e.g., displaying a prompt in the terminal and reading the user's response). This allows the agent to gather more information and refine its approach.

The agent uses a Docker container to isolate code execution:

```python
def start_python_dev_container(container_name: str) -> None:
    """Start a Python development container"""
    try:
        existing_container = docker_client.containers.get(container_name)
        if existing_container.status == "running":
            existing_container.kill()
        existing_container.remove()
    except docker_errors.NotFound:
        pass

    volume_path = str(Path(".scratchpad").absolute())

    docker_client.containers.run(
        "python:3.12",
        detach=True,
        name=container_name,
        ports={"8888/tcp": 8888},
        tty=True,
        stdin_open=True,
        working_dir="/app",
        command="bash -c 'mkdir -p /app && tail -f /dev/null'",
    )
```

This function ensures that a consistent and isolated Python development environment is available. It also maps port 8888, which is useful for running http servers.

The use of Pydantic for defining the tools is crucial, as it automatically generates JSON schemas that describe the tool's inputs and outputs. These schemas are then used by the AI model to understand how to invoke the tools correctly.

By combining these tools, the agent can perform complex tasks such as coding, testing, and interacting with users in a controlled and modular fashion.

## Building the Terminal UI

One of the most satisfying parts of building your own agentic loop is creating a user interface to interact with it. In this implementation, a terminal UI is built to beautifully display the agent's thoughts, actions, and results. This section will break down the UI's key components and how they connect to the agent's event stream.

The UI leverages the rich library to enhance the terminal output with colors, styles, and panels. This makes it easier to follow the agent's reasoning and understand its actions.

First, let's look at how the UI handles prompting the user for input:

```python
async def get_prompt_from_user(query: str) -> str:
    print()
    res = Prompt.ask(
        f"[italic yellow]{query}[/italic yellow]\n[bold red]User answer[/bold red]"
    )
    print()
    return res
```

This function uses rich.prompt.Prompt to display a formatted query to the user and capture their response. The query is displayed in italic yellow, and a bold red prompt indicates where the user should enter their answer. The function then returns the user's input as a string.

Next, the UI defines the tools available to the agent, including a special tool for interacting with the user:

```python
ToolInteractWithUser = create_tool_interact_with_user(get_prompt_from_user)
tools = [
    ToolRunCommandInDevContainer,
    ToolUpsertFile,
    ToolInteractWithUser,
]
```

Here, create_tool_interact_with_user is used to create a tool that, when called by the agent, will display a prompt to the user using the get_prompt_from_user function defined above. The available tools for the agent include the interaction tool and also tools for running commands in a development container (ToolRunCommandInDevContainer) and for creating/updating files (ToolUpsertFile).

The heart of the UI is the main function, which sets up the agent and processes events in a loop:

```python
async def main():
    agent = Agent(
        model="claude-3-5-sonnet-latest",
        tools=tools,
        system_prompt="""
        # System prompt content
        """,
    )

    start_python_dev_container("python-dev")
    console = Console()

    status = Status("")

    while True:
        console.print(Rule("[bold blue]User[/bold blue]"))
        query = input("\nUser: ").strip()
        agent.add_user_message(
            query,
        )
        console.print(Rule("[bold blue]Agentic Loop[/bold blue]"))
        async for x in agent.run():
            match x:
                case EventText(text=t):
                    print(t, end="", flush=True)
                case EventToolUse(tool=t):
                    match t:
                        case ToolRunCommandInDevContainer(command=cmd):
                            status.update(f"Tool: {t}")
                            panel = Panel(
                                f"[bold cyan]{t}[/bold cyan]\n\n"
                                + "\n".join(
                                    f"[yellow]{k}:[/yellow] {v}"
                                    for k, v in t.model_dump().items()
                                ),
                                title="Tool Call: ToolRunCommandInDevContainer",
                                border_style="green",
                            )
                            status.start()
                        case ToolUpsertFile(file_path=file_path, content=content):
                            # Tool handling code
                        case _ if isinstance(t, ToolInteractWithUser):
                            # Interactive tool handling
                        case _:
                            print(t)
                    print()
                    status.stop()
                    print()
                    console.print(panel)
                    print()
                case EventToolResult(result=r):
                    pannel = Panel(
                        f"[bold green]{r}[/bold green]",
                        title="Tool Result",
                        border_style="green",
                    )
                    console.print(pannel)
        print()
```

Here's how the UI works:

1. **Initialization**: An Agent instance is created with a specified model, tools, and system prompt. A Docker container is started to provide a sandboxed environment for code execution.

2. **User Input**: The UI prompts the user for input using a standard input() function and adds the message to the agent's history.

3. **Event-Driven Processing**: The agent.run() method is called, which returns an asynchronous generator of AgentEvent objects. The UI iterates over these events and processes them based on their type. This is where the streaming feedback pattern takes hold, with the agent providing bits of information in real-time.

4. **Pattern Matching**: A match statement is used to handle different types of events:

   - **EventText**: Text generated by the agent is printed to the console. This provides streaming feedback as the agent "thinks."
   - **EventToolUse**: When the agent calls a tool, the UI displays a panel with information about the tool call, using rich.panel.Panel for formatting. Specific formatting is applied to each tool, and a loading rich.status.Status is initiated.
   - **EventToolResult**: The result of a tool call is displayed in a green panel.

5. **Tool Handling**: The UI uses pattern matching to provide specific output depending on the Tool that is being called. The ToolRunCommandInDevContainer uses t.model_dump().items() to enumerate all input paramaters and display them in the panel.

This event-driven architecture, combined with the formatting capabilities of the rich library, creates a user-friendly and informative terminal UI for interacting with the agent. The UI provides streaming feedback, making it easy to follow the agent's progress and understand its reasoning.

## The System Prompt: Guiding Agent Behavior

A critical aspect of building effective AI agents lies in crafting a well-defined system prompt. This prompt acts as the agent's instruction manual, guiding its behavior and ensuring it aligns with your desired goals.

Let's break down the key sections and their importance:

**Request Analysis**: This section emphasizes the need to thoroughly understand the user's request before taking any action. It encourages the agent to identify the core requirements, programming languages, and any constraints. This is the foundation of the entire workflow, because it sets the tone for how well the agent will perform.

```xml
<request_analysis>
- Carefully read and understand the user's query.
- Break down the query into its main components:
a. Identify the programming language or framework required.
b. List the specific functionalities or features requested.
c. Note any constraints or specific requirements mentioned.
- Determine if any clarification is needed.
- Summarize the main coding task or problem to be solved.
</request_analysis>
```

**Clarification (if needed)**: The agent is explicitly instructed to use the ToolInteractWithUser when it's unsure about the request. This ensures that the agent doesn't proceed with incorrect assumptions, and actively seeks to gather what is needed to satisfy the task.

```
2. Clarification (if needed):
If the user's request is unclear or lacks necessary details, use the clarify tool to ask for more information. For example:
<clarify>
Could you please provide more details about [specific aspect of the request]? This will help me better understand your requirements and provide a more accurate solution.
</clarify>
```

**Test Design**: Before implementing any code, the agent is guided to write tests. This is a crucial step in ensuring the code functions as expected and meets the user's requirements. The prompt encourages the agent to consider normal scenarios, edge cases, and potential error conditions.

```xml
<test_design>
- Based on the user's requirements, design appropriate test cases:
a. Identify the main functionalities to be tested.
b. Create test cases for normal scenarios.
c. Design edge cases to test boundary conditions.
d. Consider potential error scenarios and create tests for them.
- Choose a suitable testing framework for the language/platform.
- Write the test code, ensuring each test is clear and focused.
</test_design>
```

**Implementation Strategy**: With validated tests in hand, the agent is then instructed to design a solution and implement the code. The prompt emphasizes clean code, clear comments, meaningful names, and adherence to coding standards and best practices. This increases the likelihood of a satisfactory result.

```xml
<implementation_strategy>
- Design the solution based on the validated tests:
a. Break down the problem into smaller, manageable components.
b. Outline the main functions or classes needed.
c. Plan the data structures and algorithms to be used.
- Write clean, efficient, and well-documented code:
a. Implement each component step by step.
b. Add clear comments explaining complex logic.
c. Use meaningful variable and function names.
- Consider best practices and coding standards for the specific language or framework being used.
- Implement error handling and input validation where necessary.
</implementation_strategy>
```

**Handling Long-Running Processes**: This section addresses a common challenge when building AI agents – the need to run processes that might take a significant amount of time. The prompt explicitly instructs the agent to use tmux to run these processes in the background, preventing the agent from becoming unresponsive.

```
7. Long-running Commands:
For commands that may take a while to complete, use tmux to run them in the background.
You should never ever run long-running commands in the main thread, as it will block the agent and prevent it from responding to the user. Example of long-running command:
- `python3 -m http.server 8888`
- `uvicorn main:app --host 0.0.0.0 --port 8888`

Here's the process:

<tmux_setup>
- Check if tmux is installed.
- If not, install it using in two steps: `apt update && apt install -y tmux`
- Use tmux to start a new session for the long-running command.
</tmux_setup>

Example tmux usage:
<tmux_command>
tmux new-session -d -s mysession "python3 -m http.server 8888"
</tmux_command>
```

It's a great idea to remind the agent to run certain commands in the background, and this does that explicitly.

**XML-like tags**: The use of XML-like tags (e.g., <request_analysis>, <clarify>, <test_design>) helps to structure the agent's thought process. These tags delineate specific stages in the problem-solving process, making it easier for the agent to follow the instructions and maintain a clear focus.

```
1. Analyze the Request:
<request_analysis>
- Carefully read and understand the user's query.
...
</request_analysis>
```

By carefully crafting a system prompt with a structured approach, an emphasis on testing, and clear guidelines for handling various scenarios, you can significantly improve the performance and reliability of your AI agents.

## Conclusion and Next Steps

Building your own agentic loop, even a basic one, offers deep insights into how these systems really work. You gain a much deeper understanding of the interplay between the language model, tools, and the iterative process that drives complex task completion. Even if you eventually opt to use higher-level agent frameworks like CrewAI or OpenAI Agent SDK, this foundational knowledge will be very helpful in debugging, customizing, and optimizing your agents.

Where could you take this further? There are tons of possibilities:

**Expanding the Toolset**: The current implementation includes tools for running commands, creating/updating files, and interacting with the user. You could add tools for web browsing (scrape website content, do research) or interacting with other APIs (e.g., fetching data from a weather service or a news aggregator).

For instance, the tools.py file currently defines tools like this:

```python
class ToolRunCommandInDevContainer(Tool):
    """Run a command in the dev container you have at your disposal to test and run code.
    The command will run in the container and the output will be returned.
    The container is a Python development container with Python 3.12 installed.
    It has the port 8888 exposed to the host in case the user asks you to run an http server.
    """

    command: str

    def _run(self) -> str:
        container = docker_client.containers.get("python-dev")
        exec_command = f"bash -c '{self.command}'"

        try:
            res = container.exec_run(exec_command)
            output = res.output.decode("utf-8")
        except Exception as e:
            output = f"""Error: {e}
here is how I run your command: {exec_command}"""

        return output

    async def __call__(self) -> str:
        return await asyncio.to_thread(self._run)
```

You could create a ToolBrowseWebsite class with similar structure using beautifulsoup4 or selenium.

**Improving the UI**: The current UI is simple – it just prints the agent's output to the terminal. You could create a more sophisticated interface using a library like Textual (which is already included in the pyproject.toml file).

**Addressing Limitations**: This implementation has limitations, especially in handling very long and complex tasks. The context window of the language model is finite, and the agent's memory (the messages list in agent.py) can become unwieldy. Techniques like summarization or using a vector database to store long-term memory could help address this.

```python
@dataclass
class Agent:
    system_prompt: str
    model: ModelParam
    tools: list[Tool]
    messages: list[MessageParam] = field(default_factory=list) # This is where messages are stored
    avaialble_tools: list[ToolUnionParam] = field(default_factory=list)
```

**Error Handling and Retry Mechanisms**: Enhance the error handling to gracefully manage unexpected issues, especially when interacting with external tools or APIs. Implement more sophisticated retry mechanisms with exponential backoff to handle transient failures.

Don't be afraid to experiment and adapt the code to your specific needs. The beauty of building your own agentic loop is the flexibility it provides.

I'd love to hear about your own agent implementations and extensions! Please share your experiences, challenges, and any interesting features you've added.