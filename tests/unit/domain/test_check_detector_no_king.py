"""Test CheckDetector when no king is present."""
from app.domain.board import Board
from app.domain.check_detector import CheckDetector
from app.domain.enums import Color
from app.domain.pieces import Pawn
from app.domain.position import Position


def test_is_in_check_no_king_returns_false():
    board = Board.empty()
    board = board.place_piece(Position.from_algebraic("e4"), Pawn(Color.WHITE))
    # No king on board — should return False, not raise
    assert CheckDetector.is_in_check(board, Color.WHITE) is False
