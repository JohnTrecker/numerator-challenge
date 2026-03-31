from __future__ import annotations

from app.domain.enums import Color


class Player:
    def __init__(self, player_id: str, username: str, color: Color) -> None:
        self.player_id = player_id
        self.username = username
        self.color = color

    def to_dict(self) -> dict:
        return {
            "player_id": self.player_id,
            "username": self.username,
            "color": self.color.value,
        }

    def __repr__(self) -> str:
        return f"Player({self.username!r}, {self.color.value})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Player):
            return NotImplemented
        return self.player_id == other.player_id

    def __hash__(self) -> int:
        return hash(self.player_id)
