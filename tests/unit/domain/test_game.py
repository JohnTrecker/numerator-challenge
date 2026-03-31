import pytest

from app.domain.enums import Color, GameStatus
from app.domain.exceptions import (
    GameAlreadyFinishedError,
    InvalidMoveError,
    NotPlayersTurnError,
)
from app.domain.game import Game
from app.domain.move import Move
from app.domain.player import Player
from app.domain.position import Position


def make_game() -> Game:
    white = Player("w1", "Alice", Color.WHITE)
    black = Player("b1", "Bob", Color.BLACK)
    return Game("game1", white, black)


def test_initial_state():
    game = make_game()
    assert game.current_turn == Color.WHITE
    assert game.status == GameStatus.ACTIVE
    assert len(game.move_history) == 0


def test_white_moves_first():
    game = make_game()
    assert game.is_players_turn("w1")
    assert not game.is_players_turn("b1")


def test_apply_valid_move():
    game = make_game()
    move = Move(Position.from_algebraic("e2"), Position.from_algebraic("e4"))
    new_game = game.apply_move(move, "w1")
    assert new_game.current_turn == Color.BLACK
    assert len(new_game.move_history) == 1
    assert new_game.board.is_empty(Position.from_algebraic("e2"))


def test_wrong_player_raises():
    game = make_game()
    move = Move(Position.from_algebraic("e7"), Position.from_algebraic("e5"))
    with pytest.raises(NotPlayersTurnError):
        game.apply_move(move, "b1")


def test_illegal_move_raises():
    game = make_game()
    # Try to move a pawn backward
    move = Move(Position.from_algebraic("e2"), Position.from_algebraic("e1"))
    with pytest.raises(InvalidMoveError):
        game.apply_move(move, "w1")


def test_immutability():
    game = make_game()
    move = Move(Position.from_algebraic("e2"), Position.from_algebraic("e4"))
    new_game = game.apply_move(move, "w1")
    # Original game should be unchanged
    assert game.current_turn == Color.WHITE
    assert len(game.move_history) == 0


def test_resign():
    game = make_game()
    resigned = game.resign("w1")
    assert resigned.status == GameStatus.RESIGNED


def test_resign_finished_game_raises():
    game = make_game()
    resigned = game.resign("w1")
    with pytest.raises(GameAlreadyFinishedError):
        resigned.resign("b1")


def test_turn_alternates():
    game = make_game()
    game = game.apply_move(Move(Position.from_algebraic("e2"), Position.from_algebraic("e4")), "w1")
    assert game.current_turn == Color.BLACK
    game = game.apply_move(Move(Position.from_algebraic("e7"), Position.from_algebraic("e5")), "b1")
    assert game.current_turn == Color.WHITE


def test_to_dict_structure():
    game = make_game()
    d = game.to_dict()
    assert "game_id" in d
    assert "board" in d
    assert "current_turn" in d
    assert "move_history" in d
