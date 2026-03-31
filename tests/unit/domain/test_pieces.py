import pytest

from app.domain.board import Board
from app.domain.enums import Color, MoveType, PieceType
from app.domain.pieces import Bishop, King, Knight, Pawn, Queen, Rook
from app.domain.position import Position


# ---- Pawn tests ----

def test_pawn_one_forward_white():
    board = Board.empty()
    pawn = Pawn(Color.WHITE)
    pos = Position.from_algebraic("e4")
    board = board.place_piece(pos, pawn)
    moves = pawn.candidate_moves(pos, board)
    targets = {m.to_pos.to_algebraic() for m in moves}
    assert "e5" in targets


def test_pawn_two_forward_from_start():
    board = Board.initial_setup()
    pawn = board.piece_at(Position.from_algebraic("e2"))
    moves = pawn.candidate_moves(Position.from_algebraic("e2"), board)
    targets = {m.to_pos.to_algebraic() for m in moves}
    assert "e3" in targets
    assert "e4" in targets


def test_pawn_blocked():
    board = Board.empty()
    pawn = Pawn(Color.WHITE)
    blocker = Pawn(Color.WHITE)
    board = board.place_piece(Position.from_algebraic("e4"), pawn)
    board = board.place_piece(Position.from_algebraic("e5"), blocker)
    moves = pawn.candidate_moves(Position.from_algebraic("e4"), board)
    assert all(m.to_pos.to_algebraic() != "e5" for m in moves)


def test_pawn_diagonal_capture():
    board = Board.empty()
    pawn = Pawn(Color.WHITE)
    enemy = Pawn(Color.BLACK)
    board = board.place_piece(Position.from_algebraic("e4"), pawn)
    board = board.place_piece(Position.from_algebraic("d5"), enemy)
    moves = pawn.candidate_moves(Position.from_algebraic("e4"), board)
    captures = [m for m in moves if m.move_type == MoveType.CAPTURE]
    assert any(m.to_pos.to_algebraic() == "d5" for m in captures)


def test_pawn_promotion_move():
    board = Board.empty()
    pawn = Pawn(Color.WHITE)
    board = board.place_piece(Position.from_algebraic("e7"), pawn)
    moves = pawn.candidate_moves(Position.from_algebraic("e7"), board)
    promo_moves = [m for m in moves if m.move_type == MoveType.PROMOTION]
    assert len(promo_moves) == 4
    promo_pieces = {m.promotion_piece for m in promo_moves}
    assert PieceType.QUEEN in promo_pieces
    assert PieceType.ROOK in promo_pieces
    assert PieceType.BISHOP in promo_pieces
    assert PieceType.KNIGHT in promo_pieces


def test_pawn_en_passant():
    board = Board.empty()
    white_pawn = Pawn(Color.WHITE, has_moved=True)
    black_pawn = Pawn(Color.BLACK, has_moved=True)
    from app.domain.board import Board as B
    board = board.place_piece(Position.from_algebraic("e5"), white_pawn)
    board = board.place_piece(Position.from_algebraic("d5"), black_pawn)
    # Simulate en passant target set after black pawn double push
    board_with_ep = B.empty()
    board_with_ep._squares = dict(board._squares)
    board_with_ep.en_passant_target = Position.from_algebraic("d6")
    moves = white_pawn.candidate_moves(Position.from_algebraic("e5"), board_with_ep)
    ep_moves = [m for m in moves if m.move_type == MoveType.EN_PASSANT]
    assert len(ep_moves) == 1
    assert ep_moves[0].to_pos.to_algebraic() == "d6"


# ---- Knight tests ----

def test_knight_moves_from_center():
    board = Board.empty()
    knight = Knight(Color.WHITE)
    pos = Position.from_algebraic("d4")
    board = board.place_piece(pos, knight)
    moves = knight.candidate_moves(pos, board)
    assert len(moves) == 8


def test_knight_moves_from_corner():
    board = Board.empty()
    knight = Knight(Color.WHITE)
    pos = Position.from_algebraic("a1")
    board = board.place_piece(pos, knight)
    moves = knight.candidate_moves(pos, board)
    assert len(moves) == 2


def test_knight_captures_enemy():
    board = Board.empty()
    knight = Knight(Color.WHITE)
    enemy = Pawn(Color.BLACK)
    pos = Position.from_algebraic("d4")
    board = board.place_piece(pos, knight)
    board = board.place_piece(Position.from_algebraic("f5"), enemy)
    moves = knight.candidate_moves(pos, board)
    captures = [m for m in moves if m.move_type == MoveType.CAPTURE]
    assert any(m.to_pos.to_algebraic() == "f5" for m in captures)


# ---- Bishop tests ----

def test_bishop_diagonal_ray():
    board = Board.empty()
    bishop = Bishop(Color.WHITE)
    pos = Position.from_algebraic("d4")
    board = board.place_piece(pos, bishop)
    moves = bishop.candidate_moves(pos, board)
    targets = {m.to_pos.to_algebraic() for m in moves}
    assert "e5" in targets
    assert "f6" in targets
    assert "c3" in targets
    assert "b2" in targets


def test_bishop_blocked_by_own_piece():
    board = Board.empty()
    bishop = Bishop(Color.WHITE)
    blocker = Pawn(Color.WHITE)
    board = board.place_piece(Position.from_algebraic("d4"), bishop)
    board = board.place_piece(Position.from_algebraic("f6"), blocker)
    moves = bishop.candidate_moves(Position.from_algebraic("d4"), board)
    targets = {m.to_pos.to_algebraic() for m in moves}
    assert "e5" in targets
    assert "f6" not in targets
    assert "g7" not in targets


# ---- Rook tests ----

def test_rook_orthogonal_ray():
    board = Board.empty()
    rook = Rook(Color.WHITE)
    pos = Position.from_algebraic("d4")
    board = board.place_piece(pos, rook)
    moves = rook.candidate_moves(pos, board)
    targets = {m.to_pos.to_algebraic() for m in moves}
    # Should cover entire rank and file
    assert "d1" in targets
    assert "d8" in targets
    assert "a4" in targets
    assert "h4" in targets


# ---- Queen tests ----

def test_queen_combines_bishop_and_rook():
    board = Board.empty()
    queen = Queen(Color.WHITE)
    pos = Position.from_algebraic("d4")
    board = board.place_piece(pos, queen)
    moves = queen.candidate_moves(pos, board)
    targets = {m.to_pos.to_algebraic() for m in moves}
    # Rook directions
    assert "d8" in targets
    assert "h4" in targets
    # Bishop directions
    assert "g7" in targets
    assert "a7" in targets


# ---- King tests ----

def test_king_one_step():
    board = Board.empty()
    king = King(Color.WHITE)
    pos = Position.from_algebraic("e4")
    board = board.place_piece(pos, king)
    moves = king.candidate_moves(pos, board)
    # King in center: 8 directions, no castling (no rooks)
    normal_moves = [m for m in moves if m.move_type not in (MoveType.CASTLE_KINGSIDE, MoveType.CASTLE_QUEENSIDE)]
    assert len(normal_moves) == 8


def test_king_cannot_move_to_own_piece():
    board = Board.empty()
    king = King(Color.WHITE)
    own_pawn = Pawn(Color.WHITE)
    board = board.place_piece(Position.from_algebraic("e4"), king)
    board = board.place_piece(Position.from_algebraic("e5"), own_pawn)
    moves = king.candidate_moves(Position.from_algebraic("e4"), board)
    targets = {m.to_pos.to_algebraic() for m in moves}
    assert "e5" not in targets
