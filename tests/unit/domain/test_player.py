from app.domain.enums import Color
from app.domain.player import Player


def test_to_dict():
    p = Player("p1", "Alice", Color.WHITE)
    d = p.to_dict()
    assert d == {"player_id": "p1", "username": "Alice", "color": "white"}


def test_repr():
    p = Player("p1", "Alice", Color.WHITE)
    assert "Alice" in repr(p)
    assert "white" in repr(p)


def test_eq_same():
    p1 = Player("p1", "Alice", Color.WHITE)
    p2 = Player("p1", "Bob", Color.BLACK)  # same id, different username
    assert p1 == p2


def test_eq_different():
    p1 = Player("p1", "Alice", Color.WHITE)
    p2 = Player("p2", "Alice", Color.WHITE)
    assert p1 != p2


def test_eq_non_player():
    p = Player("p1", "Alice", Color.WHITE)
    assert p.__eq__("not a player") == NotImplemented


def test_hash():
    p1 = Player("p1", "Alice", Color.WHITE)
    p2 = Player("p1", "Bob", Color.BLACK)
    assert hash(p1) == hash(p2)
    s = {p1, p2}
    assert len(s) == 1
