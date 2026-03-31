"""Extra coverage for MoveGenerator edge cases."""
from app.domain.board import Board
from app.domain.enums import Color
from app.domain.move_generator import MoveGenerator
from app.domain.pieces import Pawn
from app.domain.position import Position


def test_legal_moves_empty_square():
    board = Board.initial_setup()
    moves = MoveGenerator.legal_moves(Position.from_algebraic("e4"), board, Color.WHITE)
    assert moves == []


def test_legal_moves_wrong_color():
    board = Board.initial_setup()
    # e2 has a white pawn; asking for black's legal moves there returns nothing
    moves = MoveGenerator.legal_moves(Position.from_algebraic("e2"), board, Color.BLACK)
    assert moves == []


def test_has_any_legal_move_initial():
    board = Board.initial_setup()
    assert MoveGenerator.has_any_legal_move(board, Color.WHITE)
    assert MoveGenerator.has_any_legal_move(board, Color.BLACK)
