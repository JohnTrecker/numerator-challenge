from app.domain.enums import Color
from app.domain.game import Game
from app.domain.player import Player
from app.storage.memory.game_repo import InMemoryGameRepository
from app.storage.memory.player_repo import InMemoryPlayerRepository


def make_game(game_id="g1"):
    white = Player("w1", "Alice", Color.WHITE)
    black = Player("b1", "Bob", Color.BLACK)
    return Game(game_id, white, black)


def test_game_repo_delete():
    repo = InMemoryGameRepository()
    game = make_game()
    repo.save(game)
    assert repo.get("g1") is not None
    repo.delete("g1")
    assert repo.get("g1") is None


def test_game_repo_delete_nonexistent():
    repo = InMemoryGameRepository()
    repo.delete("nonexistent")  # should not raise


def test_player_repo_list_all():
    repo = InMemoryPlayerRepository()
    p1 = Player("p1", "Alice", Color.WHITE)
    p2 = Player("p2", "Bob", Color.BLACK)
    repo.save(p1)
    repo.save(p2)
    all_players = repo.list_all()
    assert len(all_players) == 2
