"""Test that the king can capture an enemy piece."""
from app.domain.board import Board
from app.domain.enums import Color, MoveType
from app.domain.pieces import King, Pawn
from app.domain.position import Position


def test_king_captures_enemy_piece():
    board = Board.empty()
    king = King(Color.WHITE)
    enemy = Pawn(Color.BLACK)
    opp_king = King(Color.BLACK)
    board = board.place_piece(Position.from_algebraic("e4"), king)
    board = board.place_piece(Position.from_algebraic("f5"), enemy)
    board = board.place_piece(Position.from_algebraic("h8"), opp_king)
    moves = king.candidate_moves(Position.from_algebraic("e4"), board)
    captures = [m for m in moves if m.move_type == MoveType.CAPTURE]
    assert any(m.to_pos.to_algebraic() == "f5" for m in captures)
