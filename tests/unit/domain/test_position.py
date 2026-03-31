import pytest

from app.domain.position import Position


def test_from_algebraic_valid():
    pos = Position.from_algebraic("e4")
    assert pos.rank == 4
    assert pos.file == 5


def test_from_algebraic_a1():
    pos = Position.from_algebraic("a1")
    assert pos.rank == 1
    assert pos.file == 1


def test_from_algebraic_h8():
    pos = Position.from_algebraic("h8")
    assert pos.rank == 8
    assert pos.file == 8


def test_to_algebraic():
    assert Position(rank=4, file=5).to_algebraic() == "e4"
    assert Position(rank=1, file=1).to_algebraic() == "a1"
    assert Position(rank=8, file=8).to_algebraic() == "h8"


def test_roundtrip():
    for square in ["a1", "e4", "h8", "d5", "c3"]:
        assert Position.from_algebraic(square).to_algebraic() == square


def test_invalid_position():
    with pytest.raises(ValueError):
        Position(rank=0, file=1)
    with pytest.raises(ValueError):
        Position(rank=1, file=9)


def test_invalid_algebraic():
    with pytest.raises(ValueError):
        Position.from_algebraic("z9")
    with pytest.raises(ValueError):
        Position.from_algebraic("e")


def test_offset_valid():
    pos = Position.from_algebraic("e4")
    result = pos.offset(1, 0)
    assert result is not None
    assert result.to_algebraic() == "e5"


def test_offset_off_board():
    pos = Position.from_algebraic("a1")
    assert pos.offset(-1, 0) is None
    assert pos.offset(0, -1) is None


def test_frozen():
    pos = Position(rank=1, file=1)
    with pytest.raises(Exception):
        pos.rank = 2
