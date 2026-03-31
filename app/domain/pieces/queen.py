from __future__ import annotations

from typing import TYPE_CHECKING

from app.domain.enums import Color, PieceType
from app.domain.move import Move
from app.domain.pieces.bishop import _DIAGONAL_DIRECTIONS, _ray_moves
from app.domain.pieces.piece import Piece
from app.domain.pieces.rook import _ORTHOGONAL_DIRECTIONS

if TYPE_CHECKING:
    from app.domain.board import Board
    from app.domain.position import Position


class Queen(Piece):
    def __init__(self, color: Color, has_moved: bool = False) -> None:
        super().__init__(color, PieceType.QUEEN, has_moved)

    def _copy(self, has_moved: bool | None = None) -> "Queen":
        return Queen(self.color, has_moved if has_moved is not None else self.has_moved)

    def candidate_moves(self, position: "Position", board: "Board") -> list[Move]:
        return _ray_moves(
            self.color, position, board, _DIAGONAL_DIRECTIONS + _ORTHOGONAL_DIRECTIONS
        )
