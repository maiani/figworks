"""Anchor points for figures and panels."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from typing import overload


@dataclass(frozen=True)
class Anchor:
    """A named absolute point in SVG pixel coordinates."""

    x: float
    y: float
    name: str | None = None

    def as_tuple(self) -> tuple[float, float]:
        return (self.x, self.y)

    def __iter__(self) -> Iterator[float]:
        return iter(self.as_tuple())

    def __len__(self) -> int:
        return 2

    @overload
    def __getitem__(self, index: int) -> float: ...

    @overload
    def __getitem__(self, index: slice) -> tuple[float, ...]: ...

    def __getitem__(self, index: int | slice) -> float | tuple[float, ...]:
        return self.as_tuple()[index]
