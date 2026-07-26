"""Factory Interfaces for constructing agents and prompt templates."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from src.agent_framework.config import AgentSettings
from src.agent_framework.domain.base import BaseAgent
from src.agent_framework.domain.dtos import PromptTemplateDTO


class IAgentFactory(ABC):
    """Abstract factory for instantiating configured BaseAgent instances."""

    @abstractmethod
    def create_agent(self, agent_id: str, settings: AgentSettings | None = None) -> BaseAgent:
        """Construct and wire a full BaseAgent instance with injected dependencies."""
        raise NotImplementedError


class IPromptFactory(ABC):
    """Abstract factory for creating versioned PromptTemplateDTO declarations."""

    @abstractmethod
    def create_template(
        self,
        name: str,
        version: str,
        parameter_names: list[str],
        description: str,
    ) -> PromptTemplateDTO:
        """Construct a PromptTemplateDTO declaration."""
        raise NotImplementedError


__all__ = ["IAgentFactory", "IPromptFactory"]
