"""Additional integration tests for error paths and untested endpoints."""
import pytest
from fastapi.testclient import TestClient

from app.domain.enums import Color, GameStatus
from app.domain.game import Game
from app.domain.player import Player
from app.main import app
from app.storage.memory.game_repo import InMemoryGameRepository
from app.storage.memory.player_repo import InMemoryPlayerRepository


@pytest.fixture(autouse=True)
def fresh_repos(monkeypatch):
    import app.dependencies as deps
    monkeypatch.setattr(deps, "_game_repo", InMemoryGameRepository())
    monkeypatch.setattr(deps, "_player_repo", InMemoryPlayerRepository())
    yield


@pytest.fixture()
def client():
    return TestClient(app)


def create_two_players(client):
    r1 = client.post("/api/v1/players", json={"username": "Alice"})
    r2 = client.post("/api/v1/players", json={"username": "Bob"})
    return r1.json()["data"]["player_id"], r2.json()["data"]["player_id"]


def create_game(client, white_id, black_id):
    r = client.post("/api/v1/games", json={"white_player_id": white_id, "black_player_id": black_id})
    return r.json()["data"]["game_id"]


# ---- games.py error paths ----

def test_create_game_player_not_found(client):
    r = client.post("/api/v1/games", json={"white_player_id": "bad", "black_player_id": "bad2"})
    assert r.status_code == 404


def test_resign_game_not_found(client):
    r = client.delete("/api/v1/games/nonexistent?player_id=anyone")
    assert r.status_code == 404


