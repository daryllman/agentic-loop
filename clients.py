"""
Client initialization for external services.
This module sets up the Anthropic API client and Docker daemon client.
"""

import docker
from anthropic import Anthropic
import os

# Initialize Anthropic client
# You'll need to set your ANTHROPIC_API_KEY environment variable
anthropic_client = Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

# Initialize Docker client
docker_client = docker.from_env()