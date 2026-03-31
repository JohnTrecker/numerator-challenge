from __future__ import annotations

from typing import TYPE_CHECKING

from app.domain.enums import Color, MoveType, PieceType
from app.domain.move import Move
from app.domain.pieces.piece import Piece

if TYPE_CHECKING:
    from app.domain.board import Board
    from app.domain.position import Position

_DIAGONAL_DIRECTIONS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]


class Bishop(Piece):
    def __init__(self, color: Color, has_moved: bool = False) -> None:
        super().__init__(color, PieceType.BISHOP, has_moved)

    def _copy(self, has_moved: bool | None = None) -> "Bishop":
        return Bishop(self.color, has_moved if has_moved is not None else self.has_moved)

    def candidate_moves(self, position: "Position", board: "Board") -> list[Move]:
        return _ray_moves(self.color, position, board, _DIAGONAL_DIRECTIONS)


def _ray_moves(
    color: Color,
    position: "Position",
    board: "Board",
    directions: list[tuple[int, int]],
) -> list[Move]:
    moves: list[Move] = []
    for rank_delta, file_delta in directions:
        current = position
        while True:
            next_pos = current.offset(rank_delta, file_delta)
            if next_pos is None:
                break
            if board.is_empty(next_pos):
                moves.append(Move(position, next_pos))
                current = next_pos
            elif board.is_occupied_by(next_pos, color.opponent()):
                moves.append(Move(position, next_pos, MoveType.CAPTURE))
                break
            else:
                # Blocked by own piece
                break
    return moves
