"""Extra coverage for Game domain methods."""
import pytest

from app.domain.enums import Color, GameStatus
from app.domain.exceptions import GameAlreadyFinishedError
from app.domain.game import Game
from app.domain.pieces import King, Pawn, Queen
from app.domain.player import Player
from app.domain.position import Position


def make_game() -> Game:
    white = Player("w1", "Alice", Color.WHITE)
    black = Player("b1", "Bob", Color.BLACK)
    return Game("game1", white, black)


def test_get_legal_moves_from_position():
    game = make_game()
    moves = game.get_legal_moves(Position.from_algebraic("e2"))
    targets = {m.to_pos.to_algebraic() for m in moves}
    assert "e3" in targets
    assert "e4" in targets


def test_get_all_legal_moves():
    game = make_game()
    all_moves = game.get_all_legal_moves(Color.WHITE)
    assert len(all_moves) > 0


def test_place_piece_only_in_waiting_state():
    white = Player("w1", "Alice", Color.WHITE)
    black = Player("b1", "Bob", Color.BLACK)
    game = Game("g1", white, black)
    # Change to WAITING status to allow placement
    game.status = GameStatus.WAITING
    from app.domain.pieces import Rook
    piece = Rook(Color.WHITE)
    new_game = game.place_piece(Position.from_algebraic("d4"), piece)
    assert new_game.board.piece_at(Position.from_algebraic("d4")) is not None


def test_place_piece_raises_when_active():
    game = make_game()
    with pytest.raises(GameAlreadyFinishedError):
        from app.domain.pieces import Rook
        game.place_piece(Position.from_algebraic("d4"), Rook(Color.WHITE))


def test_clone_preserves_all_fields():
    game = make_game()
    cloned = game._clone()
    assert cloned.game_id == game.game_id
    assert cloned.white_player == game.white_player
    assert cloned.black_player == game.black_player
    assert cloned.current_turn == game.current_turn
    assert cloned.status == game.status
    assert cloned.created_at == game.created_at
