from __future__ import annotations

from typing import TYPE_CHECKING

from app.domain.enums import Color, MoveType, PieceType
from app.domain.move import Move
from app.domain.pieces.piece import Piece

if TYPE_CHECKING:
    from app.domain.board import Board
    from app.domain.position import Position

_PROMOTION_TARGETS = [
    PieceType.QUEEN,
    PieceType.ROOK,
    PieceType.BISHOP,
    PieceType.KNIGHT,
]


class Pawn(Piece):
    def __init__(self, color: Color, has_moved: bool = False) -> None:
        super().__init__(color, PieceType.PAWN, has_moved)

    def _copy(self, has_moved: bool | None = None) -> "Pawn":
        return Pawn(self.color, has_moved if has_moved is not None else self.has_moved)

    def candidate_moves(self, position: "Position", board: "Board") -> list[Move]:
        moves: list[Move] = []
        direction = 1 if self.color == Color.WHITE else -1
        start_rank = 2 if self.color == Color.WHITE else 7
        promotion_rank = 8 if self.color == Color.WHITE else 1

        # One square forward
        one_forward = position.offset(direction, 0)
        if one_forward and board.is_empty(one_forward):
            if one_forward.rank == promotion_rank:
                moves.extend(
                    Move(position, one_forward, MoveType.PROMOTION, pt)
                    for pt in _PROMOTION_TARGETS
                )
            else:
                moves.append(Move(position, one_forward))

            # Two squares forward from starting rank
            if position.rank == start_rank:
                two_forward = position.offset(2 * direction, 0)
                if two_forward and board.is_empty(two_forward):
                    moves.append(Move(position, two_forward))

        # Diagonal captures
        for file_delta in (-1, 1):
            diag = position.offset(direction, file_delta)
            if diag is None:
                continue

            if board.is_occupied_by(diag, self.color.opponent()):
                if diag.rank == promotion_rank:
                    moves.extend(
                        Move(position, diag, MoveType.PROMOTION_CAPTURE, pt)
                        for pt in _PROMOTION_TARGETS
                    )
                else:
                    moves.append(Move(position, diag, MoveType.CAPTURE))

            # En passant
            elif board.en_passant_target == diag:
                moves.append(Move(position, diag, MoveType.EN_PASSANT))

        return moves
