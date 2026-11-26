"""Фишки головоломки и направления перемещения."""

from dataclasses import dataclass
from enum import Enum

from fifteen_puzzle.model.exceptions import InvalidTileNumberError

#: Размер стороны классического поля «Игры в 15» (4×4).
BOARD_SIZE = 4

#: Количество пронумерованных фишек на поле (15).
TILE_COUNT = BOARD_SIZE * BOARD_SIZE - 1


class Direction(Enum):
    """Направление сдвига фишки в пустую клетку."""

    UP = (-1, 0, "вверх")
    DOWN = (1, 0, "вниз")
    LEFT = (0, -1, "влево")
    RIGHT = (0, 1, "вправо")

    def __init__(self, delta_row: int, delta_col: int, title: str) -> None:
        self.delta_row = delta_row
        self.delta_col = delta_col
        self.title = title

    @property
    def opposite(self) -> "Direction":
        """Противоположное направление движения."""
        opposites = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }
        return opposites[self]


@dataclass(frozen=True)
class Position:
    """Координаты клетки на поле (нумерация с нуля)."""

    row: int
    col: int

    def manhattan_distance(self, other: "Position") -> int:
        """Манхэттенское расстояние между двумя клетками."""
        return abs(self.row - other.row) + abs(self.col - other.col)

    def is_adjacent(self, other: "Position") -> bool:
        """Являются ли клетки ортогонально соседними."""
        return self.manhattan_distance(other) == 1

    def shifted(self, direction: Direction) -> "Position":
        """Вернуть координаты клетки, смещённой в указанном направлении."""
        return Position(
            self.row + direction.delta_row,
            self.col + direction.delta_col,
        )


@dataclass(frozen=True)
class Tile:
    """Неизменяемая пронумерованная фишка головоломки (1..15)."""

    number: int

    def __post_init__(self) -> None:
        if not isinstance(self.number, int) or isinstance(self.number, bool):
            raise InvalidTileNumberError(self.number, TILE_COUNT)
        if not 1 <= self.number <= TILE_COUNT:
            raise InvalidTileNumberError(self.number, TILE_COUNT)

    @property
    def label(self) -> str:
        """Текстовая подпись фишки для отображения."""
        return str(self.number)

    def target_position(self, board_size: int = BOARD_SIZE) -> Position:
        """Целевая позиция фишки в собранной головоломке."""
        index = self.number - 1
        return Position(index // board_size, index % board_size)
