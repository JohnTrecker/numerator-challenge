from app.domain.position import Position


def test_repr():
    pos = Position.from_algebraic("e4")
    r = repr(pos)
    assert "e4" in r
