from app.domain.enums import MoveType, PieceType
from app.domain.move import Move
from app.domain.position import Position


def test_repr_normal():
    move = Move(Position.from_algebraic("e2"), Position.from_algebraic("e4"))
    assert "e2" in repr(move)
    assert "e4" in repr(move)


def test_repr_with_move_type():
    move = Move(
        Position.from_algebraic("e2"),
        Position.from_algebraic("e4"),
        MoveType.CAPTURE,
    )
    assert "capture" in repr(move)


def test_repr_with_promotion():
    move = Move(
        Position.from_algebraic("e7"),
        Position.from_algebraic("e8"),
        MoveType.PROMOTION,
        PieceType.QUEEN,
    )
    assert "queen" in repr(move)
    assert "promotion" in repr(move)
