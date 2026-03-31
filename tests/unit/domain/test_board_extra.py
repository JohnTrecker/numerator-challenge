"""Additional board tests for missing coverage."""
import pytest

from app.domain.board import Board
from app.domain.enums import Color, MoveType, PieceType
from app.domain.move import Move
from app.domain.pieces import King, Pawn, Queen, Rook
from app.domain.position import Position


def test_remove_piece():
    board = Board.initial_setup()
    pos = Position.from_algebraic("e2")
    new_board = board.remove_piece(pos)
    assert new_board.is_empty(pos)
    assert not board.is_empty(pos)  # original unchanged


def test_apply_move_no_piece_raises():
    board = Board.empty()
    with pytest.raises(ValueError, match="No piece at"):
        board.apply_move(Move(Position.from_algebraic("e4"), Position.from_algebraic("e5")))


def test_apply_move_castling_kingside():
    board = Board.empty()
    king = King(Color.WHITE)
    rook = Rook(Color.WHITE)
    board = board.place_piece(Position.from_algebraic("e1"), king)
    board = board.place_piece(Position.from_algebraic("h1"), rook)
    move = Move(Position.from_algebraic("e1"), Position.from_algebraic("g1"), MoveType.CASTLE_KINGSIDE)
    new_board = board.apply_move(move)
    assert new_board.piece_at(Position.from_algebraic("g1")).piece_type == PieceType.KING
    assert new_board.piece_at(Position.from_algebraic("f1")).piece_type == PieceType.ROOK
    assert new_board.is_empty(Position.from_algebraic("e1"))
    assert new_board.is_empty(Position.from_algebraic("h1"))


def test_apply_move_castling_queenside():
    board = Board.empty()
    king = King(Color.WHITE)
    rook = Rook(Color.WHITE)
    board = board.place_piece(Position.from_algebraic("e1"), king)
    board = board.place_piece(Position.from_algebraic("a1"), rook)
    move = Move(Position.from_algebraic("e1"), Position.from_algebraic("c1"), MoveType.CASTLE_QUEENSIDE)
    new_board = board.apply_move(move)
    assert new_board.piece_at(Position.from_algebraic("c1")).piece_type == PieceType.KING
    assert new_board.piece_at(Position.from_algebraic("d1")).piece_type == PieceType.ROOK


def test_apply_move_en_passant():
    board = Board.empty()
    white_pawn = Pawn(Color.WHITE, has_moved=True)
    black_pawn = Pawn(Color.BLACK, has_moved=True)
    board = board.place_piece(Position.from_algebraic("e5"), white_pawn)
    board = board.place_piece(Position.from_algebraic("d5"), black_pawn)
    board._squares = dict(board._squares)
    board.en_passant_target = Position.from_algebraic("d6")

    move = Move(Position.from_algebraic("e5"), Position.from_algebraic("d6"), MoveType.EN_PASSANT)
    new_board = board.apply_move(move)
    # White pawn moves to d6
    assert new_board.piece_at(Position.from_algebraic("d6")).piece_type == PieceType.PAWN
    # Black pawn at d5 is removed
    assert new_board.is_empty(Position.from_algebraic("d5"))


def test_apply_move_promotion():
    board = Board.empty()
    pawn = Pawn(Color.WHITE, has_moved=True)
    board = board.place_piece(Position.from_algebraic("e7"), pawn)
    move = Move(
        Position.from_algebraic("e7"),
        Position.from_algebraic("e8"),
        MoveType.PROMOTION,
        PieceType.QUEEN,
    )
    new_board = board.apply_move(move)
    piece = new_board.piece_at(Position.from_algebraic("e8"))
    assert piece is not None
    assert piece.piece_type == PieceType.QUEEN
    assert piece.color == Color.WHITE


def test_apply_move_promotion_capture():
    board = Board.empty()
    pawn = Pawn(Color.WHITE, has_moved=True)
    enemy = Rook(Color.BLACK)
    board = board.place_piece(Position.from_algebraic("d7"), pawn)
    board = board.place_piece(Position.from_algebraic("e8"), enemy)
    move = Move(
        Position.from_algebraic("d7"),
        Position.from_algebraic("e8"),
        MoveType.PROMOTION_CAPTURE,
        PieceType.ROOK,
    )
    new_board = board.apply_move(move)
    piece = new_board.piece_at(Position.from_algebraic("e8"))
    assert piece.piece_type == PieceType.ROOK
    assert piece.color == Color.WHITE