def test_resign_already_resigned(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    # First resignation
    client.delete(f"/api/v1/games/{game_id}?player_id={white_id}")
    # Second should 409
    r = client.delete(f"/api/v1/games/{game_id}?player_id={black_id}")
    assert r.status_code == 409


# ---- board.py error paths ----

def test_get_board_not_found(client):
    r = client.get("/api/v1/games/nonexistent/board")
    assert r.status_code == 404


def test_place_piece_not_found(client):
    r = client.put(
        "/api/v1/games/nonexistent/board/pieces",
        json={"square": "d4", "piece_type": "queen", "color": "white"},
    )
    assert r.status_code == 404


def test_place_piece_on_active_game(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    # Active game => 409
    r = client.put(
        f"/api/v1/games/{game_id}/board/pieces",
        json={"square": "d4", "piece_type": "queen", "color": "white"},
    )
    assert r.status_code == 409


def test_place_piece_invalid_square(client, monkeypatch):
    import app.dependencies as deps
    # Create a game in WAITING status and inject it
    white = Player("w1", "Alice", Color.WHITE)
    black = Player("b1", "Bob", Color.BLACK)
    game = Game("g1", white, black)
    game.status = GameStatus.WAITING

    game_repo = InMemoryGameRepository()
    game_repo.save(game)
    player_repo = InMemoryPlayerRepository()
    player_repo.save(white)
    player_repo.save(black)
    monkeypatch.setattr(deps, "_game_repo", game_repo)
    monkeypatch.setattr(deps, "_player_repo", player_repo)

    r = client.put(
        "/api/v1/games/g1/board/pieces",
        json={"square": "z9", "piece_type": "queen", "color": "white"},
    )
    assert r.status_code == 400


def test_place_piece_success(client, monkeypatch):
    import app.dependencies as deps
    white = Player("w1", "Alice", Color.WHITE)
    black = Player("b1", "Bob", Color.BLACK)
    game = Game("g1", white, black)
    game.status = GameStatus.WAITING

    game_repo = InMemoryGameRepository()
    game_repo.save(game)
    player_repo = InMemoryPlayerRepository()
    player_repo.save(white)
    player_repo.save(black)
    monkeypatch.setattr(deps, "_game_repo", game_repo)
    monkeypatch.setattr(deps, "_player_repo", player_repo)

    r = client.put(
        "/api/v1/games/g1/board/pieces",
        json={"square": "d4", "piece_type": "queen", "color": "white"},
    )
    assert r.status_code == 200
    assert r.json()["data"]["squares"]["d4"]["piece_type"] == "queen"


# ---- moves.py error paths ----

def test_legal_moves_game_not_found(client):
    r = client.get("/api/v1/games/nonexistent/moves/legal?square=e2")
    assert r.status_code == 404


def test_legal_moves_empty_square(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.get(f"/api/v1/games/{game_id}/moves/legal?square=e4")
    assert r.status_code == 400


def test_legal_moves_invalid_square(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.get(f"/api/v1/games/{game_id}/moves/legal?square=z9")
    assert r.status_code == 400


def test_legal_moves_all_game_not_found(client):
    r = client.get("/api/v1/games/nonexistent/moves/legal")
    assert r.status_code == 404


def test_execute_move_game_not_found(client):
    r = client.post(
        "/api/v1/games/nonexistent/moves",
        json={"player_id": "p1", "from_square": "e2", "to_square": "e4"},
    )
    assert r.status_code == 404


def test_execute_move_finished_game(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    # Resign the game first
    client.delete(f"/api/v1/games/{game_id}?player_id={white_id}")
    r = client.post(
        f"/api/v1/games/{game_id}/moves",
        json={"player_id": white_id, "from_square": "e2", "to_square": "e4"},
    )
    assert r.status_code == 409


def test_move_history_game_not_found(client):
    r = client.get("/api/v1/games/nonexistent/moves")
    assert r.status_code == 404


def test_move_history_after_moves(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    client.post(f"/api/v1/games/{game_id}/moves",
                json={"player_id": white_id, "from_square": "e2", "to_square": "e4"})
    client.post(f"/api/v1/games/{game_id}/moves",
                json={"player_id": black_id, "from_square": "e7", "to_square": "e5"})
    r = client.get(f"/api/v1/games/{game_id}/moves")
    assert r.status_code == 200
    history = r.json()["data"]
    assert len(history) == 2
    assert history[0]["from_square"] == "e2"
    assert history[1]["from_square"] == "e7"


# ---- ApiResponse.fail ----

def test_api_response_fail():
    from app.api.schemas.common import ApiResponse
    resp = ApiResponse.fail("something went wrong")
    assert resp.success is False
    assert resp.error == "something went wrong"
    assert resp.data is None


# ---- Serializer en passant captures_square ----

def test_serializer_en_passant_captures_square():
    from app.api.serializers import move_to_legal
    from app.domain.enums import MoveType
    from app.domain.move import Move
    from app.domain.position import Position

    move = Move(
        Position.from_algebraic("e5"),
        Position.from_algebraic("d6"),
        MoveType.EN_PASSANT,
    )
    legal = move_to_legal(move)
    assert legal.captures_square == "d5"  # same rank as from, same file as to
    assert legal.move_type == MoveType.EN_PASSANT


# ---- Exception handlers at the app level ----

def test_exception_handler_invalid_move(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.post(
        f"/api/v1/games/{game_id}/moves",
        json={"player_id": white_id, "from_square": "e2", "to_square": "e6"},
    )
    assert r.status_code == 422


def test_execute_move_invalid_square_notation(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.post(
        f"/api/v1/games/{game_id}/moves",
        json={"player_id": white_id, "from_square": "z9", "to_square": "e4"},
    )
    assert r.status_code == 400


def test_exception_handler_not_players_turn(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.post(
        f"/api/v1/games/{game_id}/moves",
        json={"player_id": black_id, "from_square": "e7", "to_square": "e5"},
    )
    assert r.status_code == 403


# ---- App-level exception handlers (called directly) ----

def test_app_exception_handlers_directly():
    """Exercise the app-level exception handler functions directly."""
    import asyncio
    from unittest.mock import MagicMock

    from app.domain.exceptions import (
        GameAlreadyFinishedError,
        GameNotFoundError,
        InvalidMoveError,
        NotPlayersTurnError,
        PlayerNotFoundError,
    )
    from app.main import (
        game_finished_handler,
        game_not_found_handler,
        invalid_move_handler,
        not_players_turn_handler,
        player_not_found_handler,
    )

    request = MagicMock()

    resp = asyncio.run(invalid_move_handler(request, InvalidMoveError("bad move")))
    assert resp.status_code == 422

    resp = asyncio.run(not_players_turn_handler(request, NotPlayersTurnError("wrong")))
    assert resp.status_code == 403

    resp = asyncio.run(game_not_found_handler(request, GameNotFoundError("missing")))
    assert resp.status_code == 404

    resp = asyncio.run(player_not_found_handler(request, PlayerNotFoundError("missing")))
    assert resp.status_code == 404

    resp = asyncio.run(game_finished_handler(request, GameAlreadyFinishedError("over")))
    assert resp.status_code == 409
