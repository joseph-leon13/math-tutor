"""Authored numerical lessons. The problem generator returns a prompt and an exact scalar."""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class ScalarLesson:
    id: str
    title: str
    tier: int
    needs: tuple[str, ...]
    principle: str
    condition: str
    example: str
    problem: Callable[[int], tuple[str, str]]
    nudge: str
    rule: str
    experiment: str
    predict: Callable[[np.ndarray], np.ndarray]
    challenge: str
    explanation: str
    stretch_nudge: str
    stretch_rule: str

    @property
    def subject(self) -> str:
        raise NotImplementedError


class ML(ScalarLesson):
    subject = "Data science & machine learning"


class Neural(ScalarLesson):
    subject = "Neural networks"


class StatisticsLesson(ScalarLesson):
    @property
    def subject(self) -> str:
        return "Statistical learning" if self.tier == 3 else "Statistics"


lesson = StatisticsLesson
