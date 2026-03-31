from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from app.domain.enums import Color, PieceType

if TYPE_CHECKING:
    from app.domain.board import Board
    from app.domain.move import Move
    from app.domain.position import Position


class Piece(ABC):
    def __init__(self, color: Color, piece_type: PieceType, has_moved: bool = False) -> None:
        self.color = color
        self.piece_type = piece_type
        self.has_moved = has_moved

    @abstractmethod
    def candidate_moves(self, position: "Position", board: "Board") -> list["Move"]:
        """Raw moves ignoring check exposure — filtered by MoveGenerator."""
        ...

    def with_moved(self) -> "Piece":
        """Return a copy of this piece with has_moved=True."""
        return self._copy(has_moved=True)

    def _copy(self, has_moved: bool | None = None) -> "Piece":
        raise NotImplementedError  # pragma: no cover

    def to_dict(self) -> dict:
        return {
            "piece_type": self.piece_type.value,
            "color": self.color.value,
            "has_moved": self.has_moved,
        }

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.color.value})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Piece):
            return NotImplemented
        return (
            self.color == other.color
            and self.piece_type == other.piece_type
            and self.has_moved == other.has_moved
        )

    def __hash__(self) -> int:
        return hash((self.color, self.piece_type, self.has_moved))
