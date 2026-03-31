import pytest

from app.domain.enums import Color, GameStatus, PieceType
from app.domain.exceptions import GameNotFoundError, PlayerNotFoundError
from app.services.game_service import GameService
from app.storage.memory.game_repo import InMemoryGameRepository
from app.storage.memory.player_repo import InMemoryPlayerRepository


def make_service():
    return GameService(InMemoryGameRepository(), InMemoryPlayerRepository())


def test_create_player():
    svc = make_service()
    player = svc.create_player("Alice")
    assert player.username == "Alice"


def test_create_player_idempotent():
    svc = make_service()
    p1 = svc.create_player("Alice")
    p2 = svc.create_player("Alice")
    assert p1.player_id == p2.player_id


def test_get_player_not_found():
    svc = make_service()
    with pytest.raises(PlayerNotFoundError):
        svc.get_player("nonexistent")


def test_list_players():
    svc = make_service()
    svc.create_player("Alice")
    svc.create_player("Bob")
    players = svc.list_players()
    assert len(players) == 2


def test_create_game_white_not_found():
    svc = make_service()
    black = svc.create_player("Bob")
    with pytest.raises(PlayerNotFoundError):
        svc.create_game("nonexistent", black.player_id)


def test_create_game_black_not_found():
    svc = make_service()
    white = svc.create_player("Alice")
    with pytest.raises(PlayerNotFoundError):
        svc.create_game(white.player_id, "nonexistent")


def test_create_and_get_game():
    svc = make_service()
    white = svc.create_player("Alice")
    black = svc.create_player("Bob")
    game = svc.create_game(white.player_id, black.player_id)
    fetched = svc.get_game(game.game_id)
    assert fetched.game_id == game.game_id


def test_get_game_not_found():
    svc = make_service()
    with pytest.raises(GameNotFoundError):
        svc.get_game("nonexistent")


def test_list_games():
    svc = make_service()
    white = svc.create_player("Alice")
    black = svc.create_player("Bob")
    svc.create_game(white.player_id, black.player_id)
    svc.create_game(white.player_id, black.player_id)
    assert len(svc.list_games()) == 2


def test_place_piece():
    svc = make_service()
    white = svc.create_player("Alice")
    black = svc.create_player("Bob")
    game = svc.create_game(white.player_id, black.player_id)
    # set to WAITING for piece placement
    game.status = GameStatus.WAITING
    svc._game_repo.save(game)
    updated = svc.place_piece(game.game_id, "d4", PieceType.QUEEN, Color.WHITE)
    piece = updated.board.piece_at(__import__("app.domain.position", fromlist=["Position"]).Position.from_algebraic("d4"))
    assert piece is not None
    assert piece.piece_type == PieceType.QUEEN
