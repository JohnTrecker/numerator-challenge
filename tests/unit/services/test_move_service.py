import pytest

from app.domain.enums import Color, PieceType
from app.domain.exceptions import GameNotFoundError, InvalidMoveError
from app.domain.game import Game
from app.domain.player import Player
from app.services.move_service import MoveService
from app.storage.memory.game_repo import InMemoryGameRepository


def make_service_with_game():
    repo = InMemoryGameRepository()
    white = Player("w1", "Alice", Color.WHITE)
    black = Player("b1", "Bob", Color.BLACK)
    game = Game("game1", white, black)
    repo.save(game)
    return MoveService(repo), game


def test_get_legal_moves():
    svc, _ = make_service_with_game()
    moves = svc.get_legal_moves("game1", "e2")
    targets = {m.to_pos.to_algebraic() for m in moves}
    assert "e3" in targets


def test_get_all_legal_moves():
    svc, _ = make_service_with_game()
    moves = svc.get_all_legal_moves("game1")
    assert len(moves) > 0


def test_execute_move():
    svc, _ = make_service_with_game()
    updated, move = svc.execute_move("game1", "w1", "e2", "e4")
    assert updated.current_turn == Color.BLACK


def test_execute_move_game_not_found():
    svc, _ = make_service_with_game()
    with pytest.raises(GameNotFoundError):
        svc.execute_move("nonexistent", "w1", "e2", "e4")


def test_execute_move_invalid_promotion_piece():
    svc, _ = make_service_with_game()
    with pytest.raises(InvalidMoveError, match="Invalid promotion piece"):
        svc.execute_move("game1", "w1", "e2", "e4", promotion_piece_str="dragon")


def test_execute_move_invalid_move():
    svc, _ = make_service_with_game()
    with pytest.raises(InvalidMoveError):
        svc.execute_move("game1", "w1", "e2", "e5")


def test_execute_promotion_defaults_to_queen():
    """When a pawn promotes and no piece is specified, defaults to queen."""
    from app.domain.board import Board
    from app.domain.pieces import King, Pawn

    repo = InMemoryGameRepository()
    white = Player("w1", "Alice", Color.WHITE)
    black = Player("b1", "Bob", Color.BLACK)
    game = Game("game1", white, black)

    # Set up a board where white pawn is on e7, ready to promote
    board = Board.empty()
    board = board.place_piece(__import__("app.domain.position", fromlist=["Position"]).Position.from_algebraic("e7"), Pawn(Color.WHITE, has_moved=True))
    board = board.place_piece(__import__("app.domain.position", fromlist=["Position"]).Position.from_algebraic("e1"), King(Color.WHITE))
    board = board.place_piece(__import__("app.domain.position", fromlist=["Position"]).Position.from_algebraic("a8"), King(Color.BLACK))
    game.board = board

    repo.save(game)
    svc = MoveService(repo)
    updated, move = svc.execute_move("game1", "w1", "e7", "e8")
    piece = updated.board.piece_at(__import__("app.domain.position", fromlist=["Position"]).Position.from_algebraic("e8"))
    assert piece.piece_type == PieceType.QUEEN
