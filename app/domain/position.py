from dataclasses import dataclass


_FILE_LETTERS = "abcdefgh"


@dataclass(frozen=True)
class Position:
    rank: int  # 1-8 (row; 1 = white's back rank)
    file: int  # 1-8 (column; 1 = a-file)

    def __post_init__(self) -> None:
        if not self.is_valid():
            raise ValueError(f"Invalid position: rank={self.rank}, file={self.file}")

    def is_valid(self) -> bool:
        return 1 <= self.rank <= 8 and 1 <= self.file <= 8

    @staticmethod
    def from_algebraic(square: str) -> "Position":
        if len(square) != 2:
            raise ValueError(f"Invalid algebraic notation: {square!r}")
        file_char = square[0].lower()
        rank_char = square[1]
        if file_char not in _FILE_LETTERS or not rank_char.isdigit():
            raise ValueError(f"Invalid algebraic notation: {square!r}")
        return Position(rank=int(rank_char), file=_FILE_LETTERS.index(file_char) + 1)

    def to_algebraic(self) -> str:
        return f"{_FILE_LETTERS[self.file - 1]}{self.rank}"

    def offset(self, rank_delta: int, file_delta: int) -> "Position | None":
        new_rank = self.rank + rank_delta
        new_file = self.file + file_delta
        if 1 <= new_rank <= 8 and 1 <= new_file <= 8:
            return Position(rank=new_rank, file=new_file)
        return None

    def __repr__(self) -> str:
        return f"Position({self.to_algebraic()!r})"
