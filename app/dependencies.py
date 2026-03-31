from fastapi import Depends

from app.storage.base import GameRepository, PlayerRepository
from app.storage.memory.game_repo import InMemoryGameRepository
from app.storage.memory.player_repo import InMemoryPlayerRepository

# Singletons — swap these two lines to switch to SQLite
_game_repo: GameRepository = InMemoryGameRepository()
_player_repo: PlayerRepository = InMemoryPlayerRepository()


def get_game_repo() -> GameRepository:
    return _game_repo


def get_player_repo() -> PlayerRepository:
    return _player_repo


def get_game_service(
    game_repo: GameRepository = Depends(get_game_repo),
    player_repo: PlayerRepository = Depends(get_player_repo),
):
    from app.services.game_service import GameService
    return GameService(game_repo, player_repo)


def get_move_service(
    game_repo: GameRepository = Depends(get_game_repo),
):
    from app.services.move_service import MoveService
    return MoveService(game_repo)
