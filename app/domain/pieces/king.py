from __future__ import annotations

from typing import TYPE_CHECKING

from app.domain.enums import Color, MoveType, PieceType
from app.domain.move import Move
from app.domain.pieces.piece import Piece

if TYPE_CHECKING:
    from app.domain.board import Board
    from app.domain.position import Position

_KING_OFFSETS = [
    (1, 0), (-1, 0), (0, 1), (0, -1),
    (1, 1), (1, -1), (-1, 1), (-1, -1),
]


class King(Piece):
    def __init__(self, color: Color, has_moved: bool = False) -> None:
        super().__init__(color, PieceType.KING, has_moved)

    def _copy(self, has_moved: bool | None = None) -> "King":
        return King(self.color, has_moved if has_moved is not None else self.has_moved)

    def candidate_moves(self, position: "Position", board: "Board") -> list[Move]:
        moves: list[Move] = []
        for rank_delta, file_delta in _KING_OFFSETS:
            target = position.offset(rank_delta, file_delta)
            if target is None:
                continue
            if board.is_empty(target):
                moves.append(Move(position, target))
            elif board.is_occupied_by(target, self.color.opponent()):
                moves.append(Move(position, target, MoveType.CAPTURE))

        # Castling moves added by MoveGenerator after eligibility check
        if not self.has_moved:
            moves.extend(_castling_candidates(self.color, position, board))

        return moves


def _castling_candidates(color: Color, king_pos: "Position", board: "Board") -> list[Move]:
    from app.domain.check_detector import CheckDetector

    moves: list[Move] = []
    back_rank = 1 if color == Color.WHITE else 8

    if king_pos.rank != back_rank or king_pos.file != 5:
        return moves

    # Kingside: rook on file 8, squares 6 and 7 empty, king not passing through check
    rook_ks = king_pos.offset(0, 3)
    if rook_ks and board.is_rook_unmoved(rook_ks, color):
        sq6 = king_pos.offset(0, 1)
        sq7 = king_pos.offset(0, 2)
        if sq6 and sq7 and board.is_empty(sq6) and board.is_empty(sq7):
            if not CheckDetector.is_in_check(board, color):
                board_after_transit = board.apply_move(Move(king_pos, sq6))
                if not CheckDetector.is_in_check(board_after_transit, color):
                    moves.append(Move(king_pos, sq7, MoveType.CASTLE_KINGSIDE))

    # Queenside: rook on file 1, squares 2, 3, 4 empty, king not passing through check
    rook_qs = king_pos.offset(0, -4)
    if rook_qs and board.is_rook_unmoved(rook_qs, color):
        sq4 = king_pos.offset(0, -1)
        sq3 = king_pos.offset(0, -2)
        sq2 = king_pos.offset(0, -3)
        if sq4 and sq3 and sq2 and board.is_empty(sq4) and board.is_empty(sq3) and board.is_empty(sq2):
            if not CheckDetector.is_in_check(board, color):
                board_after_transit = board.apply_move(Move(king_pos, sq4))
                if not CheckDetector.is_in_check(board_after_transit, color):
                    moves.append(Move(king_pos, sq3, MoveType.CASTLE_QUEENSIDE))

    return moves
