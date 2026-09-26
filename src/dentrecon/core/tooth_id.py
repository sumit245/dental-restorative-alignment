"""Tooth identifiers: FDI, Universal, Palmer and internal canonical ID (SRS FR-AD-002).

Permanent dentition only. FDI is the source of truth; other systems are derived.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class ToothClass(StrEnum):
    CENTRAL_INCISOR = "central_incisor"
    LATERAL_INCISOR = "lateral_incisor"
    CANINE = "canine"
    FIRST_PREMOLAR = "first_premolar"
    SECOND_PREMOLAR = "second_premolar"
    FIRST_MOLAR = "first_molar"
    SECOND_MOLAR = "second_molar"
    THIRD_MOLAR = "third_molar"


class Arch(StrEnum):
    MAXILLARY = "maxillary"
    MANDIBULAR = "mandibular"


_CLASS_BY_POSITION = {i + 1: c for i, c in enumerate(ToothClass)}
_PALMER_QUADRANT = {1: "UR", 2: "UL", 3: "LL", 4: "LR"}


@dataclass(frozen=True, order=True)
class ToothId:
    quadrant: int
    position: int

    def __post_init__(self) -> None:
        if self.quadrant not in (1, 2, 3, 4):
            raise ValueError(f"permanent FDI quadrant must be 1-4, got {self.quadrant}")
        if not 1 <= self.position <= 8:
            raise ValueError(f"FDI position must be 1-8, got {self.position}")

    @classmethod
    def from_fdi(cls, fdi: str | int) -> ToothId:
        s = str(fdi)
        if len(s) != 2 or not s.isdigit():
            raise ValueError(f"invalid FDI code: {fdi!r}")
        return cls(int(s[0]), int(s[1]))

    @classmethod
    def from_universal(cls, number: int) -> ToothId:
        if not 1 <= number <= 32:
            raise ValueError(f"Universal number must be 1-32, got {number}")
        if number <= 8:
            return cls(1, 9 - number)
        if number <= 16:
            return cls(2, number - 8)
        if number <= 24:
            return cls(3, 25 - number)
        return cls(4, number - 24)

    @property
    def fdi(self) -> str:
        return f"{self.quadrant}{self.position}"

    @property
    def universal(self) -> int:
        q, p = self.quadrant, self.position
        return {1: 9 - p, 2: 8 + p, 3: 25 - p, 4: 24 + p}[q]

    @property
    def palmer(self) -> str:
        return f"{_PALMER_QUADRANT[self.quadrant]}{self.position}"

    @property
    def canonical(self) -> str:
        return f"FDI-{self.fdi}"

    @property
    def tooth_class(self) -> ToothClass:
        return _CLASS_BY_POSITION[self.position]

    @property
    def arch(self) -> Arch:
        return Arch.MAXILLARY if self.quadrant in (1, 2) else Arch.MANDIBULAR
