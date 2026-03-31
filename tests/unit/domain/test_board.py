import pytest

from app.domain.board import Board
from app.domain.enums import Color, PieceType
from app.domain.move import Move
from app.domain.enums import MoveType
from app.domain.pieces import King, Pawn, Rook
from app.domain.position import Position


def test_initial_setup_piece_count():
    board = Board.initial_setup()
    white_pieces = board.all_pieces(Color.WHITE)
    black_pieces = board.all_pieces(Color.BLACK)
    assert len(white_pieces) == 16
    assert len(black_pieces) == 16


def test_initial_setup_kings():
    board = Board.initial_setup()
    white_king_pos = board.find_king(Color.WHITE)
    black_king_pos = board.find_king(Color.BLACK)
    assert white_king_pos.to_algebraic() == "e1"
    assert black_king_pos.to_algebraic() == "e8"


def test_is_empty():
    board = Board.initial_setup()
    assert board.is_empty(Position.from_algebraic("e4"))
    assert not board.is_empty(Position.from_algebraic("e2"))


def test_is_occupied_by():
    board = Board.initial_setup()
    assert board.is_occupied_by(Position.from_algebraic("e2"), Color.WHITE)
    assert not board.is_occupied_by(Position.from_algebraic("e2"), Color.BLACK)
    assert not board.is_occupied_by(Position.from_algebraic("e4"), Color.WHITE)


def test_place_piece_returns_new_board():
    board = Board.initial_setup()
    pawn = Pawn(Color.WHITE)
    new_board = board.place_piece(Position.from_algebraic("e4"), pawn)
    assert new_board is not board
    assert new_board.piece_at(Position.from_algebraic("e4")) is not None
    assert board.is_empty(Position.from_algebraic("e4"))


def test_apply_move_normal():
    board = Board.initial_setup()
    from_pos = Position.from_algebraic("e2")
    to_pos = Position.from_algebraic("e4")
    move = Move(from_pos, to_pos)
    new_board = board.apply_move(move)
    assert new_board.is_empty(from_pos)
    piece = new_board.piece_at(to_pos)
    assert piece is not None
    assert piece.piece_type == PieceType.PAWN
    assert piece.has_moved is True


def test_apply_move_sets_en_passant_target():
    board = Board.initial_setup()
    move = Move(Position.from_algebraic("e2"), Position.from_algebraic("e4"))
    new_board = board.apply_move(move)
    assert new_board.en_passant_target is not None
    assert new_board.en_passant_target.to_algebraic() == "e3"


def test_apply_move_clears_en_passant_on_non_double_push():
    board = Board.initial_setup()
    board = board.apply_move(Move(Position.from_algebraic("e2"), Position.from_algebraic("e4")))
    assert board.en_passant_target is not None
    board = board.apply_move(Move(Position.from_algebraic("d7"), Position.from_algebraic("d6")))
    assert board.en_passant_target is None


def test_find_king_raises_if_missing():
    board = Board.empty()
    with pytest.raises(ValueError):
        board.find_king(Color.WHITE)
