from app.domain.game import Game
from app.storage.base import GameRepository


class InMemoryGameRepository(GameRepository):
    def __init__(self) -> None:
        self._store: dict[str, Game] = {}

    def get(self, game_id: str) -> Game | None:
        return self._store.get(game_id)

    def save(self, game: Game) -> None:
        self._store[game.game_id] = game

    def list_all(self) -> list[Game]:
        return list(self._store.values())

    def delete(self, game_id: str) -> None:
        self._store.pop(game_id, None)
