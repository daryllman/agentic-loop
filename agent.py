"""
Core Agent implementation for the agentic loop.
This module contains the Agent class and event definitions.
"""

import asyncio
from dataclasses import dataclass, field
from typing import AsyncGenerator, List, Union

from anthropic.types import MessageParam, ToolUseBlockParam, ToolResultBlockParam
from anthropic._types import ModelParam
from anthropic.types.beta.tools import ToolUnionParam
from pydantic import BaseModel
from tenacity import AsyncRetrying, stop_after_attempt, wait_fixed

from clients import anthropic_client
from tools import Tool


class AgentEvent(BaseModel):
    """Base class for agent events."""
    pass


class EventText(AgentEvent):
    """Event for text output from the agent."""
    text: str


class EventInputJson(AgentEvent):
    """Event for JSON input during tool calls."""
    partial_json: str


class EventToolUse(AgentEvent):
    """Event when the agent uses a tool."""
    tool: Tool


class EventToolResult(AgentEvent):
    """Event for tool execution results."""
    tool: Tool
    result: str


@dataclass
class Agent:
    """Core Agent class that orchestrates the agentic loop."""

    system_prompt: str
    model: ModelParam
    tools: List[Tool]
    messages: List[MessageParam] = field(default_factory=list)
    available_tools: List[ToolUnionParam] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Initialize available tools for the model."""
        self.available_tools = [
            {
                "name": tool.__name__,
                "description": tool.__doc__ or "",
                "input_schema": tool.model_json_schema(),
            }
            for tool in self.tools
        ]

    def add_user_message(self, message: str) -> None:
        """Add a user message to the conversation history."""
        self.messages.append(MessageParam(role="user", content=message))

    async def agentic_loop(self) -> AsyncGenerator[AgentEvent, None]:
        """Core agentic loop that handles reasoning and tool execution."""
        async for attempt in AsyncRetrying(
            stop=stop_after_attempt(3), wait=wait_fixed(3)
        ):
            with attempt:
                async with anthropic_client.messages.stream(
                    max_tokens=8000,
                    messages=self.messages,
                    model=self.model,
                    tools=self.available_tools,
                    system=self.system_prompt,
                ) as stream:
                    async for event in stream:
                        if event.type == "text":
                            yield EventText(text=event.text)
                        elif event.type == "input_json":
                            yield EventInputJson(partial_json=event.partial_json)
                        elif event.type == "thinking":
                            # Handle thinking events if needed
                            pass
                        elif event.type == "content_block_stop":
                            # Handle content block stop events if needed
                            pass

                    accumulated = await stream.get_final_message()

                # Handle tool calls
                for content in accumulated.content:
                    if content.type == "tool_use":
                        tool_name = content.name
                        tool_args = content.input

                        # Find and execute the tool
                        for tool in self.tools:
                            if tool.__name__ == tool_name:
                                t = tool.model_validate(tool_args)
                                yield EventToolUse(tool=t)
                                result = await t()
                                yield EventToolResult(tool=t, result=result)

                                # Add tool result to conversation history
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

                # Check if we need to continue the loop
                if accumulated.stop_reason == "tool_use":
                    async for event in self.agentic_loop():
                        yield event
                else:
                    # Add the final response to conversation history
                    self.messages.append(
                        MessageParam(
                            role="assistant",
                            content=accumulated.content
                        )
                    )

    async def run(self) -> AsyncGenerator[AgentEvent, None]:
        """Run the agent and yield events."""
        async for event in self.agentic_loop():
            yield event