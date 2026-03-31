from __future__ import annotations

from typing import TYPE_CHECKING

from app.domain.enums import Color
from app.domain.move import Move

if TYPE_CHECKING:
    from app.domain.board import Board
    from app.domain.position import Position


class MoveGenerator:
    @staticmethod
    def legal_moves(pos: "Position", board: "Board", color: Color) -> list[Move]:
        piece = board.piece_at(pos)
        if piece is None or piece.color != color:
            return []

        from app.domain.check_detector import CheckDetector

        legal: list[Move] = []
        for move in piece.candidate_moves(pos, board):
            board_after = board.apply_move(move)
            if not CheckDetector.is_in_check(board_after, color):
                legal.append(move)
        return legal

    @staticmethod
    def all_legal_moves(board: "Board", color: Color) -> dict["Position", list[Move]]:
        result: dict["Position", list[Move]] = {}
        for pos, _ in board.all_pieces(color):
            moves = MoveGenerator.legal_moves(pos, board, color)
            if moves:
                result[pos] = moves
        return result

    @staticmethod
    def has_any_legal_move(board: "Board", color: Color) -> bool:
        for pos, _ in board.all_pieces(color):
            if MoveGenerator.legal_moves(pos, board, color):
                return True
        return False
