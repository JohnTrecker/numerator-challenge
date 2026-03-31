"""Tests for Piece base class methods (to_dict, __repr__, __eq__, __hash__)."""
from app.domain.enums import Color
from app.domain.pieces import King, Knight, Pawn, Queen


def test_to_dict():
    pawn = Pawn(Color.WHITE)
    d = pawn.to_dict()
    assert d["piece_type"] == "pawn"
    assert d["color"] == "white"
    assert d["has_moved"] is False


def test_repr():
    knight = Knight(Color.BLACK)
    assert "Knight" in repr(knight)
    assert "black" in repr(knight)


def test_eq_same():
    p1 = Pawn(Color.WHITE)
    p2 = Pawn(Color.WHITE)
    assert p1 == p2


def test_eq_different_color():
    p1 = Pawn(Color.WHITE)
    p2 = Pawn(Color.BLACK)
    assert p1 != p2


def test_eq_different_type():
    p1 = Pawn(Color.WHITE)
    p2 = Knight(Color.WHITE)
    assert p1 != p2


def test_eq_different_has_moved():
    p1 = Pawn(Color.WHITE, has_moved=False)
    p2 = Pawn(Color.WHITE, has_moved=True)
    assert p1 != p2


def test_eq_non_piece():
    p = Pawn(Color.WHITE)
    assert p.__eq__("not a piece") == NotImplemented


def test_hash():
    p1 = Pawn(Color.WHITE)
    p2 = Pawn(Color.WHITE)
    assert hash(p1) == hash(p2)
    s = {p1, p2}
    assert len(s) == 1


def test_with_moved():
    pawn = Pawn(Color.WHITE, has_moved=False)
    moved = pawn.with_moved()
    assert moved.has_moved is True
    assert pawn.has_moved is False  # original unchanged


def test_copy_preserves_color():
    queen = Queen(Color.BLACK)
    copied = queen.with_moved()
    assert copied.color == Color.BLACK
