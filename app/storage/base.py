from abc import ABC, abstractmethod

from app.domain.game import Game
from app.domain.player import Player


class GameRepository(ABC):
    @abstractmethod
    def get(self, game_id: str) -> Game | None: ...

    @abstractmethod
    def save(self, game: Game) -> None: ...

    @abstractmethod
    def list_all(self) -> list[Game]: ...

    @abstractmethod
    def delete(self, game_id: str) -> None: ...


class PlayerRepository(ABC):
    @abstractmethod
    def get(self, player_id: str) -> Player | None: ...

    @abstractmethod
    def get_by_username(self, username: str) -> Player | None: ...

    @abstractmethod
    def save(self, player: Player) -> None: ...

    @abstractmethod
    def list_all(self) -> list[Player]: ...
