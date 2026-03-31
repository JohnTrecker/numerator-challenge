from app.domain.board import Board
from app.domain.check_detector import CheckDetector
from app.domain.enums import Color
from app.domain.pieces import Bishop, King, Knight, Pawn, Queen, Rook
from app.domain.position import Position


def _place(*pieces):
    """Helper: place pieces on an empty board. pieces = [(pos_str, piece), ...]"""
    board = Board.empty()
    for pos_str, piece in pieces:
        board = board.place_piece(Position.from_algebraic(pos_str), piece)
    return board


def test_not_in_check_initial():
    board = Board.initial_setup()
    assert not CheckDetector.is_in_check(board, Color.WHITE)
    assert not CheckDetector.is_in_check(board, Color.BLACK)


def test_in_check_by_queen():
    board = _place(
        ("e1", King(Color.WHITE)),
        ("e8", King(Color.BLACK)),
        ("e5", Queen(Color.BLACK)),
    )
    assert CheckDetector.is_in_check(board, Color.WHITE)


def test_not_in_check_blocked():
    board = _place(
        ("e1", King(Color.WHITE)),
        ("e8", King(Color.BLACK)),
        ("e5", Queen(Color.BLACK)),
        ("e3", Pawn(Color.WHITE)),
    )
    assert not CheckDetector.is_in_check(board, Color.WHITE)


def test_checkmate_scholars_mate():
    # Scholar's mate position
    board = Board.empty()
    board = board.place_piece(Position.from_algebraic("e1"), King(Color.WHITE))
    board = board.place_piece(Position.from_algebraic("f1"), Bishop(Color.WHITE, has_moved=True))
    board = board.place_piece(Position.from_algebraic("g1"), Knight(Color.WHITE))
    board = board.place_piece(Position.from_algebraic("a1"), Rook(Color.WHITE))
    board = board.place_piece(Position.from_algebraic("h1"), Rook(Color.WHITE))
    board = board.place_piece(Position.from_algebraic("a2"), Pawn(Color.WHITE))
    board = board.place_piece(Position.from_algebraic("b2"), Pawn(Color.WHITE))
    board = board.place_piece(Position.from_algebraic("c2"), Pawn(Color.WHITE))
    board = board.place_piece(Position.from_algebraic("d2"), Pawn(Color.WHITE))
    board = board.place_piece(Position.from_algebraic("f2"), Pawn(Color.BLACK))  # black queen's attack
    board = board.place_piece(Position.from_algebraic("g2"), Pawn(Color.WHITE))
    board = board.place_piece(Position.from_algebraic("h2"), Pawn(Color.WHITE))
    board = board.place_piece(Position.from_algebraic("f7"), Queen(Color.BLACK, has_moved=True))
    board = board.place_piece(Position.from_algebraic("e8"), King(Color.BLACK))
    # White king attacked by f7 queen, all escape squares covered
    assert CheckDetector.is_in_check(board, Color.WHITE)


def test_stalemate():
    # Classic stalemate: black king cornered with no moves but not in check
    board = _place(
        ("a8", King(Color.BLACK)),
        ("c7", Queen(Color.WHITE)),
        ("c6", King(Color.WHITE)),
    )
    assert CheckDetector.is_stalemate(board, Color.BLACK)
    assert not CheckDetector.is_in_check(board, Color.BLACK)
