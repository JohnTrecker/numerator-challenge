"""Integration tests hitting the FastAPI routes via TestClient."""
import pytest
from fastapi.testclient import TestClient

from app.dependencies import _game_repo, _player_repo
from app.main import app
from app.storage.memory.game_repo import InMemoryGameRepository
from app.storage.memory.player_repo import InMemoryPlayerRepository


@pytest.fixture(autouse=True)
def fresh_repos(monkeypatch):
    """Reset in-memory stores before each test."""
    import app.dependencies as deps
    fresh_game = InMemoryGameRepository()
    fresh_player = InMemoryPlayerRepository()
    monkeypatch.setattr(deps, "_game_repo", fresh_game)
    monkeypatch.setattr(deps, "_player_repo", fresh_player)
    yield


@pytest.fixture()
def client():
    return TestClient(app)


def create_two_players(client):
    r1 = client.post("/api/v1/players", json={"username": "Alice"})
    r2 = client.post("/api/v1/players", json={"username": "Bob"})
    white_id = r1.json()["data"]["player_id"]
    black_id = r2.json()["data"]["player_id"]
    return white_id, black_id


def create_game(client, white_id, black_id):
    r = client.post("/api/v1/games", json={"white_player_id": white_id, "black_player_id": black_id})
    return r.json()["data"]["game_id"]


# ---- Player endpoints ----

def test_create_player(client):
    r = client.post("/api/v1/players", json={"username": "Alice"})
    assert r.status_code == 201
    data = r.json()
    assert data["success"] is True
    assert data["data"]["username"] == "Alice"
    assert "player_id" in data["data"]


def test_create_player_invalid_username(client):
    r = client.post("/api/v1/players", json={"username": "a"})  # too short
    assert r.status_code == 422


def test_get_player(client):
    r = client.post("/api/v1/players", json={"username": "Alice"})
    player_id = r.json()["data"]["player_id"]
    r2 = client.get(f"/api/v1/players/{player_id}")
    assert r2.status_code == 200
    assert r2.json()["data"]["username"] == "Alice"


def test_get_player_not_found(client):
    r = client.get("/api/v1/players/nonexistent")
    assert r.status_code == 404


# ---- Game endpoints ----

def test_create_game(client):
    white_id, black_id = create_two_players(client)
    r = client.post("/api/v1/games", json={"white_player_id": white_id, "black_player_id": black_id})
    assert r.status_code == 201
    data = r.json()["data"]
    assert data["current_turn"] == "white"
    assert data["status"] == "active"
    assert len(data["board"]["squares"]) == 32


def test_get_game(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.get(f"/api/v1/games/{game_id}")
    assert r.status_code == 200
    assert r.json()["data"]["game_id"] == game_id


def test_list_games(client):
    white_id, black_id = create_two_players(client)
    create_game(client, white_id, black_id)
    r = client.get("/api/v1/games")
    assert r.status_code == 200
    assert len(r.json()["data"]) == 1


def test_get_game_not_found(client):
    r = client.get("/api/v1/games/nonexistent")
    assert r.status_code == 404


# ---- Move endpoints ----

def test_get_legal_moves_for_pawn(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.get(f"/api/v1/games/{game_id}/moves/legal?square=e2")
    assert r.status_code == 200
    data = r.json()["data"]
    to_squares = {m["to_square"] for m in data["legal_moves"]}
    assert "e3" in to_squares
    assert "e4" in to_squares


def test_get_all_legal_moves(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.get(f"/api/v1/games/{game_id}/moves/legal")
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["color"] == "white"
    assert len(data["moves_by_square"]) > 0


def test_execute_move(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.post(
        f"/api/v1/games/{game_id}/moves",
        json={"player_id": white_id, "from_square": "e2", "to_square": "e4"},
    )
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["current_turn"] == "black"
    assert data["board"]["squares"].get("e2") is None
    assert data["board"]["squares"]["e4"]["piece_type"] == "pawn"


def test_execute_wrong_player_turn(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.post(
        f"/api/v1/games/{game_id}/moves",
        json={"player_id": black_id, "from_square": "e7", "to_square": "e5"},
    )
    assert r.status_code == 403


def test_execute_illegal_move(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.post(
        f"/api/v1/games/{game_id}/moves",
        json={"player_id": white_id, "from_square": "e2", "to_square": "e5"},
    )
    assert r.status_code == 422


def test_full_game_sequence(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)

    moves = [
        (white_id, "e2", "e4"),
        (black_id, "e7", "e5"),
        (white_id, "d1", "h5"),
        (black_id, "b8", "c6"),
        (white_id, "f1", "c4"),
        (black_id, "g8", "f6"),
    ]

    for player_id, from_sq, to_sq in moves:
        r = client.post(
            f"/api/v1/games/{game_id}/moves",
            json={"player_id": player_id, "from_square": from_sq, "to_square": to_sq},
        )
        assert r.status_code == 200, f"Move {from_sq}->{to_sq} failed: {r.json()}"


def test_get_board(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.get(f"/api/v1/games/{game_id}/board")
    assert r.status_code == 200
    squares = r.json()["data"]["squares"]
    assert "e2" in squares
    assert squares["e2"]["piece_type"] == "pawn"


def test_resign_game(client):
    white_id, black_id = create_two_players(client)
    game_id = create_game(client, white_id, black_id)
    r = client.delete(f"/api/v1/games/{game_id}?player_id={white_id}")
    assert r.status_code == 200
    assert r.json()["data"]["status"] == "resigned"


def test_health_endpoint(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
