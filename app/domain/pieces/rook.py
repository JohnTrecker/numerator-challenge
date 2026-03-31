from __future__ import annotations

from typing import TYPE_CHECKING

from app.domain.enums import Color, PieceType
from app.domain.move import Move
from app.domain.pieces.bishop import _ray_moves
from app.domain.pieces.piece import Piece

if TYPE_CHECKING:
    from app.domain.board import Board
    from app.domain.position import Position

_ORTHOGONAL_DIRECTIONS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


class Rook(Piece):
    def __init__(self, color: Color, has_moved: bool = False) -> None:
        super().__init__(color, PieceType.ROOK, has_moved)

    def _copy(self, has_moved: bool | None = None) -> "Rook":
        return Rook(self.color, has_moved if has_moved is not None else self.has_moved)

    def candidate_moves(self, position: "Position", board: "Board") -> list[Move]:
        return _ray_moves(self.color, position, board, _ORTHOGONAL_DIRECTIONS)
