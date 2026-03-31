from app.domain.player import Player
from app.storage.base import PlayerRepository


class InMemoryPlayerRepository(PlayerRepository):
    def __init__(self) -> None:
        self._store: dict[str, Player] = {}
        self._by_username: dict[str, Player] = {}

    def get(self, player_id: str) -> Player | None:
        return self._store.get(player_id)

    def get_by_username(self, username: str) -> Player | None:
        return self._by_username.get(username)

    def save(self, player: Player) -> None:
        self._store[player.player_id] = player
        self._by_username[player.username] = player

    def list_all(self) -> list[Player]:
        return list(self._store.values())
