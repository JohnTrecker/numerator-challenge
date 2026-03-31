from __future__ import annotations

from typing import TYPE_CHECKING

from app.domain.enums import Color

if TYPE_CHECKING:
    from app.domain.board import Board


class CheckDetector:
    @staticmethod
    def is_in_check(board: "Board", color: Color) -> bool:
        try:
            king_pos = board.find_king(color)
        except ValueError:
            return False

        opponent = color.opponent()
        for pos, piece in board.all_pieces(opponent):
            for move in piece.candidate_moves(pos, board):
                if move.to_pos == king_pos:
                    return True
        return False

    @staticmethod
    def is_checkmate(board: "Board", color: Color) -> bool:
        from app.domain.move_generator import MoveGenerator
        return (
            CheckDetector.is_in_check(board, color)
            and not MoveGenerator.has_any_legal_move(board, color)
        )

    @staticmethod
    def is_stalemate(board: "Board", color: Color) -> bool:
        from app.domain.move_generator import MoveGenerator
        return (
            not CheckDetector.is_in_check(board, color)
            and not MoveGenerator.has_any_legal_move(board, color)
        )
