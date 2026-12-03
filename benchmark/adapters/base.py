"""Coding agent integration contract.

Agent adapters are not enabled in the pilot. The runner's --dry-run
evaluates baseline fixtures and must not be mistaken for agent performance.
"""
from abc import ABC,abstractmethod
from dataclasses import dataclass
from pathlib import Path

@dataclass
class AgentRun:
    agent: str
    case_id: str
    exit_code: int
    elapsed_seconds: float
    stdout: str=""
    stderr: str=""

class AgentAdapter(ABC):
    @abstractmethod
    def run(self,case:dict,workspace:Path)->AgentRun:
        """Apply a repair attempt in an isolated workspace."""
        raise NotImplementedError

class DryRunAdapter(AgentAdapter):
    def run(self,case:dict,workspace:Path)->AgentRun:
        return AgentRun(agent="dry-run",case_id=case["id"],exit_code=0,elapsed_seconds=0)
