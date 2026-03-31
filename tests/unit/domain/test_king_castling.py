"""Tests for king castling candidate moves including queenside."""
from app.domain.board import Board
from app.domain.enums import Color, MoveType
from app.domain.pieces import King, Rook
from app.domain.position import Position


def setup_castling_board(color: Color):
    board = Board.empty()
    back_rank = 1 if color == Color.WHITE else 8
    king = King(color)
    ks_rook = Rook(color)
    qs_rook = Rook(color)
    board = board.place_piece(Position(rank=back_rank, file=5), king)
    board = board.place_piece(Position(rank=back_rank, file=8), ks_rook)
    board = board.place_piece(Position(rank=back_rank, file=1), qs_rook)
    # Add opponent king to avoid ValueError in check detection
    opp_color = color.opponent()
    opp_king = King(opp_color)
    opp_rank = 8 if color == Color.WHITE else 1
    board = board.place_piece(Position(rank=opp_rank, file=5), opp_king)
    return board


def test_castling_kingside_available():
    board = setup_castling_board(Color.WHITE)
    king_pos = Position(rank=1, file=5)
    king = board.piece_at(king_pos)
    moves = king.candidate_moves(king_pos, board)
    castle_ks = [m for m in moves if m.move_type == MoveType.CASTLE_KINGSIDE]
    assert len(castle_ks) == 1
    assert castle_ks[0].to_pos.to_algebraic() == "g1"


def test_castling_queenside_available():
    board = setup_castling_board(Color.WHITE)
    king_pos = Position(rank=1, file=5)
    king = board.piece_at(king_pos)
    moves = king.candidate_moves(king_pos, board)
    castle_qs = [m for m in moves if m.move_type == MoveType.CASTLE_QUEENSIDE]
    assert len(castle_qs) == 1
    assert castle_qs[0].to_pos.to_algebraic() == "c1"


def test_no_castling_when_king_moved():
    board = Board.empty()
    king = King(Color.WHITE, has_moved=True)
    rook = Rook(Color.WHITE)
    opp_king = King(Color.BLACK)
    board = board.place_piece(Position.from_algebraic("e1"), king)
    board = board.place_piece(Position.from_algebraic("h1"), rook)
    board = board.place_piece(Position.from_algebraic("e8"), opp_king)
    moves = king.candidate_moves(Position.from_algebraic("e1"), board)
    castle_moves = [m for m in moves if m.move_type in (MoveType.CASTLE_KINGSIDE, MoveType.CASTLE_QUEENSIDE)]
    assert len(castle_moves) == 0


def test_no_castling_when_rook_moved():
    board = Board.empty()
    king = King(Color.WHITE)
    moved_rook = Rook(Color.WHITE, has_moved=True)
    opp_king = King(Color.BLACK)
    board = board.place_piece(Position.from_algebraic("e1"), king)
    board = board.place_piece(Position.from_algebraic("h1"), moved_rook)
    board = board.place_piece(Position.from_algebraic("e8"), opp_king)
    moves = king.candidate_moves(Position.from_algebraic("e1"), board)
    castle_ks = [m for m in moves if m.move_type == MoveType.CASTLE_KINGSIDE]
    assert len(castle_ks) == 0


def test_no_castling_king_not_on_e_file():
    board = Board.empty()
    king = King(Color.WHITE)
    rook = Rook(Color.WHITE)
    opp_king = King(Color.BLACK)
    # King not on e-file (file 5)
    board = board.place_piece(Position.from_algebraic("d1"), king)
    board = board.place_piece(Position.from_algebraic("h1"), rook)
    board = board.place_piece(Position.from_algebraic("e8"), opp_king)
    moves = king.candidate_moves(Position.from_algebraic("d1"), board)
    castle_moves = [m for m in moves if m.move_type in (MoveType.CASTLE_KINGSIDE, MoveType.CASTLE_QUEENSIDE)]
    assert len(castle_moves) == 0


def test_castling_black():
    board = setup_castling_board(Color.BLACK)
    king_pos = Position(rank=8, file=5)
    king = board.piece_at(king_pos)
    moves = king.candidate_moves(king_pos, board)
    castle_ks = [m for m in moves if m.move_type == MoveType.CASTLE_KINGSIDE]
    castle_qs = [m for m in moves if m.move_type == MoveType.CASTLE_QUEENSIDE]
    assert len(castle_ks) == 1
    assert len(castle_qs) == 1
