from __future__ import annotations

from typing import TYPE_CHECKING

from app.domain.enums import Color, MoveType, PieceType
from app.domain.move import Move
from app.domain.pieces.piece import Piece

if TYPE_CHECKING:
    from app.domain.board import Board
    from app.domain.position import Position

_KNIGHT_OFFSETS = [
    (2, 1), (2, -1), (-2, 1), (-2, -1),
    (1, 2), (1, -2), (-1, 2), (-1, -2),
]


class Knight(Piece):
    def __init__(self, color: Color, has_moved: bool = False) -> None:
        super().__init__(color, PieceType.KNIGHT, has_moved)

    def _copy(self, has_moved: bool | None = None) -> "Knight":
        return Knight(self.color, has_moved if has_moved is not None else self.has_moved)

    def candidate_moves(self, position: "Position", board: "Board") -> list[Move]:
        moves: list[Move] = []
        for rank_delta, file_delta in _KNIGHT_OFFSETS:
            target = position.offset(rank_delta, file_delta)
            if target is None:
                continue
            if board.is_empty(target):
                moves.append(Move(position, target))
            elif board.is_occupied_by(target, self.color.opponent()):
                moves.append(Move(position, target, MoveType.CAPTURE))
        return moves
